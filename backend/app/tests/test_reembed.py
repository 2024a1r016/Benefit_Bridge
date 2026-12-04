from types import SimpleNamespace

from app.services.reembed import needs_refresh, refresh_embedding


class FakeDb:
    def __init__(self):
        self.commits = 0

    def commit(self):
        self.commits += 1


def _scheme(embedding=None):
    return SimpleNamespace(
        id=1,
        name="Demo Scheme",
        short_description="Helps farmers.",
        detailed_benefits=None,
        eligibility_text=None,
        category="agriculture",
        embedding=embedding,
    )


def test_success_stores_vector_and_commits():
    db, scheme = FakeDb(), _scheme()
    ok = refresh_embedding(db, scheme, embed=lambda text: [0.1, 0.2])
    assert ok is True
    assert scheme.embedding == [0.1, 0.2]
    assert db.commits == 1


def test_embedding_input_contains_the_scheme_text():
    seen = []
    refresh_embedding(FakeDb(), _scheme(), embed=lambda t: seen.append(t) or [0.0])
    assert "Demo Scheme" in seen[0]
    assert "Category: agriculture" in seen[0]


def test_failure_clears_vector_and_does_not_raise():
    def boom(text):
        raise RuntimeError("model not available")

    db, scheme = FakeDb(), _scheme(embedding=[0.9, 0.9])
    ok = refresh_embedding(db, scheme, embed=boom)
    assert ok is False
    assert scheme.embedding is None  # stale vector removed, not left behind
    assert db.commits == 1  # the cleared state is saved


def test_no_refresh_needed_when_text_same_and_embedding_present():
    scheme = _scheme(embedding=[0.1])
    from app.ai.embeddings import scheme_text

    assert needs_refresh(scheme_text(scheme), scheme) is False


def test_refresh_needed_when_text_changed():
    from app.ai.embeddings import scheme_text

    scheme = _scheme(embedding=[0.1])
    before = scheme_text(scheme)
    scheme.short_description = "Now about something else."
    assert needs_refresh(before, scheme) is True


def test_refresh_needed_when_embedding_missing():
    from app.ai.embeddings import scheme_text

    scheme = _scheme(embedding=None)
    assert needs_refresh(scheme_text(scheme), scheme) is True
