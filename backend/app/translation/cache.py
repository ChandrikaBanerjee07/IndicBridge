"""Thread-safe LRU cache for translation results.

Identical (source_lang, target_lang, text) requests are served from memory
instead of re-running model inference, cutting latency for repeated phrases.
"""

from collections import OrderedDict
from threading import Lock

from app.translation.config import get_translation_settings

_instance_lock = Lock()

_CacheKey = tuple[str, str, str]


class TranslationCache:
    def __init__(self, max_size: int):
        self._max_size = max_size
        self._store: OrderedDict[_CacheKey, str] = OrderedDict()
        self._lock = Lock()

    @staticmethod
    def _make_key(source_lang: str, target_lang: str, text: str) -> _CacheKey:
        return (source_lang, target_lang, text)

    def get(self, source_lang: str, target_lang: str, text: str) -> str | None:
        key = self._make_key(source_lang, target_lang, text)
        with self._lock:
            if key not in self._store:
                return None
            self._store.move_to_end(key)
            return self._store[key]

    def set(self, source_lang: str, target_lang: str, text: str, translation: str) -> None:
        key = self._make_key(source_lang, target_lang, text)
        with self._lock:
            self._store[key] = translation
            self._store.move_to_end(key)
            if len(self._store) > self._max_size:
                self._store.popitem(last=False)

    def clear(self) -> None:
        with self._lock:
            self._store.clear()

    def __len__(self) -> int:
        return len(self._store)


_cache_instance: TranslationCache | None = None


def get_translation_cache() -> TranslationCache:
    global _cache_instance
    if _cache_instance is None:
        with _instance_lock:
            if _cache_instance is None:
                _cache_instance = TranslationCache(max_size=get_translation_settings().cache_size)
    return _cache_instance
