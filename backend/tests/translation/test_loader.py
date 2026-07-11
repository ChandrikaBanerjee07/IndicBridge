from app.translation.loader import ModelLoader, get_model_loader


def test_model_loader_is_a_singleton():
    first = get_model_loader()
    second = get_model_loader()
    assert first is second


def test_model_loader_singleton_survives_direct_construction():
    via_factory = get_model_loader()
    via_constructor = ModelLoader()
    assert via_factory is via_constructor
