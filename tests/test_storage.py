import csv
import json

from leadgen.models import Lead
from leadgen import storage


def test_dedupe_removes_duplicates_by_website():
    leads = [
        Lead(name="A", website="https://a.com"),
        Lead(name="A duplicate", website="https://a.com/"),
        Lead(name="B", website="https://b.com"),
    ]
    result = storage.dedupe(leads)
    assert len(result) == 2


def test_write_csv(tmp_path):
    leads = [Lead(name="Joe's Bakery", email="joe@example.com")]
    path = tmp_path / "leads.csv"
    storage.write_csv(leads, path)

    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert rows[0]["name"] == "Joe's Bakery"
    assert rows[0]["email"] == "joe@example.com"


def test_write_json(tmp_path):
    leads = [Lead(name="Joe's Bakery", email="joe@example.com")]
    path = tmp_path / "leads.json"
    storage.write_json(leads, path)

    data = json.loads(path.read_text())
    assert data[0]["name"] == "Joe's Bakery"
