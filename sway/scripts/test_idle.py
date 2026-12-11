"""Idle policy transitions across input, media playback, power and suspend."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import Mock, patch

import idle

LOCK = (True, False, False)
BATTERY = (True, True, False)
MAINS = (True, True, True)


class IdlePolicyTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.runtime = Path(directory.name)
        self.lock = Mock()
        self.suspend = Mock()

    def policy(self, deadlines, battery=False, now=None):
        idle.apply_idle_policy(self.runtime, battery, deadlines, now,
                               lock=self.lock, suspend=self.suspend)

    def test_five_minutes_locks_and_blanks_on_either_power_source(self):
        for battery in (False, True):
            with self.subTest(battery=battery):
                self.policy(LOCK, battery)
                self.policy(LOCK, not battery)
                self.lock.assert_called_once_with('idle')
                self.suspend.assert_not_called()
                idle.clear_idle_state(self.runtime)
                self.lock.reset_mock()

    def test_activity_cancels_elapsed_deadlines_and_rearms_actions(self):
        self.policy(BATTERY, battery=True)
        idle.handle_event('active', self.runtime)
        self.policy(idle.NO_DEADLINES, battery=True)
        self.assertEqual(self.suspend.call_count, 1)
        self.policy(BATTERY, battery=True)
        self.assertEqual(self.lock.call_count, 2)
        self.assertEqual(self.suspend.call_count, 2)

    def test_partial_resume_snapshot_cannot_trigger_suspend(self):
        self.policy((False, True, True), battery=True)
        self.lock.assert_not_called()
        self.suspend.assert_not_called()

    def test_before_sleep_locks_immediately(self):
        idle.handle_event('before-sleep', self.runtime, lock=self.lock)
        self.lock.assert_called_once_with('idle')

    def test_resume_wakes_locked_session_and_allows_next_idle_cycle(self):
        self.policy(BATTERY, battery=True)
        idle.handle_event('after-resume', self.runtime, lock=self.lock)
        self.assertEqual(self.lock.call_args_list[-1].args, ('wake',))
        self.assertTrue((self.runtime / 'restart-idle-timers').exists())
        self.policy(BATTERY, battery=True)
        self.assertEqual(self.suspend.call_count, 2)

    def test_resume_rearms_timers_even_if_waking_lock_fails(self):
        self.lock.side_effect = subprocess.CalledProcessError(1, 'wake')
        with self.assertRaises(subprocess.CalledProcessError):
            idle.handle_event('after-resume', self.runtime, lock=self.lock)
        self.assertTrue((self.runtime / 'restart-idle-timers').exists())

    def test_logind_lock_requests_a_real_console_prompt(self):
        idle.handle_event('lock', self.runtime, lock=self.lock)
        self.lock.assert_called_once_with('lock')

    def test_connected_supply_wins_over_disconnected_usb(self):
        for name, online in (('ACAD', '1'), ('USB', '0')):
            supply = self.runtime / name
            supply.mkdir()
            (supply / 'online').write_text(online)
        self.assertFalse(idle.on_battery(self.runtime))
        (self.runtime / 'ACAD' / 'online').write_text('0')
        self.assertTrue(idle.on_battery(self.runtime))

    def test_input_monitor_uses_5_15_and_60_minute_deadlines(self):
        with patch('idle.subprocess.Popen') as start:
            idle.start_input_monitor()
        env = start.call_args.kwargs['env']
        self.assertEqual(env['SWAY_IDLE_LOCK_SECONDS'], '300')
        self.assertEqual(env['SWAY_IDLE_BATTERY_SECONDS'], '900')
        self.assertEqual(env['SWAY_IDLE_MAINS_SECONDS'], '3600')

    def test_logind_listener_keeps_sleep_and_lock_hooks(self):
        args = idle.command()
        self.assertEqual(args[:4], ['swayidle', '-w', '-C', '/dev/null'])
        self.assertNotIn('timeout', args)
        self.assertIn('before-sleep', args)
        self.assertIn('after-resume', args)
        self.assertIn('lock', args)

    def test_fifteen_minutes_suspends_only_on_battery(self):
        self.policy(BATTERY)
        self.suspend.assert_not_called()
        self.policy(BATTERY, battery=True)
        self.suspend.assert_called_once_with()
        self.lock.assert_called_once_with('idle')

    def test_one_hour_suspends_on_mains(self):
        self.policy(MAINS)
        self.suspend.assert_called_once_with()

    def test_mains_deadline_deduplicates_previous_battery_request(self):
        self.policy(BATTERY, battery=True)
        self.policy(MAINS)
        self.suspend.assert_called_once_with()

    def test_failed_lock_is_retried_without_another_deadline(self):
        self.lock.side_effect = [subprocess.CalledProcessError(1, 'lock'), None]
        with patch('idle.time.monotonic', return_value=100):
            with self.assertRaises(subprocess.CalledProcessError):
                self.policy(LOCK)
        self.policy(LOCK, now=129)
        self.lock.assert_called_once_with('idle')
        self.policy(LOCK, now=130)
        self.policy(LOCK, now=131)
        self.assertEqual(self.lock.call_count, 2)

    def test_failed_suspend_is_retried_without_another_power_transition(self):
        self.suspend.side_effect = [subprocess.CalledProcessError(1, 'suspend'), None]
        with patch('idle.time.monotonic', return_value=100):
            with self.assertRaises(subprocess.CalledProcessError):
                self.policy(BATTERY, battery=True)
        self.policy(BATTERY, battery=True, now=129)
        self.suspend.assert_called_once_with()
        self.policy(BATTERY, battery=True, now=130)
        self.assertEqual(self.suspend.call_count, 2)
        self.assertFalse((self.runtime / 'suspend-retry-at').exists())

    def test_activity_cancels_a_failed_suspend_retry(self):
        self.suspend.side_effect = subprocess.CalledProcessError(1, 'suspend')
        with self.assertRaises(subprocess.CalledProcessError):
            self.policy(BATTERY, battery=True)
        idle.handle_event('active', self.runtime)
        self.policy(idle.NO_DEADLINES, battery=True, now=float('inf'))
        self.suspend.assert_called_once_with()

    def test_ac_return_cancels_battery_retry_but_keeps_mains_deadline(self):
        self.suspend.side_effect = [subprocess.CalledProcessError(1, 'suspend'), None]
        with self.assertRaises(subprocess.CalledProcessError):
            self.policy(BATTERY, battery=True)
        self.policy(BATTERY, now=float('inf'))
        self.suspend.assert_called_once_with()
        self.assertFalse((self.runtime / 'suspend-retry-at').exists())
        self.policy(MAINS)
        self.assertEqual(self.suspend.call_count, 2)

    def test_repeated_failure_backs_off_and_success_stays_deduplicated(self):
        error = subprocess.CalledProcessError(1, 'suspend')
        self.suspend.side_effect = [error, error, None]
        for now in (100, 130):
            with patch('idle.time.monotonic', return_value=now):
                with self.assertRaises(subprocess.CalledProcessError):
                    self.policy(BATTERY, battery=True)
        self.policy(BATTERY, battery=True, now=159)
        self.assertEqual(self.suspend.call_count, 2)
        self.policy(BATTERY, battery=True, now=160)
        self.policy(MAINS, now=161)
        self.assertEqual(self.suspend.call_count, 3)

    def test_suspend_uses_only_the_exact_privileged_action(self):
        with patch('idle.subprocess.run') as run:
            idle.invoke_suspend()
        run.assert_called_once_with(
            ['sudo', '-n', '/usr/local/libexec/sway-tty-lock', 'suspend'], check=True)

    def test_playback_suppresses_deadlines_and_pausing_rearms_monitor(self):
        timeout = subprocess.TimeoutExpired('swayidle', 1)
        listener = Mock(returncode=0)
        listener.wait.side_effect = [timeout, timeout, timeout, None]
        first, second = Mock(), Mock()
        first.poll.return_value = second.poll.return_value = None
        with patch('idle.subprocess.Popen', return_value=listener) as launch, \
                patch('idle.start_input_monitor', side_effect=[first, second]) as start, \
                patch('idle.read_deadlines', side_effect=[([MAINS], b''), ([], b''), ([], b'')]), \
                patch('idle.visible_media_playing', side_effect=[True, False, False]), \
                patch('idle.signal.signal'), patch('idle.on_battery', return_value=False), \
                patch('idle.apply_idle_policy') as apply:
            idle.watch(self.runtime)
        launch.assert_called_once()
        self.assertEqual(start.call_count, 2)
        first.terminate.assert_called_once()
        apply.assert_called_once_with(self.runtime, False, idle.NO_DEADLINES)

    def test_resume_restarts_input_timers_without_restarting_logind_hooks(self):
        listener = Mock(returncode=0)
        listener.wait.side_effect = [subprocess.TimeoutExpired('swayidle', 1), None]
        first, second = Mock(), Mock()
        first.poll.return_value = second.poll.return_value = None

        def resume(*args):
            idle.handle_event('after-resume', self.runtime, lock=self.lock)
            return [], b''

        with patch('idle.subprocess.Popen', return_value=listener) as launch, \
                patch('idle.start_input_monitor', side_effect=[first, second]) as start, \
                patch('idle.read_deadlines', side_effect=resume), \
                patch('idle.visible_media_playing', return_value=False), patch('idle.signal.signal'):
            idle.watch(self.runtime)
        launch.assert_called_once()
        self.assertEqual(start.call_count, 2)
        first.terminate.assert_called_once()
        self.lock.assert_called_once_with('wake')

    def test_deadline_stream_keeps_partial_records(self):
        read_fd, write_fd = os.pipe()
        with os.fdopen(read_fd, 'rb') as stream, os.fdopen(write_fd, 'wb', buffering=0) as writer:
            writer.write(b'INFO qml: sway-idle-deadlines: 1')
            updates, pending = idle.read_deadlines(stream, b'')
            self.assertEqual(updates, [])
            writer.write(b'10\nINFO qml: sway-idle-deadlines: 111\n')
            self.assertEqual(idle.read_deadlines(stream, pending), ([BATTERY, MAINS], b''))


class MediaTests(unittest.TestCase):
    def is_playing(self, status, visible):
        def reply(args, **kwargs):
            if args[0] == 'swaymsg':
                window = {'pid': 42, 'visible': visible, 'nodes': [], 'floating_nodes': []}
                return json.dumps({'nodes': [], 'floating_nodes': [window]})
            if args[-1] == 'ListNames':
                return json.dumps({'data': [['org.mpris.MediaPlayer2.arbitrary_player']]})
            if args[-1] == 'PlaybackStatus':
                return json.dumps({'data': status})
            return json.dumps({'data': [42]})

        with patch.dict(os.environ, {'XDG_VTNR': ''}), \
                patch('idle.subprocess.check_output', side_effect=reply):
            return idle.visible_media_playing()

    def test_any_visible_mpris_player_counts_as_activity(self):
        self.assertTrue(self.is_playing('Playing', visible=True))

    def test_paused_or_hidden_player_does_not_hold_lock(self):
        self.assertFalse(self.is_playing('Paused', visible=True))
        self.assertFalse(self.is_playing('Playing', visible=False))

    def test_media_does_not_hold_idle_behind_the_tty_locker(self):
        console = Mock()
        console.exists.return_value = True
        console.read_text.return_value = 'tty3\n'
        with patch.dict(os.environ, {'XDG_VTNR': '1'}), patch('idle.ACTIVE_CONSOLE', console), \
                patch('idle.subprocess.check_output') as command:
            self.assertFalse(idle.visible_media_playing())
        command.assert_not_called()


if __name__ == '__main__':
    unittest.main()
