import pytest
from django.test import Client
from accounts.models import User

pytestmark = pytest.mark.django_db
ROOT = "/api/v1/"
PASSWORD = "Harbor-acorn-7269"


@pytest.mark.parametrize("role", ["candidate", "recruiter"])
def test_session_lifecycle(role):
    client = Client(enforce_csrf_checks=True)
    client.get(ROOT + "session/")
    fields = {"username": "test-user", "password": PASSWORD, "role": role}

    def post(action, data):
        return client.post(ROOT + action + "/", data, content_type="application/json",
                           HTTP_X_CSRFTOKEN=client.cookies["csrftoken"].value)

    assert client.post(ROOT + "register/", fields).status_code == 403
    assert post("register", fields).status_code == 201
    assert client.get(ROOT + "workspace/" + role + "/").status_code == 200
    assert client.get(ROOT + "workspace/administrator/").status_code == 403
    other = "candidate" if role == "recruiter" else "recruiter"
    assert client.get(ROOT + "workspace/" + other + "/").status_code == 403
    assert post("logout", {}).status_code == 204
    assert client.get(ROOT + "workspace/" + role + "/").status_code == 403
    assert post("login", dict(fields, password="wrong")).status_code == 401
    assert post("login", fields).json()["role"] == role


def test_admin_access(client):
    assert client.post(ROOT + "register/", {"username": "x", "password": PASSWORD, "role": "administrator"}).status_code == 400
    user = User.objects.create_superuser(username="admin", password=PASSWORD)
    client.force_login(user)
    assert client.get(ROOT + "workspace/administrator/").status_code == 200
    assert client.get("/admin/").status_code == 200
