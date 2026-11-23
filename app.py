import hashlib

import os
from slugify import slugify
from articles import Article
from flask import (Flask, render_template, request, session, make_response, redirect, jsonify)

app = Flask(__name__)
app.secret_key = "thisisverysecret"

users = {
    "admin": "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824"
}


articles = Article.all()

@app.route("/")
def main():
    return render_template("main.html")


@app.get("/admin")
def admin_page():
    if "user" in session:
        return "Ur already authenticated"
    return render_template("login.html")

@app.get("/logout")
def logout():
    if "user" not in session:
       return "You can't log out without log in"
    del session["user"]
    return "Logged out"
    

@app.post("/admin")
def admin_login():
    username = request.form["username"]
    password = request.form["password"]

    if username not in users:
        return render_template("login.html", error="username/password incorrect")

    hashed = hashlib.sha256(password.encode()).hexdigest()

    if users[username] != hashed:
        return render_template("login.html", error="username/password incorrect")

    session["user"] = username

    return "You are now authenticated"


@app.route("/blog")
def blog():
    articles = Article.all()
    return render_template("blog.html", articles=articles)


@app.route("/blog/<slug>")
def article(slug):
    articles = Article.all()
    if slug not in articles:
        return "article not found", 404
    article = articles[slug]
    return render_template("article.html", article=article, slug=slug)

# Delete aritcle page
@app.route("/blog/<slug>", methods=["DELETE"])
def delete_article(slug):
    user = session.get("user")

    if user is None:
        return jsonify({"error": "please log in"}), 401

    
    articles = Article.all()
    article = articles[slug]
    if article is None:
        return jsonify({"error": "article not found"}), 404

    # 1. Faylni o'chirish
    filename = os.path.basename(article.title) 
    path = os.path.join("articles/", filename)

    try:
        os.remove(path)
    except FileNotFoundError:
        return jsonify({"error": "File is missing on disk"}), 500
    except OSError:
        return jsonify({"error": "Could not delete file"}), 500

    # 2. Xotiradagi lug'atdan o'chirish
    del articles[slug]

    return "", 204
    

@app.get("/publish")
def publish():
    if "user" not in session:
        return redirect("/admin")

    return render_template("publish.html")

@app.post("/publish")
def article_publish():
    title = request.form["title"]
    text = request.form["text"]

    with open(f"articles/{title}", "w") as f:
        f.write(f"{text}\n")
    return "successful"





if __name__ == "__main__":
    app.run(debug=True)