import QtQuick
import Quickshell
import Quickshell.I3
import Quickshell.Io
import Quickshell.Wayland

Scope {
    id: state

    property var workspaces: []
    property bool refreshPending: false

    function hasWindows(node) {
        const isWindow = (node.type === "con" || node.type === "floating_con")
            && ((node.pid ?? 0) > 0 || (node.window ?? null) !== null
                || (node.app_id ?? null) !== null || (node.shell ?? null) !== null);
        return isWindow || node.nodes.some(state.hasWindows) || node.floating_nodes.some(state.hasWindows);
    }

    function readTree(tree) {
        // Layout, activation and window presence must come from the same IPC reply.
        const next = [];
        for (const output of tree.nodes) {
            if (output.type !== "output" || !output.active)
                continue;
            for (const workspace of output.nodes) {
                if (workspace.type !== "workspace" || workspace.num < 1)
                    continue;
                next.push({
                    name: workspace.name,
                    number: workspace.num,
                    output: output.name,
                    active: workspace.name === output.current_workspace,
                    hasWindows: state.hasWindows(workspace)
                });
            }
        }
        workspaces = next;
    }

    function refresh() {
        if (treeProcess.running)
            refreshPending = true;
        else
            treeProcess.running = true;
    }

    Component.onCompleted: refresh()

    I3IpcListener {
        subscriptions: ["workspace", "window", "output"]
        onIpcEvent: event => {
            if (event.type !== "window" || ["new", "close", "move", "floating"]
                    .includes(JSON.parse(event.data).change))
                Qt.callLater(state.refresh);
        }
    }

    // Sway can omit window::move when a window is dragged into an empty workspace.
    Instantiator {
        model: ToplevelManager.toplevels

        delegate: Connections {
            required property Toplevel modelData
            target: modelData

            function onScreensChanged() { Qt.callLater(state.refresh); }
        }
    }

    // A floating window can change workspaces while it still spans the same screens.
    Timer {
        interval: 500
        repeat: true
        running: ToplevelManager.toplevels.values.some(window => window.screens.length > 1)
        onTriggered: {
            if (!treeProcess.running)
                state.refresh();
        }
    }

    Connections {
        target: I3
        function onConnected() { state.refresh(); }
    }

    Process {
        id: treeProcess
        command: ["swaymsg", "-r", "-t", "get_tree"]
        stdout: StdioCollector { id: treeOutput }
        onExited: exitCode => {
            // Keep showing the last complete snapshot while handling newer events.
            if (state.refreshPending) {
                state.refreshPending = false;
                Qt.callLater(state.refresh);
                return;
            }
            if (exitCode === 0) {
                try {
                    state.readTree(JSON.parse(treeOutput.text));
                } catch (error) {
                    console.warn("Could not read Sway workspaces:", error);
                }
            }
        }
    }
}
