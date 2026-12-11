import QtQuick
import Quickshell
import Quickshell.Wayland

Scope {
    id: root

    function reportDeadlines() {
        console.info("sway-idle-deadlines: " + Number(lockTimer.isIdle)
                     + Number(batteryTimer.isIdle) + Number(mainsTimer.isIdle))
    }

    IdleMonitor {
        id: lockTimer
        respectInhibitors: false
        timeout: Number(Quickshell.env("SWAY_IDLE_LOCK_SECONDS"))
        onIsIdleChanged: root.reportDeadlines()
    }

    IdleMonitor {
        id: batteryTimer
        respectInhibitors: false
        timeout: Number(Quickshell.env("SWAY_IDLE_BATTERY_SECONDS"))
        onIsIdleChanged: root.reportDeadlines()
    }

    IdleMonitor {
        id: mainsTimer
        respectInhibitors: false
        timeout: Number(Quickshell.env("SWAY_IDLE_MAINS_SECONDS"))
        onIsIdleChanged: root.reportDeadlines()
    }

    Component.onCompleted: reportDeadlines()
}
