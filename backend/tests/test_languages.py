EXPECTED_LANGUAGE_CODES = {"en", "hi", "ta", "te", "kn", "ml", "bn", "mr", "gu", "pa", "or"}


def test_list_languages_returns_all_supported_languages(client):
    response = client.get("/api/v1/languages")
    assert response.status_code == 200

    codes = {language["code"] for language in response.json()}
    assert codes == EXPECTED_LANGUAGE_CODES


def test_language_payload_shape(client):
    response = client.get("/api/v1/languages")
    body = response.json()

    hindi = next(language for language in body if language["code"] == "hi")
    assert hindi["display_name"] == "Hindi"
    assert hindi["native_name"] == "हिन्दी"
