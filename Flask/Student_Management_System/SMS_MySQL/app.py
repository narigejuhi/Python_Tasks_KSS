"""Flask frontend: python app.py"""
import os

import requests
from flask import Flask, Response, jsonify, redirect, render_template, request, session

app = Flask(__name__)
app.secret_key = os.urandom(24)
USER, PASSWORD = "admin@college.com", "admin123"  # demo login
API = "http://127.0.0.1:8000"


@app.route("/")
def home():
    if not session.get("user"):
        return redirect("/login")
    return render_template("index.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    error = ""
    if request.method == "POST":
        if request.form.get("email", "").strip().lower() == USER and request.form.get("password") == PASSWORD:
            session["user"] = USER
            return redirect("/")
        error = "Wrong email or password."
    return render_template("login.html", error=error)


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


@app.route("/api/<path:path>", methods=["GET", "POST", "PUT", "DELETE"])
def proxy(path):
    if not session.get("user"):
        return jsonify(detail="Please log in"), 401
    try:
        r = requests.request(request.method, f"{API}/{path}", data=request.get_data(),
                             headers={"Content-Type": "application/json"}, timeout=5)
    except requests.RequestException:
        return jsonify(detail="Start server.py on port 8000 first"), 503
    return Response(r.content, r.status_code, content_type=r.headers.get("content-type"))


if __name__ == "__main__":
    app.run(port=5001, debug=True)
