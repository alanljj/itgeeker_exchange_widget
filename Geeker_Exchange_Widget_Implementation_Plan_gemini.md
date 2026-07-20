# Geeker Exchange Widget (v1.0.0.0) 实施计划

本方案旨在开发一个基于 Python 和 PySide6 的桌面汇率监控小工具。该工具具备高自由度的配置化能力，支持多窗口运行，并能实时追踪主流及东南亚货币的汇率动态。

---

## 1. 项目概况
- **软件名称**: Geeker Exchange Widget
- **初始版本**: v1.0.0.0
- **开发者**: 技术奇客ITGeeker.net
- **网址**: [https://www.itgeeker.net](https://www.itgeeker.net)
- **图标方案**: 采用 Emoji 图标 `💱`

---

## 2. 核心功能模块

### 2.1 实时汇率显示
- **主要货币对**: 
  - 主流: 人民币/CNY, 美元/USD, 日元/JPY, 欧元/EUR, 港币/HKD, 韩元/KRW, 澳元/AUD, 卢布/RUB
  - 东南亚: 菲律宾比索/PHP, 新加坡元/SGD, 马来西亚林吉特/MYR, 泰铢/THB, 越南盾/VND, 印尼盾/IDR
- **默认显示**: 美元兑人民币 (USD/CNY)
- **核心数据点**:
  - 当前实时汇率数值
  - 当日价格变动绝对值
  - 变动百分比 (涨跌颜色区分：红/绿)

### 2.2 交互与UI特性
- **置顶显示**: 右键菜单可切换“始终置顶”。
- **外观自定义**: 支持背景颜色设置、背景透明度 (Opacity) 调节、字体大小调整。
- **无边框窗口**: 采用自定义悬浮窗体，支持鼠标拖拽移动。
- **状态栏与托盘**: 
  - 任务栏图标与系统托盘同步使用 `💱` 图标。
  - 托盘右键菜单与窗口内部右键菜单保持一致。

### 2.3 多窗口与持久化
- **多实例支持**: 设置中可“增加多个Widget窗口”，每个窗口可独立监控不同货币对。
- **状态记忆**: 
  - 自动保存并恢复每个窗口的最后位置 (X, Y) 和大小 (Width, Height)。
  - 下次启动时自动恢复所有窗口。
- **配置保存**: 刷新间隔、UI 样式、货币对设置等持久化存储于本地配置文件 (JSON)。

---

## 3. 技术栈
| 维度 | 技术选型 | 说明 |
| :--- | :--- | :--- |
| **语言** | Python 3.9+ | 核心逻辑实现 |
| **GUI 框架** | PySide6 | 官方 Qt for Python，性能优秀 |
| **图标渲染** | QPainter | 将 Emoji 💱 渲染为 QIcon 供托盘和应用使用 |
| **数据请求** | httpx / requests | 调用实时汇率 API |
| **数据格式** | JSON | 配置文件与 API 数据交换 |

---

## 4. 关键实现逻辑

### 4.1 窗口位置与大小记忆
```python
# 示例逻辑
def save_settings(self):
    config = {
        "pos": (self.x(), self.y()),
        "size": (self.width(), self.height()),
        "currency": self.current_pair,
        "opacity": self.bg_opacity
    }
    # 写入 JSON
```

### 4.2 多窗口管理
```python
class WindowManager:
    def __init__(self):
        self.widgets = []
        
    def add_widget(self, config=None):
        new_widget = ExchangeWidget(config)
        new_widget.show()
        self.widgets.append(new_widget)
```

### 4.3 统一右键菜单
```python
def create_context_menu(self):
    menu = QMenu()
    menu.addAction("设置", self.open_settings)
    menu.addAction("置顶", self.toggle_ontop)
    menu.addSeparator()
    menu.addAction("退出", self.quit_app)
    return menu
# 窗口 contextMenuEvent 和 QSystemTrayIcon 分别关联此函数
```

---

## 5. 开发里程碑
1. **Phase 1**: 环境搭建，封装 API 请求模块。
2. **Phase 2**: 实现基础无边框窗口、Emoji 图标渲染及右键菜单逻辑。
3. **Phase 3**: 增加设置面板，支持透明度、字体、货币增删改。
4. **Phase 4**: 实现多窗口管理逻辑与本地 JSON 配置文件读写。
5. **Phase 5**: 打包测试 (PyInstaller/Nuitka)。

---
**开发者**: 技术奇客ITGeeker.net  
**官方网站**: [https://www.itgeeker.net](https://www.itgeeker.net)
