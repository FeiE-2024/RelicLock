# RelicLock · 原神圣遗物锁定辅助

![RelicLock](docs/screenshots/hero.png)

![Platform](https://img.shields.io/badge/platform-Windows%2010%20%7C%2011-007AFF?style=flat-square)
![Version](https://img.shields.io/badge/version-v1.0.0-34C759?style=flat-square)
[![License: GPL-3.0](https://img.shields.io/badge/license-GPL--3.0-5856D6?style=flat-square)](LICENSE)

**少移一次鼠标，少点一次锁。**  
RelicLock 是给《原神》圣遗物方便锁定/解锁小工具，白色 Apple 风格界面，常驻屏幕左上角。**光标停在圣遗物列表上，按一下你设定的鼠标侧键或键盘键**，它会移到圣遗物的 解锁/锁定 按钮、单击一次左键，等待设定时间后再把光标送回原位。

**[下载最新版](../../releases/latest)** · [它有什么用](#它有什么用) · [30 秒上手](#30-秒上手) · [用前校准](#用前必读先校准锁定按钮位置) · [界面预览](#界面预览) · [从源码构建](#从源码构建)

> [!WARNING]
> **用前必读：先校准锁定按钮位置！**
>
> 首次使用、更换分辨率、主显示器或 UI 缩放后，请先点面板右上角 **⚙ 齿轮 → 校准**，在 3 秒内把光标移到游戏详情页右侧的 **绿色锁形按钮中心** 并保持不动。未校准就触发，点击可能落在别处。

## 它有什么用

每次解锁圣遗物，都要把鼠标从列表移到右侧很小的绿色锁形按钮、点一下、再移回来。RelicLock 把这一串动作变成一个键：

- **你只需要**：把光标停在圣遗物列表的任意位置，按一下触发键。
- **RelicLock 会做**：记住光标当前位置 → 移到详情页的绿色锁形按钮 → 单击左键 → 等待设定时间 → 把光标送回原位（或等你再按一次触发键返回）。
- **结果**：当前圣遗物的锁定状态切换一次。想解锁时，请先选一个**处于锁定状态**的圣遗物。

工具只使用系统级键鼠监听与输入模拟，不读取游戏内存、不修改游戏文件、不发送网络请求。

## 30 秒上手

1. **启动**：运行 `RelicLock.exe`（单文件 EXE 可直接双击；ZIP 请先解压）。面板会出现在屏幕左上角，绿色状态显示 **就绪**。
2. **先校准**：在游戏里选中一个正在锁定的圣遗物，打开右侧详情页，找到绿色锁形按钮。点面板右上角 **⚙ 齿轮** → **校准**，在 3 秒倒计时内把光标移到绿色锁形按钮中心并保持不动，倒计时结束后会自动记录并保存。顺手设好触发键、返回等待和返回方式，再点 **完成** 收起面板。
3. **开始用**：把光标放在圣遗物列表上，按触发键。工具会移到绿色锁形按钮、单击左键、等待后返回。要解锁就选锁定中的条目；要上锁就选未锁定的条目。

> 不知道用哪个键？先用默认的**鼠标侧键 1**；想改键就在设置里点 **录入**，再按下想要的鼠标键或键盘键。

## 一次操作的完整流程

```text
光标停在圣遗物列表
        │
        ▼
   按一下触发键
        │
        ▼
 记录当前光标位置 ──► 移到绿色锁形按钮 ──► 单击左键
                                              │
                                              ▼
                                       等待设定时间
                                              │
                        自动返回：到时回到原位 ◄─┤
                        手动返回：再按一次触发键 ◄┘
```

## 界面预览

| 收起状态 | 设置展开 |
| --- | --- |
| <img src="docs/screenshots/panel_compact.png" width="380" alt="RelicLock 收起状态"> | <img src="docs/screenshots/panel_expanded.png" width="380" alt="RelicLock 设置展开"> |

收起时只占左上角一小条；点右上角 **齿轮** 展开设置，点 **完成** 收起，点 **×** 退出程序。

## 用前必读：先校准锁定按钮位置

这一步决定工具点击哪里，请先做完再触发：

1. 在游戏里选中一个正在锁定的圣遗物，打开右侧详情页，找到绿色的锁形按钮。
2. 点面板右上角的 **⚙ 齿轮**，再点 **校准**。
3. 在 3 秒倒计时内，把光标移到 **右侧详情页的绿色锁形按钮中心**，保持不动；倒计时结束后自动记录并保存。

> **校准对象是右侧详情页的绿色锁形按钮，不是左侧列表里的小锁标记。**

校准完成后，面板会显示类似 `88.36% · 40.76%` 的位置数值。出厂默认值对应 2560×1440 画面的一种界面布局，你的分辨率、UI 缩放或界面位置不同时，请重新校准。

**这些情况下需要重新校准：**

- 更换游戏分辨率或 Windows 显示缩放；
- 切换全屏、无边框窗口或窗口模式；
- 更换主显示器；
- 游戏界面布局更新；
- 触发后发现光标没有落在绿色锁形按钮上。

## 设置项说明

| 设置项 | 作用 |
| --- | --- |
| 触发按键 | 在列表中选择，或点 **录入** 后按下想要的键；支持鼠标左键 / 中键 / 右键 / 侧键 1 / 侧键 2，以及任意非修饰键的键盘按键。录入时按 `Esc` 取消。默认是鼠标侧键 1。 |
| 锁定按钮位置 | 显示当前校准的按钮位置；点 **校准** 重新采集。 |
| 返回等待 | 单击锁定按钮后停留多久再返回，范围 `0.1–9.9` 秒，按 `0.1` 秒步进，默认 `0.5` 秒。 |
| 返回方式 | **自动返回**：到时间自动回到原光标位置；**手动返回**：停在锁定按钮处，等你再按一次触发键后返回。 |

## 下载与安装

前往 **[Releases](../../releases/latest)** 下载最新版本。发布页提供：

| 文件 | 说明 |
| --- | --- |
| `RelicLock-v1.0.0-win-x64.exe` | 单文件绿色版，双击即用，无需安装 Python |
| `RelicLock-v1.0.0-win-x64.zip` | 便携压缩包，包含 EXE、README、LICENSE 与第三方声明 |
| `SHA256SUMS.txt` | 发布文件的 SHA-256 校验值 |

系统要求：Windows 10 / 11 x64。版本更新见 [RELEASE_NOTES.md](RELEASE_NOTES.md)。

EXE 未签名，首次运行时 Windows SmartScreen 可能显示提示；选择“更多信息 → 仍要运行”即可。也可以从源码直接运行，见[从源码构建](#从源码构建)。

校验下载文件（PowerShell）：

```powershell
Get-FileHash .\RelicLock-v1.0.0-win-x64.exe -Algorithm SHA256
```

## 常见问题

**按了触发键没有反应？**  
确认面板状态为“就绪”，并且当前按键与“触发按键”一致。游戏以管理员权限运行时，请同样以管理员权限启动 RelicLock；游戏独占全屏模式可能拦截输入模拟，建议使用无边框窗口模式。

**点偏了 / 点到别的圣遗物？**  
重新校准，确认光标停在右侧详情页的绿色锁形按钮中心，并保持当前分辨率、UI 缩放和校准当时一致。

**解锁后怎么又锁回去了？**  
每触发一次会单击一次锁定按钮，锁定状态切换一次；重复触发会再次切回去。解锁时只对锁定中的条目按一次即可。

**手动返回怎么回？**  
再按一次触发键，光标就会回到刚才记录的位置。

**怎么退出程序？**  
点面板右上角的 **×**。退出时会先把光标归位，再关闭程序。设置会自动保存。

## 行为说明

- 等待期间再次按触发键会提前返回；手动模式下，再按一次触发键才会返回。
- 钩子只拦截绑定的那个按键，其它按键与鼠标操作照常传给游戏。
- 触发键支持鼠标各键，或任意非修饰键（F1–F24、字母、数字、方向键等）；Ctrl / Alt / Shift 等修饰键不单独作为绑定。
- 如果游戏以管理员权限运行，请同样以管理员权限启动 RelicLock，确保系统级输入能够送达。
- 游戏处于独占全屏模式时，系统级输入模拟可能被拦截；建议使用无边框窗口模式。

## 配置文件与日志

- 配置：`%APPDATA%\RelicLock\config.json`
- 日志：`%APPDATA%\RelicLock\reliclock.log`

删除配置文件后重启程序即可恢复默认值（触发键、返回等待、返回方式和校准位置都会重置）。

## 从源码构建

环境：Windows 10 / 11、Python 3.10+（使用 Python 3.12 构建测试）。

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python run.py
```

打包单文件 EXE：

```powershell
python -m pip install pyinstaller
python -m PyInstaller --noconfirm --clean RelicLock.spec
```

产物位于 `dist\RelicLock.exe`。首次启动会先解压到临时目录，稍等片刻即可。

运行检查：

```powershell
python -m unittest discover -s tests -v
python tools\hook_selftest.py
```

`hook_selftest.py` 会短暂弹出测试窗口，并实际验证鼠标 / 键盘钩子、点击注入与光标归位，共 19 项检查。

重新生成界面预览图：

```powershell
python tools\render_preview.py
python tools\render_hero.py
```

## 项目结构

```text
reliclock/
  __init__.py     版本号
  config.py       配置模型、校验与 JSON 读写
  winapi.py       Win32 全局钩子、SendInput 引擎与状态机
  widgets.py      图标与自绘控件
  window.py       主窗口与交互编排
  main.py         入口、单实例、日志与异常处理
assets/           应用图标（PNG / ICO）
docs/screenshots/ 界面预览与 README 主图
licenses/         第三方许可证全文
release/          v1.0.0 发布资产（用于上传到 GitHub Releases）
tests/            单元测试
tools/            图标、预览、主图生成、发布包构建与钩子自检
RelicLock.spec    PyInstaller 打包配置
run.py            开发入口
```

## 发布

发布包内的 `release/` 目录存放已经构建好的发布资产，默认不随源码提交；它们用于 GitHub Releases 页面的“Attach binaries”。完整步骤见 [docs/PUBLISHING.md](docs/PUBLISHING.md)，版本说明见 [RELEASE_NOTES.md](RELEASE_NOTES.md)。

## 已知限制

- 工具不判断圣遗物当前是否锁定；对已解锁的圣遗物触发会把它重新锁上。请只对锁定中的条目使用。
- 换分辨率、全屏 / 窗口模式、UI 缩放或游戏界面改版后，需要重新校准按钮位置。
- 触发键、按键监听与点击模拟均为 Windows 平台实现，暂不支持 macOS / Linux。

## 许可证

本项目以 **GNU General Public License v3.0** 发布，详见 [LICENSE](LICENSE)。

第三方组件及其许可证见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) 与 [licenses/](licenses/)。
