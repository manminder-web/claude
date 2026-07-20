from leadgen.sources.overpass import _element_to_lead


def test_element_to_lead_maps_tags():
    el = {
        "lat": 30.27,
        "lon": -97.74,
        "tags": {
            "name": "Joe's Bakery",
            "addr:housenumber": "100",
            "addr:street": "Main St",
            "addr:city": "Austin",
            "phone": "555-1234",
            "website": "https://joesbakery.com",
        },
    }
    lead = _element_to_lead(el, category="bakery", city="Austin, TX")
    assert lead.name == "Joe's Bakery"
    assert lead.address == "100 Main St, Austin"
    assert lead.phone == "555-1234"
    assert lead.website == "https://joesbakery.com"
    assert lead.lat == 30.27 and lead.lon == -97.74


def test_element_to_lead_skips_unnamed():
    el = {"lat": 0, "lon": 0, "tags": {}}
    assert _element_to_lead(el, category="bakery", city="Austin") is None


def test_element_to_lead_uses_center_for_ways():
    el = {"center": {"lat": 1.5, "lon": 2.5}, "tags": {"name": "Some Shop"}}
    lead = _element_to_lead(el, category="shop", city="Austin")
    assert lead.lat == 1.5 and lead.lon == 2.5
