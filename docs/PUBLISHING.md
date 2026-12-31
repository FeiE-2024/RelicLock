# 发布到 GitHub

这个目录已经整理成可直接初始化的仓库：源码、README、GPL-3.0 LICENSE、Release 说明和发布资产都在这里。

## 文件放在哪里

| 内容 | 位置 | 上传方式 |
| --- | --- | --- |
| 源码、README、LICENSE、测试、截图 | 根目录（除 `release/` 外） | `git push` 提交到仓库 |
| 版本说明 | `RELEASE_NOTES.md` | 复制到 GitHub Release 的描述框 |
| 可执行文件与压缩包 | `release/RelicLock-v1.0.1-win-x64.exe`、`release/RelicLock-v1.0.1-win-x64.zip`、`release/RelicLock-BetterGI-plugin-v1.0.1.zip` | 在 Release 页面作为附件上传 |
| 校验值 | `release/SHA256SUMS.txt` | 在 Release 页面作为附件上传 |

`.gitignore` 默认忽略 `release/`，因此约 39 MB 的 EXE 与压缩包不会被提交进 Git 历史；它们放在本地 `release/` 目录，等待上传到 Releases。BetterGI 插件包（约 25 KB）也放在这里，由 `tools/package_bettergi.py` 生成。

## 1. 创建 GitHub 仓库

在 GitHub 新建一个空仓库，建议命名为 `RelicLock`。不要勾选 “Add a README file”、“Add .gitignore” 或 “Choose a license”，避免与本地文件冲突。

## 2. 推送源码

打开 PowerShell，执行（把 `YOUR_GITHUB_USERNAME` 换成你的用户名）：

```powershell
cd C:\Users\Administrator\Desktop\RelicLock
git init
git add .
git commit -m "release: RelicLock v1.0.1"
git branch -M main
git remote add origin https://github.com/YOUR_GITHUB_USERNAME/RelicLock.git
git push -u origin main
```

如果 Git 尚未配置提交身份，先执行：

```powershell
git config user.name "YOUR_NAME"
git config user.email "YOUR_EMAIL"
```

推送完成后，仓库首页应显示 README、界面主图和 GPL-3.0 许可证。

## 3. 打标签并发布 Release

```powershell
git tag -a v1.0.1 -m "RelicLock v1.0.1"
git push origin v1.0.1
```

然后打开 GitHub 仓库页面：

1. 点击右侧 **Releases** → **Draft a new release**。
2. 选择标签 `v1.0.1`，标题填 `RelicLock v1.0.1`。
3. 把 `RELEASE_NOTES.md` 的内容粘贴到描述框，并保留末尾的校验命令。
4. 在 **Attach binaries** 中上传以下四个文件：
   - `release/RelicLock-v1.0.1-win-x64.exe`
   - `release/RelicLock-v1.0.1-win-x64.zip`
   - `release/RelicLock-BetterGI-plugin-v1.0.1.zip`
   - `release/SHA256SUMS.txt`
5. 点击 **Publish release**。

README 里的下载链接使用相对地址 `../../releases/latest`，发布后会自动指向最新 Release，不需要修改用户名。

## 4. 发布后检查

- 仓库首页的 README 主图、徽章和许可证链接显示正常。
- GitHub 将仓库识别为 GPL-3.0 许可证。
- Release 页面能看到 4 个附件，下载后的 EXE 能正常启动。
- 在 PowerShell 中核对下载文件的 SHA-256 与 `SHA256SUMS.txt` 一致。

## 后续版本

1. 修改 `reliclock/__init__.py` 中的 `__version__`。
2. 更新 README 徽章、下载文件名与 `RELEASE_NOTES.md`。
3. 重新构建 EXE：`python -m PyInstaller --noconfirm --clean RelicLock.spec`。
4. 生成发布资产：`python tools\build_release.py --exe dist\RelicLock.exe`。脚本会按版本号生成 `release/` 中的 EXE、ZIP 与 `SHA256SUMS.txt`。
5. 重新打包 BetterGI 插件：`python tools\package_bettergi.py`。脚本按 `bettergi-plugin/manifest.json` 的版本生成 `release/RelicLock-BetterGI-v<版本>.zip`，并把校验值加入 `SHA256SUMS.txt`。如果修改了插件，请同时更新 `bettergi-plugin/README.md` 与 `RELEASE_NOTES.md` 中的插件版本说明。
6. 更新 README 徽章、下载文件名与 `RELEASE_NOTES.md`，提交源码。
7. 创建新标签（如 `v1.0.1`），推送标签并在 Releases 上传新附件（桌面 EXE、桌面 ZIP、BetterGI 插件 ZIP、`SHA256SUMS.txt`）。
