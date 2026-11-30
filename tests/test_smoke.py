from mlmarket.collector import load_terms


def test_terms_load():
    terms = load_terms()
    assert terms and all("q" in t and "segment" in t for t in terms)
