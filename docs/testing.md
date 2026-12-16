# 实验记录与验收清单

## 方向实验

参考设备为 vivo X100，USB-C 在左。先记录系统设置，再核对主屏实际方向。多显示器设备请定位 display 0，其他虚拟屏的旋转值可能不同。

| 条件 | 观察 |
| --- | --- |
| 关闭自动旋转，user_rotation = 3 | Daijishō 请求 SENSOR_LANDSCAPE，曾保持 90° |
| enabled_if_no_auto_rotation | 切换自动旋转开关，三次观察仍为 90° |
| enabled，user_rotation = 3 | 主屏 270°，前端进入 Bilibili HD 后仍是 270° |
| 恢复 default | 可恢复原有日常方向策略 |

Bilibili HD 2.0.1 全屏实验中，视频与文字方向一致。ADB 双击后媒体状态依次为暂停、播放、暂停，位置由 95.25 秒推进到 98.62 秒。此项只验证模拟输入。

本地早期测试版本模拟硬件在场时锁定成功，随后释放。公开版本已经删除模拟开关。真实输入监听器能启动并识别未插入状态。公开构建与参考部署文件 SHA-256 均为 `b15fa4c6ded6a642422298f68adc60de69f1e29e1da05f7b4110fa639a53697f`，不同构建工具可能产生不同摘要。

## 一轮实体验收

- [ ] 运行 status 确认在线，记下拔线时间。数据线和手柄共用接口。
- [ ] 接 X5 Lite，确认打开游戏桌面，转动手机验证方向不会反转。
- [ ] 短按 MODE 回到 Daijishō，长按到 Lawnchair，再试 View 直通切换。移动摇杆，检查四角可达、方向正确和旋转后坐标。
- [ ] 进入 HD，手柄点全屏、暂停，手指双击恢复，确认字幕方向。
- [ ] 拔出后确认回到原生桌面，竖屏锁定。接回电脑查看 status 和下方日志，寻找 lock enabled lock 3 以及 restored default。
- [ ] 重启后重新启动监听器，重复一轮。记录断线、进程退出与恢复结果。

```powershell
& "$env:ANDROID_HOME/platform-tools/adb.exe" shell tail -20 /data/local/tmp/pocket-rotation/listener.log
```

反馈时请去掉设备序列号、账号、路径、通知、个人应用列表和完整日志。

手动运行接入、断开规则后，参考机的前台和主屏实测分别为 Daijishō 270°、vivo 系统桌面 0°。已验证显式启动 Lawnchair 后使用系统 HOME 返回原生桌面。前一次启动的监听进程曾在后续检查中消失，原因未明。请检查拔线后的存活情况，避免仅凭自动化信号判定强制旋转生效。
