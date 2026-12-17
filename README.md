**English** · [简体中文](README.zh-CN.md)

# PocketOS

**Turn your everyday Android phone into a gaming handheld when you plug in a controller.**

Keep your phone’s stock launcher for everyday use. Automation opens Daijishō when you connect a controller. With the optional JoySnap patches, hold MODE on the X5 Lite to open Lawnchair and tap MODE to return to Daijishō. Games run on the phone. You only need a computer for setup and maintenance. No root access is required.

> **Experimental** · The reference setup pairs a vivo X100 (V2309A, OriginOS 5 / Android 15) with a GameSir X5 Lite. Both USB rules have been run manually, and full-screen video has been tested at 270°. We still need to verify the full plug-and-unplug sequence, whether the listener survives USB cable removal, and how the cursor responds to the physical controller.

## Why does screen rotation need a helper?

With the USB-C port on the left, the X100 needs a 270° rotation. Even when Android reports `user_rotation=3`, Daijishō can request sensor-based landscape mode and flip the display back to 90°. Checking the setting alone can miss an upside-down screen.

The helper temporarily tells Android to honor your chosen orientation while the controller is connected. It releases that policy on disconnect so other apps can rotate normally.

| Event | Automation rule | On-device helper |
| --- | --- | --- |
| Connect | Open Daijishō, set 270°, and write signal `1` | Check the X5 Lite’s USB vendor and product IDs before locking rotation |
| Disconnect | Return to the stock launcher, lock portrait mode, and write signal `0` | Restore the system’s default rotation policy |

**USB device matching only applies to the helper.** Automation listens for generic USB broadcasts, so other USB accessories can also trigger a launcher switch.

## Getting started

The detailed guides linked below are in Simplified Chinese.

1. **Set up the game library.** Follow the [launcher and game library guide](docs/library.md) to add one platform. Launch a game and return to the library. If you only want a game library, you can stop here.
2. **Configure USB automation.** Add both rules from the [setup and rollback guide](docs/setup.md). Run each manually to check that the correct app opens and the screen faces the right way.
3. **Add the rotation listener if the screen flips.** The deployment script currently targets the V2309A only. It requires Windows, PowerShell 7, JDK 17, the Android SDK, and USB debugging. After each phone reboot, reconnect to the computer and start the listener again.
4. **Optionally control the cursor with your gamepad.** The [JoySnap patches and button mappings](docs/joysnap.md) add a Daijishō shortcut, remap cursor coordinates when the display rotates, and prevent overlapping swipe gestures. Switch to passthrough mode for games with native controller support.
5. **If you use Minecraft Java 26.3**, see [FCL input and graphics troubleshooting](docs/fcl.md) for controller mapping, the on-screen keyboard, and a local OpenGL shader workaround for Mali GPUs.

### Build and run the listener

Set the environment variables and configure both rules in the setup guide first. Run these commands from the repository root. The build runs on your computer. The `start` command copies the helper to the phone and runs it as the ADB shell user.

```powershell
pwsh -NoProfile -File tools/build-rotation.ps1
pwsh -NoProfile -File tools/rotation.ps1 start
pwsh -NoProfile -File tools/rotation.ps1 status
```

To stop the listener, reconnect the phone and run:

```powershell
pwsh -NoProfile -File tools/rotation.ps1 stop
```

## What has been tested?

| Area | Result |
| --- | --- |
| Launcher switching | Manual rule execution opened Daijishō at 270° and returned to the stock vivo launcher at 0°. The separate Lawnchair activity also opened successfully. |
| Rotation and video | The primary display reported `ROTATION_270`. Bilibili HD played full-screen video, and simulated double taps over ADB paused and resumed playback. |
| Build | The public build script produced a JAR with the same SHA-256 hash as the one deployed on the reference phone. |
| Physical controller | Plugging and unplugging, left/right orientation, hardware buttons, finger input, extended use, and recovery after reboot still need testing. |

See the [test notes and checklist](docs/testing.md). Reports from other devices are welcome. Please include only your OS version, controller model, steps to reproduce, and relevant readings with personal information removed.

## License and credits

Original code and documentation are available under the [MIT License](LICENSE). The JoySnap patches retain the [upstream license](reference/JoySnap-LICENSE.txt). Thanks to the developers of [Lawnchair](https://github.com/LawnchairLauncher/lawnchair), [Daijishō](https://github.com/TapiocaFox/Daijishou), [JoySnap](https://github.com/water-fall-lu/JoySnap), and Automation.

PocketOS does not distribute third-party APKs, games, firmware, keys, or personal configurations. Use only content you have the right to use.

See [ADB diagnostics](docs/diagnostics.md) and the [local two-model workflow](docs/workflow.md).
