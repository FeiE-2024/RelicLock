# RelicLock · 原神圣遗物锁定辅助

![RelicLock](docs/screenshots/hero.png)

![Platform](https://img.shields.io/badge/platform-Windows%2010%20%7C%2011-007AFF?style=flat-square)
![Version](https://img.shields.io/badge/version-v1.0.0-34C759?style=flat-square)
[![License: GPL-3.0](https://img.shields.io/badge/license-GPL--3.0-5856D6?style=flat-square)](LICENSE)

一个常驻屏幕左上角的轻量 Windows 工具：按下你设定的鼠标侧键或键盘键，它会记录光标位置，移到原神圣遗物详情页的锁定按钮并单击左键，等待设定时间后回到原位。界面采用白色 Apple 风格。

**[下载最新版](../../releases/latest)** · [界面预览](#界面预览) · [从源码构建](#从源码构建)

## 功能

- **白色 Apple 风格面板**：近白渐变卡片、浅色菜单、iOS 风格分段控件与蓝色强调色。
- **可自定义触发键**：鼠标左键 / 中键 / 右键 / 侧键 1 / 侧键 2，或任意非修饰键的键盘按键。
- **精确返回延迟**：`0.1–9.9` 秒，步进 `0.1` 秒。
- **两种返回方式**：自动返回，或等待再次按下触发键后返回。
- **位置校准**：在游戏里直接采集锁定按钮位置，按主屏百分比保存，自动适配 DPI 缩放。
- **配置自动保存**：触发键、延迟、返回方式和校准位置都会记住。
- **单实例运行**：重复启动时会提示程序已在运行。

工具只使用系统级键鼠监听与输入模拟，不读取游戏内存、不修改游戏文件、不发送网络请求。

## 下载与安装

前往 **[Releases](../../releases/latest)** 下载最新版本。发布页提供：

| 文件 | 说明 |
| --- | --- |
| `RelicLock-v1.0.0-win-x64.exe` | 单文件绿色版，双击即用，无需安装 Python |
| `RelicLock-v1.0.0-win-x64.zip` | 便携压缩包，包含 EXE、README、LICENSE 与第三方声明 |
| `SHA256SUMS.txt` | 发布文件的 SHA-256 校验值 |

系统要求：Windows 10 / 11 x64。

EXE 未签名，首次运行时 Windows SmartScreen 可能显示提示；选择“更多信息 → 仍要运行”即可。也可以从源码直接运行，见[从源码构建](#从源码构建)。

校验下载文件（PowerShell）：

```powershell
Get-FileHash .\RelicLock-v1.0.0-win-x64.exe -Algorithm SHA256
```

## 使用说明

1. 双击 `RelicLock.exe`。面板会出现在屏幕左上角，状态显示“就绪”。
2. 进入原神圣遗物界面，选中一个**当前处于锁定状态**的圣遗物，打开右侧详情页。
3. 第一次使用先点右上角齿轮：
   - **触发按键**：在列表中选择，或点“录入”后按下想要的鼠标键 / 键盘键。默认是鼠标侧键 1。
   - **锁定按钮位置**：点“校准”，随后 3 秒内把光标移到绿色锁形图标中心并保持不动；倒计时结束后自动记录并保存，无需额外确认。
   - **返回等待**：单击锁定按钮后停留多久再返回，支持 `0.1` 秒步进。
   - **返回方式**：`自动返回` 到时会回到原位；`手动返回` 会停在按钮附近，等你再按一次触发键。
4. 把光标放在圣遗物列表里任意位置，按触发键。工具会记录光标位置，移到锁定按钮并单击左键，等待后返回。
5. 点“完成”收起设置面板，或点右上角 × 退出程序；退出时会自动把光标归位。

默认锁定按钮位置对应 2560×1440 画面下的 `88.36% / 40.76%`（界面截图里绿框中的锁形图标）。你的游戏布局、分辨率或 UI 缩放不同，请重新校准。

### 行为说明

- 等待期间再次按触发键会提前返回；手动模式下，再按一次触发键才会返回。
- 钩子只拦截绑定的那个按键，其它按键与鼠标操作照常传给游戏。
- 触发键支持鼠标各键，或任意非修饰键（F1–F24、字母、数字、方向键等）；Ctrl / Alt / Shift 等修饰键不单独作为绑定。
- 如果游戏以管理员权限运行，请同样以管理员权限启动 RelicLock，确保系统级输入能够送达。
- 游戏处于独占全屏模式时，系统级输入模拟可能被拦截；建议使用无边框窗口模式。

## 界面预览

| 收起状态 | 设置展开 |
| --- | --- |
| <img src="docs/screenshots/panel_compact.png" width="380" alt="RelicLock 收起状态"> | <img src="docs/screenshots/panel_expanded.png" width="380" alt="RelicLock 设置展开"> |

## 配置文件与日志

- 配置：`%APPDATA%\RelicLock\config.json`
- 日志：`%APPDATA%\RelicLock\reliclock.log`

删除配置文件即可恢复默认值。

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
