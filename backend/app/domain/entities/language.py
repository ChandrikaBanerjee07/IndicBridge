"""Domain entity for languages supported by IndicBridge.

Pure domain layer: no framework, database, or ML library imports here.
The flores_code follows the FLORES-200 script-tagged convention (e.g. "hin_Deva")
required by IndicTrans2's tokenizer/model in later phases, so the mapping only
has to be defined once, in the domain.
"""

from dataclasses import dataclass
from enum import Enum


class LanguageCode(str, Enum):
    ENGLISH = "en"
    HINDI = "hi"
    TAMIL = "ta"
    TELUGU = "te"
    KANNADA = "kn"
    MALAYALAM = "ml"
    BENGALI = "bn"
    MARATHI = "mr"
    GUJARATI = "gu"
    PUNJABI = "pa"
    ODIA = "or"


@dataclass(frozen=True)
class Language:
    code: LanguageCode
    display_name: str
    native_name: str
    flores_code: str


_LANGUAGE_REGISTRY: dict[LanguageCode, Language] = {
    LanguageCode.ENGLISH: Language(LanguageCode.ENGLISH, "English", "English", "eng_Latn"),
    LanguageCode.HINDI: Language(LanguageCode.HINDI, "Hindi", "हिन्दी", "hin_Deva"),
    LanguageCode.TAMIL: Language(LanguageCode.TAMIL, "Tamil", "தமிழ்", "tam_Taml"),
    LanguageCode.TELUGU: Language(LanguageCode.TELUGU, "Telugu", "తెలుగు", "tel_Telu"),
    LanguageCode.KANNADA: Language(LanguageCode.KANNADA, "Kannada", "ಕನ್ನಡ", "kan_Knda"),
    LanguageCode.MALAYALAM: Language(LanguageCode.MALAYALAM, "Malayalam", "മലയാളം", "mal_Mlym"),
    LanguageCode.BENGALI: Language(LanguageCode.BENGALI, "Bengali", "বাংলা", "ben_Beng"),
    LanguageCode.MARATHI: Language(LanguageCode.MARATHI, "Marathi", "मराठी", "mar_Deva"),
    LanguageCode.GUJARATI: Language(LanguageCode.GUJARATI, "Gujarati", "ગુજરાતી", "guj_Gujr"),
    LanguageCode.PUNJABI: Language(LanguageCode.PUNJABI, "Punjabi", "ਪੰਜਾਬੀ", "pan_Guru"),
    LanguageCode.ODIA: Language(LanguageCode.ODIA, "Odia", "ଓଡ଼ିଆ", "ory_Orya"),
}


def get_language(code: LanguageCode) -> Language:
    return _LANGUAGE_REGISTRY[code]


def list_languages() -> list[Language]:
    return list(_LANGUAGE_REGISTRY.values())
