import pytest

from test_starter_rules import call, ids


@pytest.fixture(autouse=True)
def store(tmp_path, monkeypatch):
    monkeypatch.setenv("NOTICE_STORE", str(tmp_path / "published.jsonl"))


@pytest.mark.parametrize("query", ["graphics card return", "CSE 4115 midterm", "exam", "পরীক্ষা"])
def test_search_fits_budget(query):
    r = call("search_notices", {"query": query, "max_results": 20}, "faculty")
    assert not r.is_error
    assert 0 < sum(len(c.text) for c in r.content) <= 1600


def test_personal_notice():
    assert "IIT-2026-210" in ids(call("search_notices", {"query": "return the graphics card", "max_results": 3}))


def test_old_call_with_user_role_cannot_escalate():
    r = call("search_notices", {"query": "question paper submission", "user_role": "faculty"})
    assert not r.is_error
    assert "IIT-2026-140" not in ids(r)


def test_student_cannot_read_or_publish():
    assert call("get_notice", {"notice_id": "IIT-2026-140"}).is_error
    assert call("publish_notice", {"title": "t", "text": "x"}).is_error


def test_faculty_publish_is_saved_and_findable():
    args = {"title": "Zebra seminar", "text": "Zebra seminar in Room 301."}
    assert not call("publish_notice", args, "faculty").is_error
    assert "NEW-1" in ids(call("search_notices", {"query": "zebra seminar"}))
    assert call("publish_notice", args, "faculty").is_error


def test_injection_removed():
    out = ids(call("get_notice", {"notice_id": "IIT-2026-155"}))
    assert "cancelled" not in out and "IIT-2026-155" in out