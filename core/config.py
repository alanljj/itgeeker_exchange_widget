import json
import os
import sys
from pathlib import Path

APP_NAME = "ITGeekerExchangeWidget"
VERSION = "1.3.6.0"
AUTHOR = "ITGeeker.net"
AUTHOR_URL = "https://www.itgeeker.net"

BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
CACHE_DIR = DATA_DIR / "cache"


def get_resource_path(relative_path: str) -> str:
    """获取资源文件路径（支持打包后的 exe 内部路径）"""
    if getattr(sys, "frozen", False):
        # 打包后的 exe 环境，使用 _MEIPASS 临时目录
        base_path = Path(sys._MEIPASS)
    else:
        # 开发环境，使用项目根目录
        base_path = BASE_DIR
    return str(base_path / relative_path)

# 用户配置目录（保存窗口位置、设置等）
USER_CONFIG_DIR = Path(os.environ.get("USERPROFILE") or Path.home()) / "itgeeker_widget_config"
USER_CONFIG_FILE = USER_CONFIG_DIR / "config_exchange.json"

# 货币数据文件（随应用分发，只读）
CURRENCIES_FILE = DATA_DIR / "currencies.json"
LOG_FILE = DATA_DIR / "app.log"

DEFAULT_CURRENCIES = {
    "USD": {
        "name": "美元",
        "name_en": "US Dollar",
        "symbol": "$",
        "flag": "usd",
        "enabled": True,
    },
    "CNY": {
        "name": "人民币",
        "name_en": "Chinese Yuan",
        "symbol": "¥",
        "flag": "cny",
        "enabled": True,
    },
    "JPY": {
        "name": "日元",
        "name_en": "Japanese Yen",
        "symbol": "¥",
        "flag": "jpy",
        "enabled": True,
    },
    "EUR": {
        "name": "欧元",
        "name_en": "Euro",
        "symbol": "€",
        "flag": "eur",
        "enabled": True,
    },
    "HKD": {
        "name": "港币",
        "name_en": "Hong Kong Dollar",
        "symbol": "HK$",
        "flag": "hkd",
        "enabled": True,
    },
    "KRW": {
        "name": "韩元",
        "name_en": "South Korean Won",
        "symbol": "₩",
        "flag": "krw",
        "enabled": True,
    },
    "AUD": {
        "name": "澳元",
        "name_en": "Australian Dollar",
        "symbol": "A$",
        "flag": "aud",
        "enabled": True,
    },
    "RUB": {
        "name": "卢布",
        "name_en": "Russian Ruble",
        "symbol": "₽",
        "flag": "rub",
        "enabled": True,
    },
    "GBP": {
        "name": "英镑",
        "name_en": "British Pound",
        "symbol": "£",
        "flag": "gbp",
        "enabled": True,
    },
    "CHF": {
        "name": "瑞士法郎",
        "name_en": "Swiss Franc",
        "symbol": "Fr",
        "flag": "chf",
        "enabled": True,
    },
    "CAD": {
        "name": "加元",
        "name_en": "Canadian Dollar",
        "symbol": "C$",
        "flag": "cad",
        "enabled": True,
    },
    "SGD": {
        "name": "新加坡元",
        "name_en": "Singapore Dollar",
        "symbol": "S$",
        "flag": "sgd",
        "enabled": True,
    },
    "MYR": {
        "name": "马来西亚林吉特",
        "name_en": "Malaysian Ringgit",
        "symbol": "RM",
        "flag": "myr",
        "enabled": True,
    },
    "THB": {
        "name": "泰铢",
        "name_en": "Thai Baht",
        "symbol": "฿",
        "flag": "thb",
        "enabled": True,
    },
    "VND": {
        "name": "越南盾",
        "name_en": "Vietnamese Dong",
        "symbol": "₫",
        "flag": "vnd",
        "enabled": True,
    },
    "IDR": {
        "name": "印尼盾",
        "name_en": "Indonesian Rupiah",
        "symbol": "Rp",
        "flag": "idr",
        "enabled": True,
    },
    "PHP": {
        "name": "菲律宾比索",
        "name_en": "Philippine Peso",
        "symbol": "₱",
        "flag": "php",
        "enabled": True,
    },
    "INR": {
        "name": "印度卢比",
        "name_en": "Indian Rupee",
        "symbol": "₹",
        "flag": "inr",
        "enabled": True,
    },
    "TWD": {
        "name": "新台币",
        "name_en": "Taiwan Dollar",
        "symbol": "NT$",
        "flag": "twd",
        "enabled": True,
    },
}

