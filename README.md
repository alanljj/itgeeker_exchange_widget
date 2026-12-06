<div align="center">

# ITGeeker Exchange Widget

![License: Mulan PSL v2](https://img.shields.io/badge/license-Mulan%20PSL%20v2-blue.svg)
![Version](https://img.shields.io/badge/version-1.3.7.0-green)
![Platform](https://img.shields.io/badge/platform-Windows-0078d4)
![Python](https://img.shields.io/badge/python-3.14%2B-blue)
![Build](https://img.shields.io/badge/build-no%20CI-lightgrey) `build status / no CI configured`

把汇率贴在桌面的开源浮动小工具。无边框、置顶、可拖拽,内置 60+ 货币,
Frankfurter / ExchangeRate-API 双数据源,断网回退本地缓存,
支持开机自启、红涨绿跌与双向换算。专为不想为看个汇率点开浏览器的人准备。

[GitHub 仓库](https://github.com/itgeeker/itgeeker_exchange_widget) ·
[Gitee 仓库](https://gitee.com/itgeeker/itgeeker_exchange_widget) ·
[ITGeeker.net](https://www.itgeeker.net)

</div>

---

## 项目简介

**ITGeeker Exchange Widget**(简称 IEW)是由 [ITGeeker.net](https://www.itgeeker.net) 出品的
Windows 桌面汇率浮动小工具,当前应用版本为 **1.3.7.0**(取自 `core/config.py`)。
默认常驻桌面的无边框小窗会展示一对货币的实时汇率,可同时打开多对货币并行监控,
桌面角落一眼就能看到 USD→CNY、USD→EUR 等报价。

技术栈基于 Python 3.14+ 与 PySide6。数据源首选 Frankfurter(欧洲央行背书的免费 API),
失败时自动切换到 ExchangeRate-API,断网时回退到本地 5 分钟缓存。
项目整体以木兰宽松许可证 v2 开源,可自由用于个人或商用场景。

> 汇率数据来自第三方免费 API,仅供一般参考,不构成投资、汇兑或跨境结算依据。
> 涉及真实资金往来请以银行或持牌机构报价为准。

---

## 功能特性

- 💱 **悬浮小窗**:无边框、置顶、可拖拽,自动保存位置,关闭后保留记录。
- 🌍 **60+ 货币**:内置 USD、CNY、JPY、EUR、HKD、KRW 等全球货币,支持模糊搜索。
- 📈 **涨跌提示**:与前一日收盘汇率比较,沿用中文用户习惯的红涨绿跌。
- 🔁 **双向换算**:嵌入式输入框,边输边算。
- 🔌 **双数据源**:Frankfurter 为主,ExchangeRate-API 备用,断网回退本地缓存。
- 🪟 **多窗口并行**:同时监控多对货币,数据彼此独立。
- 🛎 **系统托盘**:双击显示全部窗口,菜单动态罗列当前货币对。
- 🎨 **深色主题**:字体大小、背景透明度可调。
- 🚀 **开机自启**:写入 Windows 注册表 `HKCU\Software\Microsoft\Windows\CurrentVersion\Run`,无需管理员权限。
- 📦 **单文件 EXE**:PyInstaller 打包,可选 UPX 压缩,便于分发。

Windows 是主要支持的桌面平台。源码本身可在 macOS / Linux 上运行,
但上述开机自启仅在 Windows 生效。

---

## 运行截图

![ITGeeker Exchange Widget 运行截图](static/screenshot.png)

---

## 快速上手

### 环境要求

- Python **3.14 及以上**(以 `pyproject.toml` 中 `requires-python` 为准)。
- Windows / macOS / Linux 均可运行,**开机自启仅 Windows 生效**。
- 网络环境:首次启动需联网拉取汇率,之后可离线查看最近一次缓存。

### 安装

```bash
git clone https://github.com/itgeeker/itgeeker_exchange_widget.git
cd itgeeker_exchange_widget

# 推荐使用虚拟环境
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
# source .venv/bin/activate

pip install -r requirements.txt
```

`requirements.txt` 列出的依赖:`PySide6>=6.6.0`、`requests>=2.31.0`、
`aiohttp>=3.9.0`、`Pillow>=10.0.0`,`pyinstaller>=6.0.0` 仅在打包时需要。

### 启动

```bash
python main.py
```

启动后桌面会浮现一个默认显示美元 USD 对人民币 CNY 的无边框悬浮窗,
系统托盘同时出现 💱 图标。

### 打包为 Windows EXE

```bash
# 推荐：根目录一键脚本
python build.py            # uv 环境：uv run python build.py
# 等价：
pyinstaller build.spec --clean --noconfirm
```

产物位于 `dist/ITGeekerExchangeWidget.exe`。可选安装 UPX 以进一步压缩体积。

**保留前一版本**：每次打包前，如果 `dist/ITGeekerExchangeWidget.exe` 已存在，
会把它**重命名**为 `ITGeekerExchangeWidget_v<版本号>.exe`（例如 `_v0.8.3.exe`）并**保留不删**，
再产出新的 `dist/ITGeekerExchangeWidget.exe`。版本号优先读旧 exe 内嵌的 Windows 版本信息，
回退读 `version_info.txt` 的 `ProductVersion` / `core/config.py` 的 `VERSION`，再回退 `unknown`；
目标已存在时追加时间戳避免覆盖。

---

## 配置

用户配置文件路径:

```text
%USERPROFILE%/itgeeker_widget_config/config_exchange.json
```

首次启动会自动创建,内容大致如下:

```json
{
  "widgets": [
    {
      "id": 1,
      "base": "USD",
      "target": "CNY",
      "geometry": {"x": 100, "y": 100, "w": 280, "h": 180},
      "on_top": true,
      "closed": false,
      "keep_open": false
    }
  ],
  "global": {
    "refresh_interval_sec": 60,
    "font_size": 14,
    "bg_opacity": 90,
    "bg_color": "#1E1E1E",
    "theme": "dark",
    "auto_start": false
  }
}
```

常见字段说明:

- `refresh_interval_sec`:刷新间隔秒数,可选 `15` / `30` / `60` / `300` / `600`。
- `font_size`:小窗字号,范围 `10` 至 `24`。
- `bg_opacity`:背景透明度,范围 `30` 至 `100`。
- `auto_start`:是否开机自启,仅 Windows 生效。

---

## 贡献

欢迎以 Issue 或 Pull Request 的方式参与。

**Pull Request 流程**:

1. 在 [GitHub](https://github.com/itgeeker/itgeeker_exchange_widget) 或
   [Gitee](https://gitee.com/itgeeker/itgeeker_exchange_widget) 上 Fork 本仓库。
2. 在本地创建并切换到一条特性分支,例如 `git checkout -b feature/your-feature`。
3. 完成修改并提交,例如 `git commit -m "feat: 描述你的改动"`。
4. 将分支推送到你的 Fork,例如 `git push origin feature/your-feature`。
5. 在 GitHub 或 Gitee 上从你的 Fork 向本仓库发起 Pull Request,
   描述改动内容与关联的 Issue。

**Issue / PR 协作要点**:

- **Issue** 请尽量附:操作系统版本、Python 版本、复现步骤,以及
  `%USERPROFILE%/itgeeker_widget_config/config_exchange.json` 中的相关片段。
- **PR** 请聚焦单一改动;新增功能建议先开 Issue 讨论方向。
- 代码风格遵循仓库内现有结构。核心模块:
  - `core/config.py`:配置、Windows 注册表自启、内置货币库
  - `core/rate_fetcher.py`:多数据源抓取、缓存、涨跌计算
  - `ui/widget_window.py`:无边框悬浮小窗
  - `ui/common/style.py`:深色 QSS 主题

可拓展方向供参考:接入更多汇率 API、引入迷你 K 线、抽取 i18n、
为 Linux / macOS 适配自启等。

---

## 负责任使用说明

汇率数据由 Frankfurter、ExchangeRate-API 等第三方免费 API 提供。
作者不对其可用性、准确性或延迟做任何担保,上述服务可能变更接口、
施加限流或随时下线。IEW 在网络异常时会展示最近一次成功缓存的快照,
并不代表当前市场行情。涉及真实资金往来请以银行或持牌机构报价为准。

---

## 许可证

本项目采用 [木兰宽松许可证,第2版(Mulan PSL v2)](LICENSE) 开源。
你可以自由用于个人或商用场景,具体条款请参阅仓库根目录的
`LICENSE` 文件。