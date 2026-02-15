"""Tests for API routes."""

import json


def test_api_get_posts(client):
    response = client.get("/api/posts")
    assert response.status_code == 200
    data = json.loads(response.data)
    assert "posts" in data


def test_api_get_single_post(client, auth_client):
    auth_client.post(
        "/blog/create",
        data={
            "title": "API Test Post",
            "content": "Content for API test.",
            "published": "1",
        },
    )
    response = client.get("/api/posts/1")
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data["title"] == "API Test Post"


def test_api_get_nonexistent_post(client):
    response = client.get("/api/posts/999")
    assert response.status_code == 404


def test_api_create_post_requires_auth(client):
    response = client.post(
        "/api/posts",
        data=json.dumps({"title": "API Post", "content": "Content"}),
        content_type="application/json",
    )
    assert response.status_code == 401


def test_api_create_post_success(auth_client):
    response = auth_client.post(
        "/api/posts",
        data=json.dumps({"title": "New API Post", "content": "API content here."}),
        content_type="application/json",
    )
    assert response.status_code == 201
    data = json.loads(response.data)
    assert data["title"] == "New API Post"


def test_api_update_post(auth_client):
    auth_client.post(
        "/blog/create",
        data={
            "title": "Original",
            "content": "Original content.",
            "published": "1",
        },
    )
    response = auth_client.put(
        "/api/posts/1",
        data=json.dumps({"title": "Updated via API", "content": "Updated content."}),
        content_type="application/json",
    )
    assert response.status_code == 200


def test_api_delete_post(auth_client):
    auth_client.post(
        "/blog/create",
        data={
            "title": "To Delete via API",
            "content": "Will be deleted.",
            "published": "1",
        },
    )
    response = auth_client.delete("/api/posts/1")
    assert response.status_code == 200


def test_api_get_comments(client, auth_client):
    auth_client.post(
        "/blog/create",
        data={
            "title": "Post with Comments",
            "content": "Content.",
            "published": "1",
        },
    )
    auth_client.post("/post/1/comment", data={"content": "A comment."})
    response = client.get("/api/posts/1/comments")
    assert response.status_code == 200
    data = json.loads(response.data)
    assert "comments" in data


def test_api_search_posts(client, auth_client):
    auth_client.post(
        "/blog/create",
        data={
            "title": "Searchable API Post",
            "content": "Some searchable content.",
            "published": "1",
        },
    )
    response = client.get("/api/search?q=Searchable")
    assert response.status_code == 200
    data = json.loads(response.data)
    assert len(data["posts"]) > 0


def test_api_get_user(client, auth_client):
    response = client.get("/api/users/testuser")
    assert response.status_code == 200
    data = json.loads(response.data)
    assert "user" in data
    assert data["user"]["username"] == "testuser"


def test_api_get_nonexistent_user(client):
    response = client.get("/api/users/nonexistent")
    assert response.status_code == 404


def test_api_create_post_missing_data(auth_client):
    response = auth_client.post(
        "/api/posts",
        data=json.dumps({"title": "", "content": ""}),
        content_type="application/json",
    )
    assert response.status_code == 400


def test_api_create_comment(auth_client):
    auth_client.post(
        "/blog/create",
        data={
            "title": "Post for API Comment",
            "content": "Content.",
            "published": "1",
        },
    )
    response = auth_client.post(
        "/api/posts/1/comments",
        data=json.dumps({"content": "API comment content."}),
        content_type="application/json",
    )
    assert response.status_code == 201


def test_api_update_post_unauthorized(client, auth_client):
    auth_client.post(
        "/blog/create",
        data={
            "title": "Auth Test",
            "content": "Content.",
            "published": "1",
        },
    )
    response = client.put(
        "/api/posts/1",
        data=json.dumps({"title": "Hacked", "content": "Hacked."}),
        content_type="application/json",
    )
    assert response.status_code == 401


def test_api_pagination(client):
    response = client.get("/api/posts?page=1")
    assert response.status_code == 200
    data = json.loads(response.data)
    assert "page" in data
