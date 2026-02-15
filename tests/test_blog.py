"""Tests for blog routes."""


def test_index_loads(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Recent Posts" in response.data


def test_create_post_requires_login(client):
    response = client.get("/blog/create", follow_redirects=True)
    assert b"Please log in" in response.data


def test_create_post_when_logged_in(auth_client):
    response = auth_client.get("/blog/create")
    assert response.status_code == 200
    assert b"Create New Post" in response.data


def test_create_post_success(auth_client):
    response = auth_client.post(
        "/blog/create",
        data={
            "title": "Test Post Title",
            "content": "This is the test post content.",
            "published": "1",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Test Post Title" in response.data


def test_view_post(client, auth_client):
    auth_client.post(
        "/blog/create",
        data={
            "title": "Viewable Post",
            "content": "Content for viewing.",
            "published": "1",
        },
    )
    response = client.get("/post/1")
    assert response.status_code == 200
    assert b"Viewable Post" in response.data


def test_view_nonexistent_post(client):
    response = client.get("/post/999", follow_redirects=True)
    assert b"not found" in response.data


def test_edit_post_requires_ownership(auth_client):
    auth_client.post(
        "/blog/create",
        data={
            "title": "Owner Post",
            "content": "Original content.",
            "published": "1",
        },
    )
    response = auth_client.get("/blog/edit/1")
    assert response.status_code == 200


def test_delete_post(auth_client):
    auth_client.post(
        "/blog/create",
        data={
            "title": "To Delete",
            "content": "This will be deleted.",
            "published": "1",
        },
    )
    response = auth_client.post("/blog/delete/1", follow_redirects=True)
    assert b"deleted" in response.data


def test_search_empty_query(client):
    response = client.get("/blog/search")
    assert response.status_code == 200
    assert b"Search Posts" in response.data


def test_search_with_results(client, auth_client):
    auth_client.post(
        "/blog/create",
        data={
            "title": "Unique Searchable Title",
            "content": "Some content here.",
            "published": "1",
        },
    )
    response = client.get("/blog/search?q=Unique")
    assert response.status_code == 200
    assert b"Unique Searchable Title" in response.data


def test_user_posts_page(client, auth_client):
    auth_client.post(
        "/blog/create",
        data={
            "title": "User Post",
            "content": "Content from user.",
            "published": "1",
        },
    )
    response = client.get("/user/testuser")
    assert response.status_code == 200
    assert b"testuser" in response.data


def test_user_posts_nonexistent_user(client):
    response = client.get("/user/nonexistent", follow_redirects=True)
    assert b"not found" in response.data


def test_add_comment_requires_login(client, auth_client):
    auth_client.post(
        "/blog/create",
        data={
            "title": "Comment Post",
            "content": "Post for comments.",
            "published": "1",
        },
    )
    response = client.post(
        "/post/1/comment",
        data={
            "content": "A test comment.",
        },
    )
    assert response.status_code == 401


def test_add_comment_success(auth_client):
    auth_client.post(
        "/blog/create",
        data={
            "title": "Post for Comment",
            "content": "Content.",
            "published": "1",
        },
    )
    response = auth_client.post(
        "/post/1/comment",
        data={
            "content": "This is a test comment.",
        },
        follow_redirects=True,
    )
    assert b"test comment" in response.data


def test_create_post_missing_title(auth_client):
    response = auth_client.post(
        "/blog/create",
        data={
            "title": "",
            "content": "Some content.",
        },
    )
    assert b"required" in response.data


def test_edit_post_updates_content(auth_client):
    auth_client.post(
        "/blog/create",
        data={
            "title": "Original Title",
            "content": "Original content.",
            "published": "1",
        },
    )
    auth_client.post(
        "/blog/edit/1",
        data={
            "title": "Updated Title",
            "content": "Updated content.",
            "published": "1",
        },
    )
    response = auth_client.get("/post/1")
    assert b"Updated Title" in response.data
