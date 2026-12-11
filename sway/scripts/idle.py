#!/usr/bin/env python3
"""Lock after 5 minutes and suspend after 15/60 minutes on battery/mains."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import select
import shlex
import signal
import subprocess
import sys
import time

LOCK_TIMEOUT = 300
SUSPEND_BATTERY_TIMEOUT = 900
SUSPEND_MAINS_TIMEOUT = 3600
RETRY_SECONDS = 30
ACTION_MARKERS = ('lock-requested', 'lock-retry-at', 'suspend-requested', 'suspend-retry-at')
DEADLINES_PREFIX = b'sway-idle-deadlines: '
NO_DEADLINES = (False, False, False)
POWER_SUPPLIES = Path('/sys/class/power_supply')
ACTIVE_CONSOLE = Path('/sys/class/tty/tty0/active')
DBUS_NAME = 'org.freedesktop.DBus'
DBUS_PATH = '/org/freedesktop/DBus'
MPRIS_NAME = 'org.mpris.MediaPlayer2'
MPRIS_PATH = '/org/mpris/MediaPlayer2'


def on_battery(supplies=POWER_SUPPLIES):
    for path in supplies.glob('*/online'):
        try:
            if path.read_text().strip() == '1':
                return False
        except OSError:
            continue
    return True


def runtime_directory():
    path = Path(os.environ['XDG_RUNTIME_DIR']) / 'sway-idle'
    path.mkdir(mode=0o700, exist_ok=True)
    return path


def invoke_lock(mode):
    subprocess.run([str(Path(__file__).resolve().with_name('lock.sh')), mode], check=True)


def invoke_suspend():
    # logind considers the graphical session inactive while the real TTY owns
    # the seat. The privileged helper secures the console before suspending.
    subprocess.run(['sudo', '-n', '/usr/local/libexec/sway-tty-lock', 'suspend'], check=True)


def clear_idle_state(runtime):
    for name in ACTION_MARKERS:
        (runtime / name).unlink(missing_ok=True)


def request_action(runtime, name, action, now):
    requested = runtime / f'{name}-requested'
    retry = runtime / f'{name}-retry-at'
    try:
        if now < float(retry.read_text()):
            return
    except FileNotFoundError:
        pass
    try:
        with requested.open('x'):
            pass
    except FileExistsError:
        return
    try:
        action()
    except Exception:
        requested.unlink(missing_ok=True)
        retry.write_text(str(time.monotonic() + RETRY_SECONDS))
        raise
    else:
        retry.unlink(missing_ok=True)


def handle_event(event, runtime, lock=invoke_lock):
    if event == 'active':
        clear_idle_state(runtime)
        # Relevant only if starting the real TTY locker failed and fallback ran.
        fallback = runtime / 'fallback-displays-off'
        if fallback.exists():
            subprocess.run(['swaymsg', 'output * power on'], check=True,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            fallback.unlink(missing_ok=True)
    elif event == 'before-sleep':
        lock('idle')
    elif event == 'after-resume':
        clear_idle_state(runtime)
        try:
            lock('wake')
        finally:
            # The locked TTY doesn't send input to Sway on wake.
            (runtime / 'restart-idle-timers').touch(mode=0o600)
    elif event == 'lock':
        lock('lock')
    else:
        raise ValueError('Unknown idle event: ' + event)


def apply_idle_policy(runtime, battery, deadlines, now=None, lock=invoke_lock, suspend=invoke_suspend):
    lock_due, battery_due, mains_due = deadlines
    if not lock_due:
        return
    now = time.monotonic() if now is None else now
    request_action(runtime, 'lock', lambda: lock('idle'), now)
    if mains_due or (battery and battery_due):
        request_action(runtime, 'suspend', suspend, now)
    else:
        (runtime / 'suspend-retry-at').unlink(missing_ok=True)


def visible_media_playing():
    # MPRIS is a fallback for video that lacks a native Wayland inhibitor.
    # Playback behind physlock or on a hidden workspace is unattended.
    vt = os.environ.get('XDG_VTNR')
    if vt and ACTIVE_CONSOLE.exists() and ACTIVE_CONSOLE.read_text().strip() != f'tty{vt}':
        return False

    def bus_call(*args):
        output = subprocess.check_output(
            ['busctl', '--user', '--json=short', '--timeout=1s', *args],
            stderr=subprocess.DEVNULL, timeout=2,
        )
        return json.loads(output)['data']

    call = ('call', DBUS_NAME, DBUS_PATH, DBUS_NAME)
    pids = set()
    for player in bus_call(*call, 'ListNames')[0]:
        if not player.startswith(f'{MPRIS_NAME}.'):
            continue
        try:
            status = bus_call('get-property', player, MPRIS_PATH,
                              f'{MPRIS_NAME}.Player', 'PlaybackStatus')
            if status == 'Playing':
                pids.add(bus_call(*call, 'GetConnectionUnixProcessID', 's', player)[0])
        except subprocess.SubprocessError:
            # The player can exit between ListNames and Get.
            continue
    if not pids:
        return False

    tree = subprocess.check_output(['swaymsg', '-r', '-t', 'get_tree'], timeout=2)
    nodes = [json.loads(tree)]
    while nodes:
        node = nodes.pop()
        if node.get('visible') and node.get('pid') in pids:
            return True
        nodes.extend(node['nodes'])
        nodes.extend(node['floating_nodes'])
    return False


def command():
    helper = shlex.quote(str(Path(__file__).resolve()))

    def event(name):
        return f'/usr/bin/python3 {helper} --event {name}'

    return ['swayidle', '-w', '-C', '/dev/null', 'before-sleep', event('before-sleep'),
            'after-resume', event('after-resume'), 'lock', event('lock')]


def start_input_monitor():
    qml = Path(__file__).resolve().with_name('idle.qml')
    env = os.environ | {
        'QT_QPA_PLATFORM': 'wayland',
        'SWAY_IDLE_LOCK_SECONDS': str(LOCK_TIMEOUT),
        'SWAY_IDLE_BATTERY_SECONDS': str(SUSPEND_BATTERY_TIMEOUT),
        'SWAY_IDLE_MAINS_SECONDS': str(SUSPEND_MAINS_TIMEOUT),
    }
    return subprocess.Popen(['quickshell', '--no-color', '--path', str(qml)],
                            env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)


def read_deadlines(stream, pending):
    if not select.select([stream], [], [], 0)[0]:
        return [], pending
    data = pending + os.read(stream.fileno(), 65536)
    *lines, pending = data.split(b'\n')
    updates = []
    for line in lines:
        _, marker, flags = line.partition(DEADLINES_PREFIX)
        if marker and len(flags) == 3 and set(flags) <= {ord('0'), ord('1')}:
            updates.append(tuple(flag == ord('1') for flag in flags))
        elif line:
            print(line.decode(errors='replace'), file=sys.stderr)
    return updates, pending


def stop_process(process):
    if process.poll() is None:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()


def watch(runtime):
    with (runtime / 'watch.lock').open('a') as lockfile:
        try:
            fcntl.flock(lockfile, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return 0
        clear_idle_state(runtime)
        restart = runtime / 'restart-idle-timers'
        restart.unlink(missing_ok=True)
        stopped = False

        def stop(signum, frame):
            nonlocal stopped
            stopped = True

        signal.signal(signal.SIGTERM, stop)
        signal.signal(signal.SIGINT, stop)
        playback = False
        deadlines = NO_DEADLINES
        pending = b''
        media_error = None
        process = subprocess.Popen(command())
        monitor = None
        try:
            monitor = start_input_monitor()
            while not stopped:
                try:
                    process.wait(timeout=1)
                    return process.returncode or 1
                except subprocess.TimeoutExpired:
                    pass
                if stopped:
                    break
                updates, pending = read_deadlines(monitor.stdout, pending)
                if monitor.poll() is not None:
                    return monitor.returncode or 1
                try:
                    playing_now = (not (runtime / 'lock-requested').exists()
                                   and visible_media_playing())
                    media_error = None
                except (subprocess.SubprocessError, OSError, ValueError) as error:
                    if str(error) != media_error:
                        print(f'Could not read media playback: {error}', file=sys.stderr)
                        media_error = str(error)
                    playing_now = False
                if restart.exists() or (playback and not playing_now):
                    restart.unlink(missing_ok=True)
                    stop_process(monitor)
                    monitor.stdout.close()
                    clear_idle_state(runtime)
                    monitor = start_input_monitor()
                    deadlines, pending = NO_DEADLINES, b''
                    playback = playing_now
                    continue
                playback = playing_now
                try:
                    for update in updates:
                        if deadlines[0] and not update[0]:
                            handle_event('active', runtime)
                        deadlines = update
                    if not playback:
                        apply_idle_policy(runtime, on_battery(), deadlines)
                except (subprocess.SubprocessError, OSError, ValueError) as error:
                    print(f'Could not apply idle policy: {error}', file=sys.stderr)
            return 0
        finally:
            if monitor is not None:
                stop_process(monitor)
                monitor.stdout.close()
            stop_process(process)
            clear_idle_state(runtime)
            restart.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--watch', action='store_true')
    mode.add_argument('--event', choices=('active', 'before-sleep', 'after-resume', 'lock'))
    args = parser.parse_args()
    runtime = runtime_directory()
    if args.watch:
        return watch(runtime)
    handle_event(args.event, runtime)
    return 0


if __name__ == '__main__':
    sys.exit(main())
