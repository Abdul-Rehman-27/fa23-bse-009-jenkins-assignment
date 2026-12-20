import json
import pytest
import app as portal


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(portal, "DATA_FILE", str(tmp_path / "submissions.json"))
    portal.app.config["TESTING"] = True
    return portal.app.test_client()


VALID = {
    "student_name": "Muhammad Abdul Rehman",
    "registration_number": "FA23-BSE-009",
    "assignment_title": "Jenkins Assignment 3",
    "submission_url": "https://github.com/example/repo",
}


def test_valid_submission_is_saved(client):
    resp = client.post("/submit", data=VALID)
    assert resp.status_code == 302
    saved = json.loads(client.get("/submissions").data)
    assert len(saved) == 1
    assert saved[0]["registration_number"] == "FA23-BSE-009"


def test_missing_registration_number_is_rejected(client):
    data = dict(VALID, registration_number="")
    resp = client.post("/submit", data=data)
    assert resp.status_code == 400
    assert json.loads(client.get("/submissions").data) == []


def test_invalid_submission_url_is_rejected(client):
    data = dict(VALID, submission_url="not-a-valid-url")
    resp = client.post("/submit", data=data)
    assert resp.status_code == 400
    assert json.loads(client.get("/submissions").data) == []
