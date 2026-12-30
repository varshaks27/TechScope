
import os
import json
import sqlite3
from functools import wraps

from flask import (
    Flask, render_template, request, redirect,
    url_for, flash, session, abort
)
from werkzeug.security import generate_password_hash, check_password_hash


# =====================================================
# FLASK CONFIGURATION
# =====================================================

app = Flask(__name__)

app.secret_key = os.environ.get(
    "SECRET_KEY",
    "change-this-secret-key-before-deployment"
)

DATABASE = os.path.join(
    app.instance_path,
    "techscope.db"
)

os.makedirs(app.instance_path, exist_ok=True)


# =====================================================
# TOPICS
# =====================================================

topics = {
    "artificial-intelligence": {
        "name": "Artificial Intelligence",
        "description": "Explore AI, machine learning, generative AI and intelligent technologies shaping our future.",
        "icon": "✧"
    },
    "python-development": {
        "name": "Python Development",
        "description": "Learn Python programming, Flask, web development and practical software engineering.",
        "icon": "⌘"
    },
    "data-analytics": {
        "name": "Data Analytics",
        "description": "Discover data analysis, visualization, statistics and data-driven decision making.",
        "icon": "◈"
    },
    "cybersecurity": {
        "name": "Cybersecurity",
        "description": "Understand online security, privacy, cyber threats and ways to protect digital systems.",
        "icon": "⬡"
    }
}


# =====================================================
# DATABASE CONNECTION
# =====================================================

def get_db():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


# =====================================================
# INITIAL ARTICLES
# =====================================================

initial_articles = [
    {
        "slug": "artificial-intelligence-future",
        "title": "Artificial Intelligence and the Future of Everyday Work",
        "category": "Artificial Intelligence",
        "topic_slug": "artificial-intelligence",
        "read_time": "8 min read",
        "excerpt": "Discover how intelligent systems are changing the way we live and work.",
        "content": [
            {
                "heading": "Introduction",
                "body": "Artificial Intelligence (AI) is transforming the modern world. From virtual assistants to recommendation systems, AI is becoming part of our everyday activities."
            },
            {
                "heading": "How AI is changing everyday work",
                "body": "AI can help automate repetitive tasks, organize information, support communication and assist people in making informed decisions."
            },
            {
                "heading": "Applications of Artificial Intelligence",
                "body": "AI is used in healthcare, education, finance, transportation, customer support and software development."
            },
            {
                "heading": "The future of AI",
                "body": "Understanding AI capabilities, limitations, ethical concerns and responsible use will become increasingly important."
            }
        ]
    },
    {
        "slug": "python-web-development",
        "title": "Getting Started with Python Web Development",
        "category": "Python Development",
        "topic_slug": "python-development",
        "read_time": "6 min read",
        "excerpt": "Explore the foundations of building web applications using Python.",
        "content": [
            {
                "heading": "Introduction to Python Web Development",
                "body": "Python is a popular programming language used to create websites and web applications. Its readable syntax makes it a good choice for beginners."
            },
            {
                "heading": "What is Flask?",
                "body": "Flask is a lightweight Python web framework. It allows developers to create routes, handle requests and connect HTML templates to a Python application."
            },
            {
                "heading": "Understanding the basic structure",
                "body": "A Flask project commonly contains an app.py file, a templates folder for HTML files and a static folder for CSS, JavaScript and images."
            },
            {
                "heading": "Building your first application",
                "body": "Start with a homepage route, render an HTML template and run the development server locally. From there, add navigation, forms and database functionality."
            }
        ]
    },
    {
        "slug": "data-analytics-business",
        "title": "Why Data Analytics Matters in Modern Business",
        "category": "Data Analytics",
        "topic_slug": "data-analytics",
        "read_time": "7 min read",
        "excerpt": "Understand how data helps organizations make better decisions.",
        "content": [
            {
                "heading": "What is Data Analytics?",
                "body": "Data analytics is the process of examining information to identify patterns, understand trends and support decision making."
            },
            {
                "heading": "Why businesses use data analytics",
                "body": "Organizations use data analytics to understand customers, evaluate performance, identify opportunities and improve their operations."
            },
            {
                "heading": "Types of data analytics",
                "body": "Descriptive analytics explains what happened. Diagnostic analytics explores why it happened. Predictive analytics estimates what may happen, while prescriptive analytics helps identify possible actions."
            },
            {
                "heading": "The importance of data-driven decisions",
                "body": "Using reliable data can help organizations make more informed decisions instead of depending only on assumptions."
            }
        ]
    },
    {
        "slug": "cybersecurity-basics",
        "title": "Understanding the Basics of Cybersecurity",
        "category": "Cybersecurity",
        "topic_slug": "cybersecurity",
        "read_time": "5 min read",
        "excerpt": "Learn how to protect information and stay safe in the digital world.",
        "content": [
            {
                "heading": "What is Cybersecurity?",
                "body": "Cybersecurity involves protecting computers, networks, applications and information from digital attacks and unauthorized access."
            },
            {
                "heading": "Common cyber threats",
                "body": "Phishing, malware, ransomware and weak passwords are examples of common cybersecurity threats."
            },
            {
                "heading": "How to stay protected",
                "body": "Use strong and unique passwords, enable multi-factor authentication, install updates and avoid suspicious links or attachments."
            },
            {
                "heading": "Why cybersecurity matters",
                "body": "Good security practices help protect personal information, business data and digital services."
            }
        ]
    }
]


