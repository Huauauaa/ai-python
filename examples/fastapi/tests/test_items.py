def test_create_item(client):
    r = client.post("/items/", json={"title": "a", "description": "b"})
    assert r.status_code == 200
    body = r.json()
    assert body["id"] is not None
    assert body["title"] == "a"
    assert body["description"] == "b"
    assert "created_at" in body


def test_list_items(client):
    client.post("/items/", json={"title": "x"})
    client.post("/items/", json={"title": "y"})
    r = client.get("/items/")
    assert r.status_code == 200
    assert len(r.json()) == 2


def test_get_item(client):
    created = client.post("/items/", json={"title": "one"}).json()
    r = client.get(f"/items/{created['id']}")
    assert r.status_code == 200
    assert r.json()["title"] == "one"


def test_get_item_404(client):
    assert client.get("/items/999999").status_code == 404


def test_patch_item(client):
    created = client.post("/items/", json={"title": "old"}).json()
    r = client.patch(f"/items/{created['id']}", json={"title": "new"})
    assert r.status_code == 200
    assert r.json()["title"] == "new"


def test_patch_item_404(client):
    assert client.patch("/items/999999", json={"title": "x"}).status_code == 404


def test_delete_item(client):
    created = client.post("/items/", json={"title": "gone"}).json()
    r = client.delete(f"/items/{created['id']}")
    assert r.status_code == 200
    assert client.get(f"/items/{created['id']}").status_code == 404


def test_delete_item_404(client):
    assert client.delete("/items/999999").status_code == 404
