import json
import locale
from pathlib import Path


_locale = locale.getlocale()[0] or ''
_language = 'pt_BR' if _locale.lower().startswith(('pt', 'portuguese')) else 'en_US'
_locale_dir = Path(__file__).resolve().parents[1] / 'locales'

with (_locale_dir / f'{_language}.json').open(encoding='utf-8') as file:
    _strings = json.load(file)


def t(code, **values):
    return _strings.get(code, code).format(**values)