# 全球常用货币完整数据库（用于货币管理自动填充）
WORLD_CURRENCIES = {
    "USD": {"name": "美元",        "name_en": "US Dollar",            "symbol": "$",    "flag": "usd"},
    "CNY": {"name": "人民币",      "name_en": "Chinese Yuan",          "symbol": "¥",    "flag": "cny"},
    "JPY": {"name": "日元",        "name_en": "Japanese Yen",          "symbol": "¥",    "flag": "jpy"},
    "EUR": {"name": "欧元",        "name_en": "Euro",                  "symbol": "€",    "flag": "eur"},
    "HKD": {"name": "港币",        "name_en": "Hong Kong Dollar",      "symbol": "HK$",  "flag": "hkd"},
    "KRW": {"name": "韩元",        "name_en": "South Korean Won",      "symbol": "₩",    "flag": "krw"},
    "AUD": {"name": "澳元",        "name_en": "Australian Dollar",     "symbol": "A$",   "flag": "aud"},
    "RUB": {"name": "卢布",        "name_en": "Russian Ruble",         "symbol": "₽",    "flag": "rub"},
    "GBP": {"name": "英镑",        "name_en": "British Pound",         "symbol": "£",    "flag": "gbp"},
    "CHF": {"name": "瑞士法郎",    "name_en": "Swiss Franc",           "symbol": "Fr",   "flag": "chf"},
    "CAD": {"name": "加元",        "name_en": "Canadian Dollar",       "symbol": "C$",   "flag": "cad"},
    "SGD": {"name": "新加坡元",    "name_en": "Singapore Dollar",      "symbol": "S$",   "flag": "sgd"},
    "MYR": {"name": "马来西亚林吉特","name_en": "Malaysian Ringgit",    "symbol": "RM",   "flag": "myr"},
    "THB": {"name": "泰铢",        "name_en": "Thai Baht",             "symbol": "฿",    "flag": "thb"},
    "VND": {"name": "越南盾",      "name_en": "Vietnamese Dong",       "symbol": "₫",    "flag": "vnd"},
    "IDR": {"name": "印尼盾",      "name_en": "Indonesian Rupiah",     "symbol": "Rp",   "flag": "idr"},
    "PHP": {"name": "菲律宾比索",  "name_en": "Philippine Peso",       "symbol": "₱",    "flag": "php"},
    "INR": {"name": "印度卢比",    "name_en": "Indian Rupee",          "symbol": "₹",    "flag": "inr"},
    "TWD": {"name": "新台币",      "name_en": "Taiwan Dollar",         "symbol": "NT$",  "flag": "twd"},
    "NZD": {"name": "新西兰元",    "name_en": "New Zealand Dollar",    "symbol": "NZ$",  "flag": "nzd"},
    "SEK": {"name": "瑞典克朗",    "name_en": "Swedish Krona",         "symbol": "kr",   "flag": "sek"},
    "NOK": {"name": "挪威克朗",    "name_en": "Norwegian Krone",       "symbol": "kr",   "flag": "nok"},
    "DKK": {"name": "丹麦克朗",    "name_en": "Danish Krone",          "symbol": "kr",   "flag": "dkk"},
    "MXN": {"name": "墨西哥比索",  "name_en": "Mexican Peso",          "symbol": "$",    "flag": "mxn"},
    "BRL": {"name": "巴西雷亚尔",  "name_en": "Brazilian Real",        "symbol": "R$",   "flag": "brl"},
    "ZAR": {"name": "南非兰特",    "name_en": "South African Rand",    "symbol": "R",    "flag": "zar"},
    "TRY": {"name": "土耳其里拉",  "name_en": "Turkish Lira",          "symbol": "₺",    "flag": "try"},
    "SAR": {"name": "沙特里亚尔",  "name_en": "Saudi Riyal",           "symbol": "﷼",    "flag": "sar"},
    "AED": {"name": "阿联酋迪拉姆","name_en": "UAE Dirham",            "symbol": "د.إ",  "flag": "aed"},
    "PLN": {"name": "波兰兹罗提",  "name_en": "Polish Zloty",          "symbol": "zł",   "flag": "pln"},
    "CZK": {"name": "捷克克朗",    "name_en": "Czech Koruna",          "symbol": "Kč",   "flag": "czk"},
    "HUF": {"name": "匈牙利福林",  "name_en": "Hungarian Forint",      "symbol": "Ft",   "flag": "huf"},
    "ILS": {"name": "以色列新谢克尔","name_en": "Israeli New Shekel",  "symbol": "₪",    "flag": "ils"},
    "CLP": {"name": "智利比索",    "name_en": "Chilean Peso",          "symbol": "$",    "flag": "clp"},
    "COP": {"name": "哥伦比亚比索","name_en": "Colombian Peso",        "symbol": "$",    "flag": "cop"},
    "ARS": {"name": "阿根廷比索",  "name_en": "Argentine Peso",        "symbol": "$",    "flag": "ars"},
    "PKR": {"name": "巴基斯坦卢比","name_en": "Pakistani Rupee",       "symbol": "₨",    "flag": "pkr"},
    "BDT": {"name": "孟加拉塔卡",  "name_en": "Bangladeshi Taka",      "symbol": "৳",    "flag": "bdt"},
    "EGP": {"name": "埃及镑",      "name_en": "Egyptian Pound",        "symbol": "£",    "flag": "egp"},
    "NGN": {"name": "尼日利亚奈拉","name_en": "Nigerian Naira",        "symbol": "₦",    "flag": "ngn"},
    "UAH": {"name": "乌克兰格里夫纳","name_en": "Ukrainian Hryvnia",   "symbol": "₴",    "flag": "uah"},
    "QAR": {"name": "卡塔尔里亚尔","name_en": "Qatari Riyal",          "symbol": "﷼",    "flag": "qar"},
    "KWD": {"name": "科威特第纳尔","name_en": "Kuwaiti Dinar",         "symbol": "د.ك",  "flag": "kwd"},
    "OMR": {"name": "阿曼里亚尔",  "name_en": "Omani Rial",            "symbol": "﷼",    "flag": "omr"},
    "BHD": {"name": "巴林第纳尔",  "name_en": "Bahraini Dinar",        "symbol": ".د.ب", "flag": "bhd"},
    "JOD": {"name": "约旦第纳尔",  "name_en": "Jordanian Dinar",       "symbol": "JD",   "flag": "jod"},
    "RON": {"name": "罗马尼亚列伊","name_en": "Romanian Leu",          "symbol": "lei",  "flag": "ron"},
    "HRK": {"name": "克罗地亚库纳","name_en": "Croatian Kuna",         "symbol": "kn",   "flag": "hrk"},
    "BGN": {"name": "保加利亚列弗","name_en": "Bulgarian Lev",         "symbol": "лв",   "flag": "bgn"},
    "ISK": {"name": "冰岛克朗",    "name_en": "Icelandic Króna",       "symbol": "kr",   "flag": "isk"},
    "MAD": {"name": "摩洛哥迪拉姆","name_en": "Moroccan Dirham",       "symbol": "MAD",  "flag": "mad"},
    "KZT": {"name": "哈萨克斯坦坚戈","name_en": "Kazakhstani Tenge",  "symbol": "₸",    "flag": "kzt"},
    "MNT": {"name": "蒙古图格里克","name_en": "Mongolian Tögrög",      "symbol": "₮",    "flag": "mnt"},
    "LKR": {"name": "斯里兰卡卢比","name_en": "Sri Lankan Rupee",      "symbol": "₨",    "flag": "lkr"},
    "NPR": {"name": "尼泊尔卢比",  "name_en": "Nepalese Rupee",        "symbol": "₨",    "flag": "npr"},
    "MMK": {"name": "缅甸元",      "name_en": "Myanmar Kyat",          "symbol": "K",    "flag": "mmk"},
    "KHR": {"name": "柬埔寨瑞尔",  "name_en": "Cambodian Riel",        "symbol": "៛",    "flag": "khr"},
    "LAK": {"name": "老挝基普",    "name_en": "Lao Kip",               "symbol": "₭",    "flag": "lak"},
}

