# JoySnap 手柄光标

[JoySnap](https://github.com/water-fall-lu/JoySnap) 是独立的手柄辅助应用。方向监听器不依赖它。需要用手柄点击触屏界面时再考虑这一步。无障碍服务能观察和操作屏幕，只为自己信任、核对过的构建开启。

## 三份增量补丁

基于本地 JoySnap 0.0.1 源码快照。第一份增加光标边缘安全距离，旋转时按比例重映射坐标，并避免连续滑动相互取消。第二份新增打开 Daijishō 的动作，并在暂停接管时保留短按入口。第三份让接入 X5 Lite 时的 HOME 映射打开 Lawnchair，直通时也在松键时区分短按与长按。

在干净、独立的 JoySnap 源码副本中运行以下命令。示例假设两个项目并排放置。任一步失败就停止检查版本，不要重复应用。未锁定上游精确提交，不保证适配最新版本。

```powershell
$patches = '../PocketOS/reference'
foreach ($name in 'joysnap-x5lite.patch','joysnap-daijishou-shortcut.patch','joysnap-controller-home.patch') {
    git apply --check --ignore-space-change "$patches/$name"
    if ($LASTEXITCODE) { throw 'Check source version' }
    git apply --ignore-space-change "$patches/$name"
    if ($LASTEXITCODE) { throw 'Patch failed' }
}
```

按上游说明构建。参考环境为 JDK 17、Gradle 8.7，构建副本的 compileSdk 调整到 35。自签名构建通常无法覆盖不同签名的安装，先做配置备份并验证恢复方式。不要为试用补丁直接卸载日常版本。

## 参考映射

| 操作 | 功能 |
| --- | --- |
| MODE 短按 / 长按 | 打开 Daijishō / 在 X5 Lite 上打开 Lawnchair |
| View 短按 / 长按 | 切换接管与直通 / 切换自由光标与焦点跳转 |
| A / B | 点击或长按拖动 / 返回 |
| X / Y | 调速 / 缩放 |
| LB / RB | 翻页 |

建议从速度 6 和单次滑动行程 65% 开始。进入原生支持手柄的游戏后可切到直通。请将 MODE 短按设为 OPEN_DAIJISHOU、长按设为 HOME。Android 自身的 HOME 手势仍使用系统默认桌面。实际手柄长按和厂商跨应用限制需要逐机测试。补丁不包含个人按键配置。
