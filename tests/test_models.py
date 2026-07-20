from leadgen.models import Lead


def test_dedupe_key_prefers_website():
    lead = Lead(name="Joe's Bakery", address="1 Main St", website="https://joesbakery.com/")
    assert lead.dedupe_key() == "https://joesbakery.com"


def test_dedupe_key_falls_back_to_name_and_address():
    lead = Lead(name="Joe's Bakery", address="1 Main St")
    assert lead.dedupe_key() == "joe's bakery|1 main st"


def test_as_row_contains_all_fields():
    lead = Lead(name="Joe's Bakery")
    row = lead.as_row()
    assert set(row.keys()) == set(Lead.fieldnames())
    assert row["name"] == "Joe's Bakery"
