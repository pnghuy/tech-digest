"""Tên hãng/sản phẩm viết đúng theo cách chính hãng tự viết (NVIDIA chứ không phải Nvidia).

Dùng ở 2 chỗ trong digest.py:
  1. brand_rule_text() – chèn vào prompt để Gemini viết đúng ngay từ đầu.
  2. fix_brands(text)  – hậu xử lý: sửa các cách viết sai còn sót, không đụng tới URL/tên miền.

Muốn thêm tên: thêm vào BRANDS (cách viết đúng). Nếu có cách viết sai không chỉ khác hoa/thường
(ví dụ có dấu cách thừa "Open AI"), thêm vào EXTRA_VARIANTS.
"""
import re

# Cách viết đúng. So khớp không phân biệt hoa/thường, nguyên từ.
BRANDS = [
    # Linh kiện PC, chip
    "NVIDIA", "GeForce", "RTX", "GTX", "DLSS", "CUDA", "AMD", "Radeon", "Ryzen", "Threadripper", "EPYC",
    "Intel", "Core Ultra", "Xeon", "Qualcomm", "Snapdragon", "MediaTek", "Dimensity", "Exynos", "Arm",
    "TSMC", "SK hynix", "Micron", "ASUS", "ROG", "TUF Gaming", "ProArt", "Zenbook", "Vivobook",
    "MSI", "GIGABYTE", "AORUS", "ASRock", "Acer", "Lenovo", "ThinkPad", "Dell", "Alienware", "HP",
    # Điện thoại, Android
    "Samsung", "Galaxy", "One UI", "Xiaomi", "HyperOS", "Redmi", "POCO", "OPPO", "ColorOS", "vivo",
    "OriginOS", "OnePlus", "OxygenOS", "realme", "HONOR", "MagicOS", "HarmonyOS", "Google Pixel",
    # Apple
    "iPhone", "iPad", "iPadOS", "iOS", "macOS", "watchOS", "visionOS", "MacBook", "AirPods",
    # AI
    "OpenAI", "ChatGPT", "xAI", "DeepSeek", "Anthropic", "Hugging Face", "Copilot",
    # Dịch vụ
    "YouTube", "GitHub", "TikTok", "WhatsApp", "LinkedIn", "PlayStation",
]

# Cách viết sai không chỉ khác hoa/thường -> cách viết đúng
EXTRA_VARIANTS = {
    r"open\s+ai": "OpenAI",
    r"chat\s+gpt": "ChatGPT",
    r"deep\s+seek": "DeepSeek",
    r"media\s+tek": "MediaTek",
    r"one\s+plus": "OnePlus",
    r"you\s+tube": "YouTube",
    r"git\s+hub": "GitHub",
    r"hyper\s+os": "HyperOS",
    r"oneui": "One UI",
}

# Chữ thường của các tên này là từ thông dụng (gigabyte = đơn vị, arm = cánh tay...), không sửa khi viết toàn chữ thường
KEEP_IF_LOWERCASE = {"GIGABYTE", "Arm", "HP", "POCO", "Galaxy", "Copilot"}

# Không sửa nếu dính liền ký tự chữ/số, nằm sau / @ . (đường dẫn, email, tên miền) hoặc ngay trước ".abc" (tên miền)
_B = r"(?<![\w/@.])"
_E = r"(?![\w@])(?!\.\w)"
_URL = re.compile(r"(?:https?://|www\.)\S+")

_RULES = [(re.compile(_B + r"\s+".join(map(re.escape, b.split())) + _E, re.I), b) for b in BRANDS]
_RULES += [(re.compile(_B + p + _E, re.I), b) for p, b in EXTRA_VARIANTS.items()]


def _fix_plain(s: str) -> str:
    for rx, good in _RULES:
        def sub(m, good=good):
            got = m.group(0)
            if got == good or (good in KEEP_IF_LOWERCASE and got.islower()):
                return got
            return good
        s = rx.sub(sub, s)
    return s


def fix_brands(text: str) -> str:
    """Sửa tên hãng trong đoạn chữ, giữ nguyên mọi URL."""
    if not text:
        return text
    out, pos = [], 0
    for m in _URL.finditer(text):
        out.append(_fix_plain(text[pos:m.start()]))
        out.append(m.group(0))
        pos = m.end()
    out.append(_fix_plain(text[pos:]))
    return "".join(out)


def brand_rule_text() -> str:
    return ("Tên hãng và sản phẩm phải viết đúng như chính hãng tự viết, kể cả ở đầu câu và trong tiêu đề: "
            + ", ".join(BRANDS)
            + ". Không viết Nvidia, Asus, Gigabyte, Mediatek, Oppo, Vivo, Realme, Honor, Open AI, Chat GPT, Xai, IOS, MacOS.")
