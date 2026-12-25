import pytest
from api import create_app

USERS = {"sara": ("pass-sara", "user"), "omar": ("pass-omar", "user"), "admin": ("pass-admin", "admin")}


@pytest.fixture
def client():
    return create_app(USERS).test_client()


def auth(client, name):
    res = client.post("/login", json={"username": name, "password": USERS[name][0]})
    return {"Authorization": "Bearer " + res.get_json()["token"]}


def new_ticket(client, name="sara"):
    return client.post("/tickets", json={"title": "VPN down"}, headers=auth(client, name))


def test_login_required(client):
    assert client.post("/tickets", json={"title": "x"}).status_code == 401


def test_owner_can_read(client):
    ticket_id = new_ticket(client).get_json()["id"]
    assert client.get(f"/tickets/{ticket_id}", headers=auth(client, "sara")).status_code == 200


def test_user_cannot_read_others_ticket(client):
    ticket_id = new_ticket(client).get_json()["id"]
    assert client.get(f"/tickets/{ticket_id}", headers=auth(client, "omar")).status_code == 404


def test_only_admin_can_advance(client):
    ticket_id = new_ticket(client).get_json()["id"]
    url = f"/tickets/{ticket_id}/advance"
    assert client.post(url, headers=auth(client, "sara")).status_code == 403
    assert client.post(url, headers=auth(client, "admin")).status_code == 200


def test_lockout_after_failed_logins(client):
    for _ in range(5):
        assert client.post("/login", json={"username": "sara", "password": "bad"}).status_code == 401
    res = client.post("/login", json={"username": "sara", "password": "pass-sara"})
    assert res.status_code == 429


def test_invalid_input_rejected(client):
    res = client.post("/tickets", json={"title": ""}, headers=auth(client, "sara"))
    assert res.status_code == 400
