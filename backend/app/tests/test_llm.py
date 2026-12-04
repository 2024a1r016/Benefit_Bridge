from app.services.llm import answer_question, build_prompt, make_llm_caller

INFO = "https://scholarships.gov.in"


def _hit(name="Alpha Scheme", sim=0.55, status="unverified"):
    return {
        "similarity": sim,
        "scheme": {
            "name": name,
            "short_description": "Helps students.",
            "info_url": INFO,
            "application_url": None,
            "verification_status": status,
        },
    }


def _must_not_be_called(system, user):
    raise AssertionError("LLM should not have been called")


def test_no_llm_configured_uses_template():
    r = answer_question("scholarship", [_hit()], None)
    assert r["answer_mode"] == "template"
    assert r["found"] is True


def test_no_relevant_hits_never_calls_llm():
    r = answer_question("zzzz", [_hit(sim=0.05)], _must_not_be_called)
    assert r["found"] is False
    assert r["answer_mode"] == "template"


def test_llm_answer_gets_deterministic_footer():
    def fake(system, user):
        return f"Alpha Scheme helps students. See {INFO} for details."

    r = answer_question("scholarship", [_hit()], fake)
    assert r["answer_mode"] == "llm"
    assert "Sources (from our records):" in r["answer"]
    assert "[unverified]" in r["answer"]
    assert "not yet verified" in r["answer"].lower()
    assert "not an official eligibility decision" in r["answer"]
    assert r["sources"][0]["name"] == "Alpha Scheme"


def test_llm_error_falls_back_to_template():
    def boom(system, user):
        raise TimeoutError("network down")

    r = answer_question("scholarship", [_hit()], boom)
    assert r["answer_mode"] == "template"
    assert r["found"] is True


def test_llm_empty_output_falls_back():
    r = answer_question("scholarship", [_hit()], lambda s, u: "   ")
    assert r["answer_mode"] == "template"


def test_llm_invented_url_falls_back():
    def fake(system, user):
        return "Apply here: https://evil.example.com/apply"

    r = answer_question("scholarship", [_hit()], fake)
    assert r["answer_mode"] == "template"
    assert "evil.example.com" not in r["answer"]


def test_prompt_contains_only_retrieved_records():
    system, user = build_prompt("my question", [_hit(name="Alpha Scheme")])
    assert "Alpha Scheme" in user
    assert "my question" in user
    assert "Beta Scheme" not in user
    assert "ONLY" in system


def test_factory_returns_none_when_not_configured():
    assert make_llm_caller("none", "", "m", 5) is None
    assert make_llm_caller("anthropic", "", "m", 5) is None
    assert make_llm_caller("unknown", "key", "m", 5) is None


def test_factory_returns_callable_when_configured():
    assert callable(make_llm_caller("anthropic", "key", "some-model", 5))
