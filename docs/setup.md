# 从两条规则到方向锁定

## 准备

参考组合为 Lawnchair 15 Beta 3、Daijishō 1.5.0 (416)、Automation 1.8.8（`com.jens.automation2`）、X5 Lite Android 模式。先确认手机允许旋转桌面，两个应用都能独立打开。保留原桌面和配置，记录原来的默认 HOME 与方向策略。

电脑安装 PowerShell 7、JDK 17 和 Android SDK。设置 JAVA_HOME、ANDROID_HOME，SDK 中需有 platform-tools、platforms/android-35 和 build-tools/35.0.0。用数据线连接唯一一台已授权的 V2309A，在手机上自行处理 USB 调试、跨应用启动等确认。

```powershell
$adb = "$env:ANDROID_HOME/platform-tools/adb.exe"
& $adb devices
& $adb shell wm fixed-to-user-rotation
& $adb shell wm user-rotation
& $adb shell settings get system accelerometer_rotation
& $adb shell settings get system user_rotation
& $adb shell settings get global pocketos_x5
```

参考机初始策略为 `default`，自定义信号初始为 `null`。若已有其他工具控制策略或同名信号，先排查冲突。ADB 输出含设备标识，请勿整段贴到公开讨论区。

## Automation

在可信来源安装 Automation，启用其服务，按需允许后台弹出和修改系统设置。写入 Global 需要额外的 WRITE_SECURE_SETTINGS，权限范围比本项目用到的设置更广。仅在信任应用且确认需要时授权，先记录它是否已有该权限。

```powershell
& $adb shell pm grant com.jens.automation2 android.permission.WRITE_SECURE_SETTINGS
```

在“规则”页新增两条启用的规则，已有同类规则时直接编辑，避免重复。触发器选“收到广播”，按表中顺序添加动作。设置动作在部分中文版本里叫“集合系统设置”。

| 步骤 | 接入 | 断开 |
| --- | --- | --- |
| 广播 | android.hardware.usb.action.USB_DEVICE_ATTACHED | android.hardware.usb.action.USB_DEVICE_DETACHED |
| 启动另一个程序 | com.magneticchen.daijishou / com.magneticchen.daijishou.activities.BootstrapActivity | com.bbk.launcher2 / com.bbk.launcher2.Launcher |
| System · Int | accelerometer_rotation = 0 | accelerometer_rotation = 0 |
| System · Int | user_rotation = 3 | user_rotation = 0 |
| Global · String | pocketos_x5 = 1 | pocketos_x5 = 0 |

长按规则，依次手动运行接入、断开。核对前台和信号。断开后的参考行为是竖屏锁定。这里的断开目标只适用于参考 vivo 机型。在系统设置里将默认 HOME 设为日常桌面，其他机型必须先替换断开目标。手柄长按 MODE 使用独立的 JoySnap 补丁打开 Lawnchair。手动运行只能验证规则，不能证明硬件已识别。

## 监听器

从根目录执行 README 的构建和 start 命令。运行 status，未连接手柄时应看到 `Listening: True`、`default`、`lock 0` 和 `0`（以手动运行断开规则后为例）。更换代码前先 stop，再构建并启动。

程序在手机的 `/data/local/tmp/pocket-rotation` 中运行，使用 Android 内部 InputManagerGlobal 接口监听输入设备变化，约 300 毫秒和 2.2 秒后检查，并每 15 秒复核。只在 13623/4374 和信号 1 同时满足时锁定。系统升级可能导致接口变动。它没有开机自启，系统也可能终止进程。关机或进程异常退出时固定策略可能残留。

## 停用与恢复

1. 拔出手柄，接回唯一的授权手机，执行 `pwsh -NoProfile -File tools/rotation.ps1 stop`。检查 `Listening: False` 和原来的方向策略。
2. 禁用新建的两条规则。若改的是已有规则，移除新增信号动作，按记录恢复其他值。
3. 仅当确认原策略是 default 且残留强制锁定来自本程序时，执行 `& $adb shell wm fixed-to-user-rotation default`。按照安装前的记录恢复两项 System 值。
4. 仅当原信号不存在时执行 `& $adb shell settings delete global pocketos_x5`。若上面的授权仅为本项目新增且不再需要，执行 `& $adb shell pm revoke com.jens.automation2 android.permission.WRITE_SECURE_SETTINGS`。

stop 只停止监听并尝试释放本程序持有的策略，不会卸载应用、删除规则或清除设备上的程序文件。