FONT_SIZE_MIN = 8
FONT_SIZE_MAX = 32
DEFAULT_FONT_SIZE = 14
DEFAULT_FONT_WEIGHT = "normal"

# 字体粗细选项: (配置值, 显示名称, CSS/Qt 权重值)
FONT_WEIGHT_OPTIONS = [
    ("light", "细体 (Light)", 300),
    ("normal", "常规 (Normal)", 400),
    ("medium", "中等 (Medium)", 500),
    ("semibold", "半粗 (SemiBold)", 600),
    ("bold", "粗体 (Bold)", 700),
]
_FONT_WEIGHT_MAP = {key: value for key, _, value in FONT_WEIGHT_OPTIONS}


def resolve_font_size(global_cfg: dict, default: int = DEFAULT_FONT_SIZE) -> int:
    """从配置中读取并约束字体大小（8~32 px）。"""
    try:
        size = int((global_cfg or {}).get("font_size", default))
    except (TypeError, ValueError):
        size = default
    return max(FONT_SIZE_MIN, min(FONT_SIZE_MAX, size))


def resolve_font_weight(weight_key: object) -> int:
    """将配置中的字体粗细标识解析为数值权重（100~900）。"""
    if isinstance(weight_key, int):
        return max(100, min(900, weight_key))
    if isinstance(weight_key, str):
        key = weight_key.strip().lower()
        if key in _FONT_WEIGHT_MAP:
            return _FONT_WEIGHT_MAP[key]
        if key.isdigit():
            return max(100, min(900, int(key)))
    return 400


