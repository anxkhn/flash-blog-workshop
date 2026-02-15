"""API routes for Flash-Blog."""

from flask import jsonify, request, session

from flash_blog.api import api_bp
from flash_blog.database import get_db, query_db


@api_bp.route("/posts")
def get_posts():
    page = request.args.get("page", 1, type=int)
    per_page = 10
    offset = (page - 1) * per_page

    posts = query_db(
        "SELECT p.id, p.title, p.content, p.created_at, p.views, u.username FROM posts p JOIN users u ON p.author_id = u.id WHERE p.published = 1 ORDER BY p.created_at DESC LIMIT ? OFFSET ?",
        (per_page, offset),
    )

    return jsonify(
        {
            "posts": [dict(post) for post in posts],
            "page": page,
        }
    )


@api_bp.route("/posts/<int:post_id>")
def get_post(post_id):
    post = query_db(
        "SELECT p.id, p.title, p.content, p.created_at, p.views, u.username FROM posts p JOIN users u ON p.author_id = u.id WHERE p.id = ?",
        (post_id,),
        one=True,
    )

    if post is None:
        return jsonify({"error": "Post not found"}), 404

    return jsonify(dict(post))


@api_bp.route("/posts", methods=["POST"])
def create_post():
    if "user_id" not in session:
        return jsonify({"error": "Unauthorized"}), 401

    data = request.get_json()

    if not data:
        return jsonify({"error": "No data provided"}), 400

    title = data.get("title", "")
    content = data.get("content", "")

    if not title or not content:
        return jsonify({"error": "Title and content are required"}), 400

    db = get_db()
    cursor = db.execute(
        "INSERT INTO posts (title, content, author_id) VALUES (?, ?, ?)",
        (title, content, session["user_id"]),
    )
    db.commit()

    return jsonify(
        {
            "id": cursor.lastrowid,
            "title": title,
            "content": content,
        }
    ), 201


@api_bp.route("/posts/<int:post_id>", methods=["PUT"])
def update_post(post_id):
    if "user_id" not in session:
        return jsonify({"error": "Unauthorized"}), 401

    post = query_db("SELECT * FROM posts WHERE id = ?", (post_id,), one=True)

    if post is None:
        return jsonify({"error": "Post not found"}), 404

    if post["author_id"] != session["user_id"]:
        return jsonify({"error": "Unauthorized"}), 403

    data = request.get_json()

    if not data:
        return jsonify({"error": "No data provided"}), 400

    title = data.get("title", post["title"])
    content = data.get("content", post["content"])

    db = get_db()
    db.execute(
        "UPDATE posts SET title = ?, content = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
        (title, content, post_id),
    )
    db.commit()

    return jsonify({"success": True})


@api_bp.route("/posts/<int:post_id>", methods=["DELETE"])
def delete_post_api(post_id):
    if "user_id" not in session:
        return jsonify({"error": "Unauthorized"}), 401

    post = query_db("SELECT * FROM posts WHERE id = ?", (post_id,), one=True)

    if post is None:
        return jsonify({"error": "Post not found"}), 404

    if post["author_id"] != session["user_id"]:
        return jsonify({"error": "Unauthorized"}), 403

    db = get_db()
    db.execute("DELETE FROM comments WHERE post_id = ?", (post_id,))
    db.execute("DELETE FROM posts WHERE id = ?", (post_id,))
    db.commit()

    return jsonify({"success": True})


@api_bp.route("/posts/<int:post_id>/comments")
def get_comments(post_id):
    comments = query_db(
        "SELECT c.id, c.content, c.created_at, u.username FROM comments c JOIN users u ON c.author_id = u.id WHERE c.post_id = ? ORDER BY c.created_at",
        (post_id,),
    )

    return jsonify(
        {
            "comments": [dict(comment) for comment in comments],
        }
    )


@api_bp.route("/posts/<int:post_id>/comments", methods=["POST"])
def create_comment(post_id):
    if "user_id" not in session:
        return jsonify({"error": "Unauthorized"}), 401

    data = request.get_json()

    if not data:
        return jsonify({"error": "No data provided"}), 400

    content = data.get("content", "")

    if not content:
        return jsonify({"error": "Content is required"}), 400

    post = query_db("SELECT id FROM posts WHERE id = ?", (post_id,), one=True)

    if post is None:
        return jsonify({"error": "Post not found"}), 404

    db = get_db()
    cursor = db.execute(
        "INSERT INTO comments (post_id, author_id, content) VALUES (?, ?, ?)",
        (post_id, session["user_id"], content),
    )
    db.commit()

    return jsonify(
        {
            "id": cursor.lastrowid,
            "content": content,
        }
    ), 201


@api_bp.route("/users/<username>")
def get_user(username):
    user = query_db(
        "SELECT id, username, email, created_at, bio FROM users WHERE username = ?",
        (username,),
        one=True,
    )

    if user is None:
        return jsonify({"error": "User not found"}), 404

    posts_count = query_db(
        "SELECT COUNT(*) as count FROM posts WHERE author_id = ?",
        (user["id"],),
        one=True,
    )

    return jsonify(
        {
            "user": dict(user),
            "posts_count": posts_count["count"],
        }
    )


@api_bp.route("/search")
def search_posts():
    query = request.args.get("q", "")

    if not query:
        return jsonify({"posts": []})

    posts = query_db(
        "SELECT p.id, p.title, p.content, p.created_at, u.username FROM posts p JOIN users u ON p.author_id = u.id WHERE p.published = 1 AND (p.title LIKE ? OR p.content LIKE ?) ORDER BY p.created_at DESC LIMIT 20",
        (f"%{query}%", f"%{query}%"),
    )

    return jsonify(
        {
            "posts": [dict(post) for post in posts],
            "query": query,
        }
    )
