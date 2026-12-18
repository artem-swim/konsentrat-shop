import re

_MAP = dict(zip("абвгдезийклмнопрстуфыэ", "abvgdezijklmnoprstufye"))
_MAP.update({"ё": "e", "ж": "zh", "х": "kh", "ц": "ts", "ч": "ch", "ш": "sh", "щ": "shch",
             "ъ": "", "ь": "", "ю": "yu", "я": "ya"})


def slugify_ru(text):
    out = "".join(_MAP.get(ch, ch) for ch in text.lower())
    return re.sub(r"[^a-z0-9]+", "-", out).strip("-")
