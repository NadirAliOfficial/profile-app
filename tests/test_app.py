import io
import os

import pytest

import app as module


@pytest.fixture
def client(tmp_path, monkeypatch):
    # init_db() is not called on purpose: `flask run` never calls it either
    monkeypatch.setitem(module.app.config, "DATABASE", str(tmp_path / "test.db"))
    monkeypatch.setattr(module, "UPLOADS", str(tmp_path))
    module.app.config["TESTING"] = True
    with module.app.test_client() as client:
        yield client


def png(name):
    return (io.BytesIO(b"\x89PNG\r\n"), name)


def images(tmp_path):
    return sorted(f for f in os.listdir(tmp_path) if f.endswith(".png"))


def test_create_profile_without_image(client):
    response = client.post("/new", data={"name": "Test User", "about": "Just a test."}, follow_redirects=True)
    assert response.status_code == 200
    assert b"Test User" in response.data
    assert b"Just a test." in response.data


def test_first_request_on_a_new_database(client):
    assert client.get("/").status_code == 200


def test_the_real_database_is_not_touched(client):
    before = os.path.exists(module.DB) and os.path.getmtime(module.DB)
    client.post("/new", data={"name": "Someone"})
    assert (os.path.exists(module.DB) and os.path.getmtime(module.DB)) == before


def test_new_image_replaces_the_old_file(client, tmp_path):
    client.post("/new", data={"name": "A", "image": png("one.png")})
    client.post("/profile/1/edit", data={"name": "A", "image": png("two.png")})
    assert len(images(tmp_path)) == 1 and images(tmp_path)[0].endswith("two.png")
    client.post("/profile/1/edit", data={"name": "B"})  # no new image: keep the current one
    assert len(images(tmp_path)) == 1
    client.post("/profile/1/delete")
    assert images(tmp_path) == []
