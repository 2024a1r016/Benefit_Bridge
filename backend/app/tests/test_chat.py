from app.services.chat import build_template_answer


def _hit(name, sim, status="unverified", info_url="https://example.gov.in/info",
         application_url="https://example.gov.in/apply",
         desc="A sample description."):
    # Field names match the real Scheme model columns.
    return {
        "similarity": sim,
        "scheme": {
            "name": name,
            "info_url": info_url,
            "application_url": application_url,
            "verification_status": status,
            "short_description": desc,
        },
    }


def test_no_hits_says_not_found():
    r = build_template_answer("anything", [])
    assert r["found"] is False
    assert r["sources"] == []
    assert "could not find" in r["answer"].lower()


def test_low_similarity_hits_are_dropped():
    r = build_template_answer("x", [_hit("Weak Scheme", 0.05)])
    assert r["found"] is False
    assert r["sources"] == []


def test_relevant_hit_returns_name_and_links():
    r = build_template_answer("pension", [_hit("Atal Pension Yojana", 0.55)])
    assert r["found"] is True
    assert r["sources"][0]["name"] == "Atal Pension Yojana"
    assert "More information: https://example.gov.in/info" in r["answer"]
    assert "Apply: https://example.gov.in/apply" in r["answer"]
    assert r["sources"][0]["official_url"] == "https://example.gov.in/info"


def test_only_application_url_is_still_shown():
    r = build_template_answer("q", [_hit("A", 0.5, info_url=None)])
    assert "Apply: https://example.gov.in/apply" in r["answer"]
    assert "not available" not in r["answer"].lower()
    assert r["sources"][0]["official_url"] == "https://example.gov.in/apply"


def test_missing_urls_is_stated_honestly():
    r = build_template_answer("q", [_hit("A", 0.5, info_url=None, application_url=None)])
    assert "official url is not available" in r["answer"].lower()
    assert r["sources"][0]["official_url"] is None


def test_unverified_scheme_gets_warning_and_verified_does_not():
    unverified = build_template_answer("q", [_hit("A", 0.5, status="unverified")])
    verified = build_template_answer("q", [_hit("A", 0.5, status="verified")])
    assert "not yet verified" in unverified["answer"].lower()
    assert "not yet verified" not in verified["answer"].lower()


def test_deadline_question_never_invents_a_date():
    r = build_template_answer("What is the last date to apply?", [_hit("A", 0.5)])
    assert "do not store application deadlines" in r["answer"]


def test_description_falls_back_to_detailed_benefits():
    hit = _hit("A", 0.5, desc=None)
    hit["scheme"]["detailed_benefits"] = "Benefit text from the record."
    r = build_template_answer("q", [hit])
    assert "Benefit text from the record." in r["answer"]
