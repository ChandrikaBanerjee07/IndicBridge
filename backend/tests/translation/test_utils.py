from app.translation.utils import chunk_text, clean_sentence


def test_chunk_text_returns_single_chunk_when_under_limit():
    text = "This is a short sentence."
    assert chunk_text(text, max_chars=100) == [text]


def test_chunk_text_splits_on_sentence_boundaries():
    text = "This is one. This is two. This is three."
    chunks = chunk_text(text, max_chars=20)
    assert len(chunks) > 1
    assert all(len(chunk) <= 20 for chunk in chunks)
    assert "".join(chunks).replace(" ", "") == text.replace(" ", "")


def test_chunk_text_hard_splits_a_single_long_sentence_with_no_punctuation():
    text = "a" * 50
    chunks = chunk_text(text, max_chars=20)
    assert len(chunks) == 3
    assert all(len(chunk) <= 20 for chunk in chunks)
    assert "".join(chunks) == text


def test_clean_sentence_collapses_whitespace():
    assert clean_sentence("  hello   world  \n") == "hello world"