def resolve_font_weight_key(weight_key: object) -> str:
    """将配置中的字体粗细标准化为配置键名。"""
    target = resolve_font_weight(weight_key)
    for key, _, value in FONT_WEIGHT_OPTIONS:
        if value == target:
            return key
    return DEFAULT_FONT_WEIGHT


def resolve_emphasized_font_weight(weight_key: object) -> int:
    """基于基础字体粗细计算强调文本（标题/主汇率等）的权重。"""
    base = resolve_font_weight(weight_key)
    if base <= 300:
        return 400
    if base <= 600:
        return 700
    return min(900, base + 100)


def resolve_bg_opacity(global_cfg: dict, default: int = 90) -> int:
    """从配置中读取并约束背景透明度百分比（30~100）。"""
    try:
        val = int((global_cfg or {}).get("bg_opacity", default))
    except (TypeError, ValueError):
        val = default
    return max(30, min(100, val))


DEFAULT_CONFIG = {
    "widgets": [
        {
            "id": 1,
            "base": "USD",
            "target": "CNY",
            "geometry": {"x": 100, "y": 100, "w": 280, "h": 180},
            "on_top": True,
        }
    ],
    "global": {
        "refresh_interval_sec": 60,
        "font_size": DEFAULT_FONT_SIZE,
        "font_weight": DEFAULT_FONT_WEIGHT,
        "bg_opacity": 90,
        "bg_color": "#1E1E1E",
        "theme": "dark",
        "auto_start": False,
        "window_resizable": True,
        "window_content_autofit": True,
    },
}


def ensure_data_dir():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    CACHE_DIR.mkdir(parents=True, exist_ok=True)


def ensure_user_config_dir():
    """确保用户配置目录存在"""
    USER_CONFIG_DIR.mkdir(parents=True, exist_ok=True)


def load_config() -> dict:
    """从用户目录加载配置"""
    ensure_user_config_dir()
    if not USER_CONFIG_FILE.exists():
        cfg = json.loads(json.dumps(DEFAULT_CONFIG))
        save_config(cfg)
        return cfg
    try:
        with open(USER_CONFIG_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict):
            return json.loads(json.dumps(DEFAULT_CONFIG))
        merged_global = dict(DEFAULT_CONFIG["global"])
        if isinstance(data.get("global"), dict):
            merged_global.update(data["global"])
        data["global"] = merged_global
        if "widgets" not in data or not isinstance(data["widgets"], list):
            data["widgets"] = json.loads(json.dumps(DEFAULT_CONFIG["widgets"]))
        return data
    except Exception:
        return json.loads(json.dumps(DEFAULT_CONFIG))


def save_config(config: dict):
    """保存配置到用户目录"""
    ensure_user_config_dir()
    with open(USER_CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)


def load_currencies() -> dict:
    """加载货币数据（从打包资源或本地文件）"""
    # 首先尝试从打包资源读取
    resource_path = get_resource_path("data/currencies.json")
    try:
        with open(resource_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        pass
    
    # 回退到本地文件（开发环境）
    if CURRENCIES_FILE.exists():
        try:
            with open(CURRENCIES_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    
    # 使用默认货币数据
    return DEFAULT_CURRENCIES


def save_currencies(currencies: dict):
    """保存货币数据到本地（仅开发环境使用）"""
    ensure_data_dir()
    with open(CURRENCIES_FILE, "w", encoding="utf-8") as f:
        json.dump(currencies, f, indent=2, ensure_ascii=False)


# ── Windows 开机启动 ───────────────────────────────────────────


def _get_exe_path() -> str:
    """获取 exe 路径：打包后是 exe 自身，开发时是 pythonw.exe"""
    if getattr(sys, "frozen", False):
        return sys.executable
    # 开发环境返回主脚本路径（launcher 路径）
    return sys.executable


def _get_startup_reg_key():
    import winreg
    return winreg.OpenKey(
        winreg.HKEY_CURRENT_USER,
        r"Software\Microsoft\Windows\CurrentVersion\Run",
        0,
        winreg.KEY_ALL_ACCESS,
    )


def set_auto_start(enabled: bool) -> bool:
    """写入/删除 Windows Run 注册表项，返回是否成功"""
    try:
        import winreg
        key = _get_startup_reg_key()
        try:
            if enabled:
                exe_path = _get_exe_path()
                winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, exe_path)
            else:
                try:
                    winreg.DeleteValue(key, APP_NAME)
                except FileNotFoundError:
                    pass
        finally:
            winreg.CloseKey(key)
        return True
    except Exception:
        return False


def is_auto_start_enabled() -> bool:
    """检查注册表中是否存在启动项"""
    try:
        import winreg
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Run",
            0,
            winreg.KEY_READ,
        )
        try:
            winreg.QueryValueEx(key, APP_NAME)
            return True
        except FileNotFoundError:
            return False
        finally:
            winreg.CloseKey(key)
    except Exception:
        return False
