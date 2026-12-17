[English](README.md) · **简体中文**

# PocketOS

**把日常用的 Android 手机变成一台插上手柄就能玩的掌机。**

PocketOS 是一套免 Root 的配置方案，附带旋转控制程序和手柄补丁。日常使用手机原生桌面，接上手柄后由 Automation 打开 Daijishō。安装可选的 JoySnap 补丁后，长按 X5 Lite 的 MODE 可打开 Lawnchair，短按回到游戏库。游戏在手机上运行，电脑只负责部署和维护。

> **实验性项目** · 参考设备为 vivo X100（V2309A，OriginOS 5 / Android 15）和 GameSir X5 Lite。两条规则已分别手动运行，270° 全屏视频已验证。真实插拔全流程、拔线后监听存活和实体光标操作还需要验证。

## 为什么要写这个工具？

把 USB-C 接口放在左手边时，这台 X100 需要旋转到 270°。但即使 Android 的 `user_rotation` 已经是 `3`，Daijishō 仍会请求感应横屏，让画面回到 90°。只查设置值，很容易以为问题解决了。

PocketOS 在手柄接入期间临时让系统遵循用户指定的方向。手柄移除后释放这项策略，避免把其他应用也长期锁死。

| 场景 | 由 Automation 执行 | 由手机端辅助程序执行 |
| --- | --- | --- |
| 接入 | 打开 Daijishō，设为 270°，写入信号 1 | 核对 X5 Lite 的 VID/PID 后启用固定方向 |
| 拔出 | 返回原生桌面，锁定竖屏，写入信号 0 | 恢复系统默认方向策略 |

**注意**　Automation 的 USB 广播规则是通用的，其他 USB 外设也可能触发桌面切换。设备识别只保护辅助程序的强制锁定步骤。

## 从哪里开始？

1. **先搭好游戏库。** 按 [桌面与游戏库指南](docs/library.md) 配置一个游戏平台，确认能进入游戏并正常返回。只想用游戏库，可以停在这里。
2. **再配置 USB 自动化。** 按 [接入、断开与回退](docs/setup.md) 添加两条规则。先手动运行，确认目标应用和旋转方向符合自己的设备。
3. **遇到强制反向再部署监听器。** 当前脚本限定 V2309A，使用 Windows、PowerShell 7、JDK 17 和 Android SDK。需要 USB 调试，手机重启后需重新连接电脑启动一次。
4. **可选的手柄光标。** [JoySnap 补丁与按键表](docs/joysnap.md) 提供前端快捷键、横竖屏光标重映射和翻页保护。使用原生手柄的游戏可切换直通模式。
5. **使用 Minecraft Java 26.3 时**，参见 [FCL 手柄、键盘与图形故障排查](docs/fcl.md)，按需在本机生成适用于 Mali 的 OpenGL 着色器兼容包。

### 在仓库根目录运行

先按安装指南配置环境变量和两条规则。构建仅在电脑上进行，`start` 会向手机复制程序并以 ADB shell 身份运行。

```powershell
pwsh -NoProfile -File tools/build-rotation.ps1
pwsh -NoProfile -File tools/rotation.ps1 start
pwsh -NoProfile -File tools/rotation.ps1 status
pwsh -NoProfile -File tools/rotation.ps1 stop
```

## 哪些已经验证？

| 项目 | 当前证据 |
| --- | --- |
| 双桌面 | 两条规则手动运行后，分别进入游戏前端和日常桌面，信号为 1 和 0 |
| 方向与视频 | 主屏实测 ROTATION_270，Bilibili HD 全屏播放，ADB 模拟双击暂停和恢复成功 |
| 构建 | 公开脚本生成的程序与参考机部署版本 SHA-256 一致 |
| 实体手柄 | 仍待验证完整插拔、左右方向、实体按键、手指触控、长时间运行和重启恢复 |

参见 [实验记录与验收清单](docs/testing.md)。欢迎提交其他机型的实测结果。请只附系统版本、手柄型号、复现步骤和必要的脱敏读数。

## 许可与致谢

本项目的原创代码和文档采用 [MIT](LICENSE)。JoySnap 补丁保留[上游许可](reference/JoySnap-LICENSE.txt)。感谢 [Lawnchair](https://github.com/LawnchairLauncher/lawnchair)、[Daijishō](https://github.com/TapiocaFox/Daijishou)、[JoySnap](https://github.com/water-fall-lu/JoySnap) 和 Automation 的开发者。

项目不分发第三方 APK、游戏、固件、密钥或个人配置。请使用自己有权使用的内容。

参阅 [ADB 实机诊断](docs/diagnostics.md) 和 [本地双模型工作流](docs/workflow.md)。