# =====================================================
# CREATE DATABASE TABLES AND INSERT SAMPLE ARTICLES
# =====================================================

def initialize_database():

    connection = get_db()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS articles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            slug TEXT UNIQUE NOT NULL,
            title TEXT NOT NULL,
            category TEXT NOT NULL,
            topic_slug TEXT NOT NULL,
            read_time TEXT DEFAULT '5 min read',
            excerpt TEXT NOT NULL,
            content TEXT NOT NULL,
            published INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS contacts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS subscribers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
    """)

    # Add the four original articles only if they do not exist.
    for article in initial_articles:
        cursor.execute(
            "SELECT id FROM articles WHERE slug = ?",
            (article["slug"],)
        )

        if cursor.fetchone() is None:
            cursor.execute("""
                INSERT INTO articles
                (slug, title, category, topic_slug,
                 read_time, excerpt, content, published)
                VALUES (?, ?, ?, ?, ?, ?, ?, 1)
            """, (
                article["slug"],
                article["title"],
                article["category"],
                article["topic_slug"],
                article["read_time"],
                article["excerpt"],
                json.dumps(article["content"]),
            ))

    admin_username = os.environ.get("ADMIN_USERNAME")
    admin_password = os.environ.get("ADMIN_PASSWORD")

    if admin_username and admin_password:
        cursor.execute(
            "SELECT id FROM admins WHERE username = ?",
            (admin_username,)
        )

        if cursor.fetchone() is None:
            cursor.execute("""
                INSERT INTO admins (username, password_hash)
                VALUES (?, ?)
            """, (
                admin_username,
                generate_password_hash(admin_password)
            ))

    connection.commit()
    connection.close()


initialize_database()


# =====================================================
# ARTICLE HELPERS
# =====================================================

def get_all_articles(search="", category=""):

    connection = get_db()

    query = """
        SELECT * FROM articles
        WHERE published = 1
    """

    parameters = []

    if search:
        query += """
            AND (
                title LIKE ?
                OR excerpt LIKE ?
                OR category LIKE ?
            )
        """

        keyword = f"%{search}%"
        parameters.extend([keyword, keyword, keyword])

    if category:
        query += " AND topic_slug = ?"
        parameters.append(category)

    query += " ORDER BY created_at DESC, id DESC"

    rows = connection.execute(query, parameters).fetchall()
    connection.close()

    result = {}

    for row in rows:
        article = dict(row)
        article["content"] = json.loads(article["content"])
        result[article["slug"]] = article

    return result


def get_article(slug):

    connection = get_db()

    row = connection.execute("""
        SELECT * FROM articles
        WHERE slug = ? AND published = 1
    """, (slug,)).fetchone()

    connection.close()

    if row is None:
        return None

    article = dict(row)
    article["content"] = json.loads(article["content"])

    return article


# =====================================================
# ADMIN LOGIN PROTECTION
# =====================================================

def admin_required(function):

    @wraps(function)
    def wrapper(*args, **kwargs):

        if not session.get("admin_logged_in"):
            return redirect(url_for("admin_login"))

        return function(*args, **kwargs)

    return wrapper


# =====================================================
# HOME PAGE
# =====================================================

@app.route("/")
def home():

    articles = get_all_articles()

    return render_template(
        "index.html",
        topics=topics,
        articles=articles
    )


# =====================================================
# EXPLORE PAGE: SEARCH AND FILTER
# =====================================================

@app.route("/blog")
def blog():

    search = request.args.get("search", "").strip()
    category = request.args.get("category", "").strip()

    if category and category not in topics:
        category = ""

    articles = get_all_articles(search, category)

    return render_template(
        "blog.html",
        topics=topics,
        articles=articles,
        search=search,
        selected_category=category
    )


# =====================================================
# INDIVIDUAL TOPIC PAGE
# =====================================================

@app.route("/topic/<slug>")
def topic(slug):

    selected_topic = topics.get(slug)

    if not selected_topic:
        abort(404)

    all_articles = get_all_articles()

    topic_articles = {
        key: article
        for key, article in all_articles.items()
        if article["topic_slug"] == slug
    }

    return render_template(
        "topic.html",
        topic=selected_topic,
        topic_articles=topic_articles
    )


# =====================================================
# INDIVIDUAL ARTICLE PAGE
# =====================================================

@app.route("/article/<slug>")
def article(slug):

    selected_article = get_article(slug)

    if not selected_article:
        abort(404)

    return render_template(
        "article.html",
        article=selected_article
    )


# =====================================================
# ABOUT PAGE
# =====================================================

@app.route("/about")
def about():
    return render_template("about.html")


# =====================================================
# CONTACT FORM: SAVE MESSAGES TO DATABASE
# =====================================================

@app.route("/contact", methods=["GET", "POST"])
def contact():

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        message = request.form.get("message", "").strip()

        if not name or not email or not message:
            flash("Please complete all the fields.", "error")

        elif "@" not in email or "." not in email.split("@")[-1]:
            flash("Please enter a valid email address.", "error")

        else:
            connection = get_db()

            connection.execute("""
                INSERT INTO contacts (name, email, message)
                VALUES (?, ?, ?)
            """, (name, email, message))

            connection.commit()
            connection.close()

            flash(
                "Thank you for contacting TechScope! Your message has been saved.",
                "success"
            )

            return redirect(url_for("contact"))

    return render_template("contact.html")


# =====================================================
# NEWSLETTER SUBSCRIPTION
# =====================================================

@app.route("/subscribe", methods=["POST"])
def subscribe():

    email = request.form.get("email", "").strip().lower()

    if not email or "@" not in email or "." not in email.split("@")[-1]:
        flash("Please enter a valid email address.", "error")
        return redirect(request.referrer or url_for("home"))

    connection = get_db()

    try:
        connection.execute("""
            INSERT INTO subscribers (email)
            VALUES (?)
        """, (email,))

        connection.commit()
        flash("Thank you for subscribing to TechScope!", "success")

    except sqlite3.IntegrityError:
        flash("This email is already subscribed.", "error")

    finally:
        connection.close()

    return redirect(request.referrer or url_for("home"))


# =====================================================
# ADMIN LOGIN
# =====================================================

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        connection = get_db()

        admin = connection.execute("""
            SELECT * FROM admins WHERE username = ?
        """, (username,)).fetchone()

        connection.close()

        if admin and check_password_hash(
            admin["password_hash"], password
        ):
            session["admin_logged_in"] = True
            session["admin_username"] = username

            return redirect(url_for("admin_dashboard"))

        flash("Incorrect username or password.", "error")

    return render_template("admin_login.html")


# =====================================================
# ADMIN LOGOUT
# =====================================================

@app.route("/admin/logout")
@admin_required
def admin_logout():

    session.clear()

    flash("You have been logged out.", "success")

    return redirect(url_for("admin_login"))


# =====================================================
# ADMIN DASHBOARD
# =====================================================

@app.route("/admin")
@admin_required
def admin_dashboard():

    connection = get_db()

    article_count = connection.execute(
        "SELECT COUNT(*) FROM articles"
    ).fetchone()[0]

    published_count = connection.execute(
        "SELECT COUNT(*) FROM articles WHERE published = 1"
    ).fetchone()[0]

    contact_count = connection.execute(
        "SELECT COUNT(*) FROM contacts"
    ).fetchone()[0]

    subscriber_count = connection.execute(
        "SELECT COUNT(*) FROM subscribers"
    ).fetchone()[0]

    all_articles = connection.execute("""
        SELECT * FROM articles
        ORDER BY created_at DESC, id DESC
    """).fetchall()

    contacts = connection.execute("""
        SELECT * FROM contacts
        ORDER BY created_at DESC
    """).fetchall()

    subscribers = connection.execute("""
        SELECT * FROM subscribers
        ORDER BY created_at DESC
    """).fetchall()

    connection.close()

    return render_template(
        "admin_dashboard.html",
        articles=all_articles,
        contacts=contacts,
        subscribers=subscribers,
        article_count=article_count,
        published_count=published_count,
        contact_count=contact_count,
        subscriber_count=subscriber_count
    )


# =====================================================
# ADMIN: ADD ARTICLE
# =====================================================

@app.route("/admin/article/new", methods=["GET", "POST"])
@admin_required
def admin_new_article():

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        slug = request.form.get("slug", "").strip().lower()
        category_slug = request.form.get("topic_slug", "").strip()
        excerpt = request.form.get("excerpt", "").strip()
        read_time = request.form.get("read_time", "5 min read").strip()
        content_text = request.form.get("content", "").strip()
        published = 1 if request.form.get("published") else 0

        if not all([
            title, slug, category_slug, excerpt, content_text
        ]):
            flash("Please complete all required fields.", "error")
            return render_template("admin_article_form.html", article=None, topics=topics)

        if category_slug not in topics:
            flash("Please select a valid category.", "error")
            return render_template("admin_article_form.html", article=None, topics=topics)

        # Each paragraph becomes an article content section.
        content = []

        for index, paragraph in enumerate(
            [p.strip() for p in content_text.split("\n\n") if p.strip()],
            start=1
        ):
            content.append({
                "heading": "Introduction" if index == 1 else f"Section {index}",
                "body": paragraph
            })

        category = topics[category_slug]["name"]

        connection = get_db()

        try:
            connection.execute("""
                INSERT INTO articles
                (slug, title, category, topic_slug, read_time,
                 excerpt, content, published)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                slug,
                title,
                category,
                category_slug,
                read_time,
                excerpt,
                json.dumps(content),
                published
            ))

            connection.commit()
            flash("Article created successfully.", "success")
            return redirect(url_for("admin_dashboard"))

        except sqlite3.IntegrityError:
            flash("That article URL already exists. Choose another slug.", "error")

        finally:
            connection.close()

    return render_template(
        "admin_article_form.html",
        article=None,
        topics=topics
    )


