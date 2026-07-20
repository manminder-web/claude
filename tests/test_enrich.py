from leadgen import enrich


def test_extract_email_finds_address():
    html = "<p>Contact us at hello@example.com for more info.</p>"
    assert enrich._extract_email(html) == "hello@example.com"


def test_extract_email_skips_image_looking_matches():
    html = '<img src="logo@2x.png"> reach sales@example.org anytime'
    assert enrich._extract_email(html) == "sales@example.org"


def test_extract_email_returns_empty_when_none_found():
    html = "<p>No contact info here.</p>"
    assert enrich._extract_email(html) == ""


def test_find_email_returns_empty_for_blank_website():
    assert enrich.find_email("") == ""


def test_find_email_respects_robots_disallow(monkeypatch):
    monkeypatch.setattr(enrich, "_robots_allows", lambda base_url, path: False)

    def fail_get(*args, **kwargs):
        raise AssertionError("should not fetch when robots.txt disallows")

    monkeypatch.setattr(enrich.requests, "get", fail_get)
    assert enrich.find_email("https://example.com") == ""


def test_find_email_fetches_allowed_pages(monkeypatch):
    monkeypatch.setattr(enrich, "_robots_allows", lambda base_url, path: True)
    monkeypatch.setattr(enrich.time, "sleep", lambda *_: None)

    class FakeResponse:
        status_code = 200
        text = "<p>email us: contact@example.com</p>"

    monkeypatch.setattr(enrich.requests, "get", lambda *args, **kwargs: FakeResponse())

    assert enrich.find_email("https://example.com") == "contact@example.com"
