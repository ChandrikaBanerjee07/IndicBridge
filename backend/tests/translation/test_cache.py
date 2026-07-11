from app.translation.cache import TranslationCache


def test_cache_miss_returns_none():
    cache = TranslationCache(max_size=2)
    assert cache.get("en", "hi", "hello") is None


def test_cache_hit_returns_stored_value():
    cache = TranslationCache(max_size=2)
    cache.set("en", "hi", "hello", "नमस्ते")
    assert cache.get("en", "hi", "hello") == "नमस्ते"


def test_cache_evicts_least_recently_used_entry():
    cache = TranslationCache(max_size=2)
    cache.set("en", "hi", "one", "1")
    cache.set("en", "hi", "two", "2")
    cache.set("en", "hi", "three", "3")  # should evict "one"

    assert cache.get("en", "hi", "one") is None
    assert cache.get("en", "hi", "two") == "2"
    assert cache.get("en", "hi", "three") == "3"
    assert len(cache) == 2


def test_cache_get_marks_entry_as_recently_used():
    cache = TranslationCache(max_size=2)
    cache.set("en", "hi", "one", "1")
    cache.set("en", "hi", "two", "2")

    cache.get("en", "hi", "one")  # touch "one" so "two" becomes least-recently-used
    cache.set("en", "hi", "three", "3")

    assert cache.get("en", "hi", "one") == "1"
    assert cache.get("en", "hi", "two") is None
