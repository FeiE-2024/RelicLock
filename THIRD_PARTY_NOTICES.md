# 第三方组件与许可证声明

RelicLock 本身以 GNU General Public License v3.0 发布，全文见仓库根目录的 [LICENSE](LICENSE)。

Windows 发布包使用 PyInstaller 打包，运行时包含或依赖以下第三方组件。各组件的版权归其原作者所有，并按下表所列许可证提供。本项目在 GPL-3.0 许可下使用这些组件。

| 组件 | 版本 | 许可证 | 项目主页 / 许可证 |
| --- | --- | --- | --- |
| PySide6-Essentials | 6.12.1 | LGPL-3.0-only OR GPL-2.0-only OR GPL-3.0-only | https://pypi.org/project/PySide6-Essentials/ |
| Qt 6 | 6.12.1 | LGPL-3.0 / GPL-3.0 / 商业许可 | https://www.qt.io/licensing/open-source-lgpl-obligations |
| shiboken6 | 6.12.1 | LGPL-3.0-only OR GPL-2.0-only OR GPL-3.0-only | https://pypi.org/project/shiboken6/ |
| PyInstaller | 6.22.3 | GPL-2.0-or-later，附 bootloader 特殊例外 | https://pyinstaller.org/en/stable/license.html |
| Python | 3.12.10 | PSF-2.0 | https://docs.python.org/3/license.html |
| Pillow | 13.0.0 | MIT-CMU | https://python-pillow.org/ |

说明：

- PySide6 / Qt 在本项目中按 GPL-3.0 开源许可选项使用。对应的 Qt 动态库随单文件 EXE 一起分发。
- PyInstaller 仅作为构建工具使用；其 bootloader 的特殊例外允许构建并分发采用其他许可证的程序。许可证全文见 [licenses/PyInstaller-COPYING.txt](licenses/PyInstaller-COPYING.txt)。
- Pillow 仅用于 `tools/` 下的图标、预览图生成与主图渲染，不参与 RelicLock 的运行时点击逻辑。
- Python 与 Qt 的许可证全文可从上述官方页面获取；仓库同时在 [licenses/](licenses/) 中附带 LGPL-3.0、GPL-2.0、Pillow、Python 与 PyInstaller 的许可证文本。

如果你再分发本项目的二进制文件，请保留本声明、根目录 `LICENSE` 与 `licenses/` 目录。