# =====================================================
# ADMIN: EDIT ARTICLE
# =====================================================

@app.route("/admin/article/<int:article_id>/edit", methods=["GET", "POST"])
@admin_required
def admin_edit_article(article_id):

    connection = get_db()

    row = connection.execute(
        "SELECT * FROM articles WHERE id = ?",
        (article_id,)
    ).fetchone()

    if row is None:
        connection.close()
        abort(404)

    article_data = dict(row)

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        slug = request.form.get("slug", "").strip().lower()
        category_slug = request.form.get("topic_slug", "").strip()
        excerpt = request.form.get("excerpt", "").strip()
        read_time = request.form.get("read_time", "5 min read").strip()
        content_text = request.form.get("content", "").strip()
        published = 1 if request.form.get("published") else 0

        if not all([title, slug, category_slug, excerpt, content_text]):
            flash("Please complete all required fields.", "error")
            connection.close()
            return redirect(url_for("admin_edit_article", article_id=article_id))

        if category_slug not in topics:
            flash("Please select a valid category.", "error")
            connection.close()
            return redirect(url_for("admin_edit_article", article_id=article_id))

        content = []

        for index, paragraph in enumerate(
            [p.strip() for p in content_text.split("\n\n") if p.strip()],
            start=1
        ):
            content.append({
                "heading": "Introduction" if index == 1 else f"Section {index}",
                "body": paragraph
            })

        try:
            connection.execute("""
                UPDATE articles
                SET slug = ?, title = ?, category = ?, topic_slug = ?,
                    read_time = ?, excerpt = ?, content = ?, published = ?
                WHERE id = ?
            """, (
                slug,
                title,
                topics[category_slug]["name"],
                category_slug,
                read_time,
                excerpt,
                json.dumps(content),
                published,
                article_id
            ))

            connection.commit()
            flash("Article updated successfully.", "success")
            connection.close()

            return redirect(url_for("admin_dashboard"))

        except sqlite3.IntegrityError:
            flash("That article URL is already in use.", "error")

    connection.close()

    article_data["content_text"] = "\n\n".join(
        section["body"]
        for section in json.loads(article_data["content"])
    )

    return render_template(
        "admin_article_form.html",
        article=article_data,
        topics=topics
    )


# =====================================================
# ADMIN: DELETE ARTICLE
# =====================================================

@app.route("/admin/article/<int:article_id>/delete", methods=["POST"])
@admin_required
def admin_delete_article(article_id):

    connection = get_db()

    connection.execute(
        "DELETE FROM articles WHERE id = ?",
        (article_id,)
    )

    connection.commit()
    connection.close()

    flash("Article deleted successfully.", "success")

    return redirect(url_for("admin_dashboard"))


# =====================================================
# RUN APPLICATION
# =====================================================

if __name__ == "__main__":
    app.run(debug=True)
