# 实施计划：Geeker Exchange Widget v1.0.0.0

> 用 Python + PySide6 开发一个轻量级桌面汇率换算小部件  
> 开发者：技术奇客 ITGeeker.net ｜ https://www.itgeeker.net

---

## 一、项目概述

| 项 | 值 |
|---|---|
| 软件名称 | Geeker Exchange Widget |
| 版本 | v1.0.0.0 |
| 核心技术栈 | Python 3.10+, PySide6 |
| 汇率数据源 | ExchangeRate-API (https://api.exchangerate-api.com) 或 Frankfurter (免费无需 Token) |
| 图标 | Emoji 💱 通过 Pillow/ImageIO 生成 PNG |
| 项目目录 | `geeker_exchange_widget/` |
| 状态 | 🟡 规划中 |

### 核心功能

- 桌面浮动 widget 显示两种货币间的实时汇率
- 支持主流货币 + 东南亚货币共 14 种
- 当日价格变动 & 变动百分比显示
- 设置面板：增删改币种、刷新间隔、字体大小、背景透明度/颜色
- 系统托盘 💱 图标 + 统一右键菜单
- 多 widget 窗口支持（每个窗口独立币种对）
- 窗口位置/大小/配置持久化（JSON）

---

## 二、货币列表

### 2.1 默认主流货币

| 代码 | 名称 | 符号 |
|---|---|---|
| USD | 美元 | $ |
| CNY | 人民币 | ¥ |
| JPY | 日元 | ¥ |
| EUR | 欧元 | € |
| HKD | 港币 | HK$ |
| KRW | 韩元 | ₩ |
| AUD | 澳元 | A$ |
| RUB | 卢布 | ₽ |

### 2.2 东南亚货币（子分类）

| 代码 | 名称 | 符号 |
|---|---|---|
| PHP | 菲律宾比索 | ₱ |
| SGD | 新加坡元 | S$ |
| MYR | 马来西亚林吉特 | RM |
| THB | 泰铢 | ฿ |
| VND | 越南盾 | ₫ |
| IDR | 印尼盾 | Rp |

默认窗口：USD → CNY

---

## 三、项目目录结构

```
geeker_exchange_widget/
├── main.py                     # 程序入口
├── requirements.txt            # 依赖
├── README.md
├── geeker.ico                  # 托盘图标 (💱 生成)
│
├── core/
│   ├── __init__.py
│   ├── config.py               # 配置加载/保存 (QSettings 或 JSON)
│   ├── currency_manager.py     # 币种增删改管理
│   └── rate_fetcher.py         # 汇率异步获取 + 解析
│
├── ui/
│   ├── __init__.py
│   ├── widget_window.py        # 主汇率显示窗口
│   ├── settings_dialog.py      # 设置面板
│   ├── widgets/
│   │   ├── rate_display.py    # 汇率显示标签
│   │   ├── change_display.py  # 今日变动 + 百分比
│   │   └── converter_input.py # 金额输入换算
│   └── common/
│       ├── tray_menu.py       # 系统托盘 + 右键菜单
│       └── style.py           # 全局样式 / 深色主题
│
├── data/
│   ├── config.json             # 运行时配置（窗口位置/大小等）
│   ├── currencies.json         # 货币列表（用户可增删改）
│   └── cache/                  # 汇率缓存
│
└── resources/
    ├── icon.png                # 源 ICON
    └── styles.qss              # 全局样式表
```

---

## 四、分阶段实施计划

### Phase 0 — 项目初始化 🏗️

| 步骤 | 任务 | 说明 |
|---|---|---|
| 0.1 | 创建项目骨架 | 目录结构 + `requirements.txt`（PySide6, requests, aiohttp） |
| 0.2 | 生成 💱 图标 | 用 Pillow 从 Emoji 生成 256×256 PNG → 多尺寸 ICO |
| 0.3 | 版本常量 | 定义 `VERSION = "1.0.0.0"`, `APP_NAME`, 开发者信息 |
| 0.4 | 日志框架 | 使用 Python logging，输出到 `data/app.log` |

### Phase 1 — 核心汇率引擎 ⚙️（核心模块）

| 步骤 | 任务 | 说明 |
|---|---|---|
| 1.1 | REST API 选择与封装 | 优先 **Frankfurter** (`api.frankfurter.app`) 免费无需 Token；备用 `exchangerate-api.com` |
| 1.2 | `RateFetcher` 实现 | `async def fetch(base, target) -> dict{rate, prev_rate, change_pct, timestamp}` |
| 1.3 | 变动计算 | 当日最新汇率 vs 前一交易日汇率，计算绝对变动和百分比 |
| 1.4 | 缓存机制 | 按刷新间隔缓存汇率，减少 API 调用；失败时返回缓存旧数据 |
| 1.5 | 定时器 | `QTimer` 按用户设定间隔刷新；异常自动指数退避重试 |

### Phase 2 — 汇率显示 Widget 🖥️（核心 UI）

| 步骤 | 任务 | 说明 |
|---|---|---|
| 2.1 | `WidgetWindow` | 无边框窗口 (`Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint`)，拖动移动，右下角拖拽调整大小 |
| 2.2 | 布局设计 | - 顶部标题栏：`USD/CNY` 货币对名称 + 关闭按钮<br>- 中央：大字体汇率值 ¥7.2531<br>- 下方：今日变动 `+0.0123 (+0.17%)` (涨红跌绿)<br>- 底部：可输入金额，实时换算结果 |
| 2.3 | 右键菜单 | 置顶 / 设置 / 新增窗口 / 关于 / 退出 |
| 2.4 | 置顶功能 | 右键切换 `Qt.WindowStaysOnTopHint` |
| 2.5 | 背景透明度 | 支持 30%-100% 可调 + 自定义颜色选择 |

### Phase 3 — 系统托盘 💱

| 步骤 | 任务 | 说明 |
|---|---|---|
| 3.1 | `QSystemTrayIcon` | 使用 💱 图标，双击隐藏/显示主窗口 |
| 3.2 | 托盘右键菜单 | **与 Widget 右键菜单保持一致**：<br>- 新增窗口<br>- 置顶切换<br>- 设置<br>- 关于<br>- 退出 |
| 3.3 | 通知推送 | 汇率波动超过 1% 时托盘推送通知 |

### Phase 4 — 配置与持久化 💾（核心）

| 步骤 | 任务 | 说明 |
|---|---|---|
| 4.1 | `config.json` 结构 | ```json
{
  "widgets": [
    {
      "id": 1,
      "base": "USD",
      "target": "CNY",
      "geometry": {"x": 100, "y": 100, "w": 280, "h": 180},
      "on_top": true
    }
  ],
  "global": {
    "refresh_interval_sec": 60,
    "font_size": 14,
    "bg_opacity": 90,
    "bg_color": "#1E1E1E",
    "theme": "dark"
  }
}``` |
| 4.2 | 窗口状态持久化 | 每次移动/缩放后保存 `geometry`；下次启动恢复 |
| 4.3 | 多窗口管理 | 可动态增删 widget，每个独立保存 |

### Phase 5 — 设置面板 ⚙️

| 步骤 | 任务 | 说明 |
|---|---|---|
| 5.1 | `SettingsDialog` | 选项卡设计 |
| 5.2 | Tab 1: 货币对 | 下拉选择基准/目标货币；"增删改"货币对列表 |
| 5.3 | Tab 2: 显示 | 刷新间隔（15s / 30s / 60s / 5min / 自定义）、字体大小滑块 |
| 5.4 | Tab 3: 外观 | 背景透明度滑块（30-100%）、背景颜色拾取器 |
| 5.5 | Tab 4: 货币管理 | 启用/禁用货币；东南亚货币分区域展示 |
| 5.6 | 实时生效 | 设置项修改后即时应用到各窗口 |

### Phase 6 — 多窗口支持 🪟

| 步骤 | 任务 | 说明 |
|---|---|---|
| 6.1 | 动态创建窗口 | 托盘/右键"新增窗口" → 弹出币种选择 → 创建 `WidgetWindow` |
| 6.2 | 窗口间独立 | 每个窗口管理自己的定时器 + 汇率数据 |
| 6.3 | 统一管理 | 配置中心统一管理所有实例 |

### Phase 7 — 美化与打磨 ✨

| 步骤 | 任务 | 说明 |
|---|---|---|
| 7.1 | 全局 QSS 样式 | 深色默认主题；涨跌颜色：涨 `#FF4444` 红 / 跌 `#00CC00` 绿 |
| 7.2 | 动画过渡 | 汇率更新时数字淡入 / color flash 效果 |
| 7.3 | 关于对话框 | 显示软件版本、开发者、网址 |
| 7.4 | DPI 适配 | Windows 高 DPI 适配 (`Qt.AA_EnableHighDpiScaling`) |

### Phase 8 — 打包与发布 📦

| 步骤 | 任务 | 说明 |
|---|---|---|
| 8.1 | PyInstaller 打包 | 单文件 exe：`pyinstaller --onefile --windowed --icon=resources/icon.ico main.py` |
| 8.2 | 体积优化 | `--exclude-module` 排除不需要的 Qt 模块（QtWebEngine 等） |
| 8.3 | 版本号嵌入 | Windows 文件属性显示 `1.0.0.0` 和开发者信息 |
| 8.4 | 安装包（可选） | Inno Setup 制作安装程序 |

---

## 五、汇率 API 方案对比

| 方案 | 费用 | Token | 频率限制 | 覆盖货币 | 历史数据 | 推荐 |
|---|---|---|---|---|---|---|
| **Frankfurter** | 免费 | ❌ | 无严格限制 | 32 种 | ✅ 前一交易日 | ⭐ 首选 |
| exchangerate-api | 免费层 | ✅ | 1500次/月 | 161 种 | ❌ | 备用 |
| exchange-rates-api (exchangerate.host) | 免费 | ❌ | 有限 | 全量 | ✅ | 备选 |

> **建议**：默认使用 Frankfurter（覆盖所有需求货币，无需 Token，有历史数据对比变动）。若后续需要更多货币或实时秒级数据，切换至付费 API。

---

## 六、技术细节

### 6.1 汇率变动计算

```python
# 伪代码
today_rate = fetch_latest_rate("USD", "CNY")
yesterday_rate = fetch_historical_rate("USD", "CNY", date="last_trading_day")
absolute_change = today_rate - yesterday_rate
change_pct = (absolute_change / yesterday_rate) * 100
```

### 6.2 金额换算

```python
# widget 底部输入框
amount = user_input  # 例如 100
result = amount * rate
# 显示: 100 USD = 725.31 CNY
```

### 6.3 窗口拖动

```python
# PySide6 无边框窗口拖动
def mousePressEvent(self, event):
    if event.button() == Qt.LeftButton:
        self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
        event.accept()

def mouseMoveEvent(self, event):
    if event.buttons() == Qt.LeftButton:
        self.move(event.globalPosition().toPoint() - self._drag_pos)
```

### 6.4 右键菜单结构

| 菜单项 | 说明 |
|---|---|
| ➕ 新增窗口 | 弹出币种选择，创建新 widget |
| 📌 窗口置顶 | 切换置顶状态 |
| ⚙️ 设置 | 打开设置面板 |
| 📋 关于 Geeker Exchange Widget | 版本、开发者信息 |
| ❌ 退出 | 完全退出程序 |

---

## 七、依赖

```
# requirements.txt
PySide6 >= 6.6.0
requests >= 2.31.0
aiohttp >= 3.9.0
Pillow >= 10.0.0      # ICON 生成
# 打包
pyinstaller >= 6.0.0
```

---

## 八、风险与应对

| 风险 | 影响 | 应对 |
|---|---|---|
| 免费 API 限流 | 汇率刷新失败 | 本地缓存 + 指数退避 + 备用 API 切换 |
| Frankfurter 无东南亚货币 | 部分货币无法获取 | 备用 API（exchangerate-api）覆盖更全 |
| PySide6 无边框拖拽 BUG | 窗口无法拖动 | 使用 `QMouseEvent` fallback + 测试 |
| 多实例内存占用 | 内存过高 | 限制 widget 数量（建议 <= 8） |

---

## 九、预估工期

| Phase | 预估 | 状态 |
|---|---|---|
| P0 项目初始化 | 0.5 h | ⬜ |
| P1 核心汇率引擎 | 1.5 h | ⬜ |
| P2 汇率显示 Widget | 2 h | ⬜ |
| P3 系统托盘 | 1 h | ⬜ |
| P4 配置与持久化 | 1.5 h | ⬜ |
| P5 设置面板 | 2.5 h | ⬜ |
| P6 多窗口支持 | 1.5 h | ⬜ |
| P7 美化与打磨 | 1.5 h | ⬜ |
| P8 打包与发布 | 1 h | ⬜ |
| **合计** | **~13 h** | |

---

## 十、快速开始

```bash
# 1. 创建虚拟环境
python -m venv venv
venv\Scripts\activate

# 2. 安装依赖
pip install -r requirements.txt

# 3. 运行
python main.py

# 4. 打包
pyinstaller --onefile --windowed --icon=resources/icon.ico --version-file=version.txt main.py
```

---

> 📝 **备注**: 本文档为实施方案，实际开发中可根据需要微调。  
> Created: 2026-04-02 ｜ Geeker Exchange Widget v1.0.0.0
