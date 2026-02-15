"""Blog routes for Flash-Blog."""

from flask import (
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from flash_blog.blog import blog_bp
from flash_blog.database import get_db, query_db


@blog_bp.route("/")
def index():
    page = request.args.get("page", 1, type=int)
    per_page = 10
    offset = (page - 1) * per_page

    posts = query_db(
        "SELECT p.*, u.username FROM posts p JOIN users u ON p.author_id = u.id WHERE p.published = 1 ORDER BY p.created_at DESC LIMIT ? OFFSET ?",
        (per_page, offset),
    )

    total = query_db(
        "SELECT COUNT(*) as count FROM posts WHERE published = 1", one=True
    )
    total_pages = (total["count"] + per_page - 1) // per_page if total else 1

    return render_template(
        "blog/index.html",
        posts=posts,
        page=page,
        total_pages=total_pages,
    )


@blog_bp.route("/post/<int:post_id>")
def view_post(post_id):
    post = query_db(
        "SELECT p.*, u.username FROM posts p JOIN users u ON p.author_id = u.id WHERE p.id = ?",
        (post_id,),
        one=True,
    )

    if post is None:
        flash("Post not found", "error")
        return redirect(url_for("blog.index"))

    db = get_db()
    db.execute("UPDATE posts SET views = views + 1 WHERE id = ?", (post_id,))
    db.commit()

    comments = query_db(
        "SELECT c.*, u.username FROM comments c JOIN users u ON c.author_id = u.id WHERE c.post_id = ? ORDER BY c.created_at",
        (post_id,),
    )

    return render_template("blog/view.html", post=post, comments=comments)


@blog_bp.route("/create", methods=["GET", "POST"])
def create_post():
    if "user_id" not in session:
        flash("Please log in to create a post", "error")
        return redirect(url_for("auth.login"))

    if request.method == "POST":
        title = request.form.get("title", "")
        content = request.form.get("content", "")
        published = request.form.get("published", "0") == "1"

        if not title or not content:
            flash("Title and content are required", "error")
            return render_template("blog/create.html")

        db = get_db()
        cursor = db.execute(
            "INSERT INTO posts (title, content, author_id, published) VALUES (?, ?, ?, ?)",
            (title, content, session["user_id"], published),
        )
        db.commit()

        flash("Post created successfully", "success")
        return redirect(url_for("blog.view_post", post_id=cursor.lastrowid))

    return render_template("blog/create.html")


@blog_bp.route("/edit/<int:post_id>", methods=["GET", "POST"])
def edit_post(post_id):
    if "user_id" not in session:
        flash("Please log in to edit a post", "error")
        return redirect(url_for("auth.login"))

    post = query_db(
        "SELECT * FROM posts WHERE id = ?",
        (post_id,),
        one=True,
    )

    if post is None:
        flash("Post not found", "error")
        return redirect(url_for("blog.index"))

    if post["author_id"] != session["user_id"]:
        flash("You can only edit your own posts", "error")
        return redirect(url_for("blog.view_post", post_id=post_id))

    if request.method == "POST":
        title = request.form.get("title", "")
        content = request.form.get("content", "")
        published = request.form.get("published", "0") == "1"

        if not title or not content:
            flash("Title and content are required", "error")
            return render_template("blog/edit.html", post=post)

        db = get_db()
        db.execute(
            "UPDATE posts SET title = ?, content = ?, published = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (title, content, published, post_id),
        )
        db.commit()

        flash("Post updated successfully", "success")
        return redirect(url_for("blog.view_post", post_id=post_id))

    return render_template("blog/edit.html", post=post)


@blog_bp.route("/delete/<int:post_id>", methods=["POST"])
def delete_post(post_id):
    if "user_id" not in session:
        return {"error": "Unauthorized"}, 401

    post = query_db(
        "SELECT * FROM posts WHERE id = ?",
        (post_id,),
        one=True,
    )

    if post is None:
        return {"error": "Post not found"}, 404

    if post["author_id"] != session["user_id"]:
        return {"error": "Unauthorized"}, 403

    db = get_db()
    db.execute("DELETE FROM comments WHERE post_id = ?", (post_id,))
    db.execute("DELETE FROM posts WHERE id = ?", (post_id,))
    db.commit()

    flash("Post deleted successfully", "success")
    return redirect(url_for("blog.index"))


@blog_bp.route("/post/<int:post_id>/comment", methods=["POST"])
def add_comment(post_id):
    if "user_id" not in session:
        return {"error": "Please log in to comment"}, 401

    content = request.form.get("content", "")

    if not content:
        return {"error": "Comment content is required"}, 400

    db = get_db()
    db.execute(
        "INSERT INTO comments (post_id, author_id, content) VALUES (?, ?, ?)",
        (post_id, session["user_id"], content),
    )
    db.commit()

    if request.headers.get("HX-Request"):
        comments = query_db(
            "SELECT c.*, u.username FROM comments c JOIN users u ON c.author_id = u.id WHERE c.post_id = ? ORDER BY c.created_at",
            (post_id,),
        )
        return render_template("partials/comments.html", comments=comments)

    return redirect(url_for("blog.view_post", post_id=post_id))


@blog_bp.route("/user/<username>")
def user_posts(username):
    page = request.args.get("page", 1, type=int)
    per_page = 10
    offset = (page - 1) * per_page

    user = query_db("SELECT * FROM users WHERE username = ?", (username,), one=True)

    if user is None:
        flash("User not found", "error")
        return redirect(url_for("blog.index"))

    posts = query_db(
        "SELECT * FROM posts WHERE author_id = ? AND published = 1 ORDER BY created_at DESC LIMIT ? OFFSET ?",
        (user["id"], per_page, offset),
    )

    total = query_db(
        "SELECT COUNT(*) as count FROM posts WHERE author_id = ? AND published = 1",
        (user["id"],),
        one=True,
    )
    total_pages = (total["count"] + per_page - 1) // per_page if total else 1

    return render_template(
        "blog/user_posts.html",
        user=user,
        posts=posts,
        page=page,
        total_pages=total_pages,
    )


@blog_bp.route("/search")
def search():
    query = request.args.get("q", "")

    if not query:
        return render_template("blog/search.html", posts=[], query="")

    posts = query_db(
        "SELECT p.*, u.username FROM posts p JOIN users u ON p.author_id = u.id WHERE p.published = 1 AND (p.title LIKE ? OR p.content LIKE ?) ORDER BY p.created_at DESC",
        (f"%{query}%", f"%{query}%"),
    )

    if request.headers.get("HX-Request"):
        return render_template("partials/search_results.html", posts=posts, query=query)

    return render_template("blog/search.html", posts=posts, query=query)
