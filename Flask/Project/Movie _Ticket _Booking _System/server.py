import os
from contextlib import contextmanager
from datetime import datetime
from functools import wraps

import pymysql
from pymysql.cursors import DictCursor
from flask import Flask, jsonify, redirect, request, session, send_from_directory, url_for

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIST = os.path.join(BASE_DIR, "frontend", "dist")
app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "change-this-secret-key")
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")

DB = dict(host=os.getenv("MYSQL_HOST", "localhost"), user=os.getenv("MYSQL_USER", "root"),
          password=os.getenv("MYSQL_PASSWORD", "root"),  # set your MySQL password
          port=int(os.getenv("MYSQL_PORT", "3306")), charset="utf8mb4", cursorclass=DictCursor)
DB_NAME = os.getenv("MYSQL_DATABASE", "cinewave")


@contextmanager
def db():
    """One transaction: commit on success, rollback on any error."""
    con = pymysql.connect(database=DB_NAME, **DB)
    try:
        with con.cursor() as cur:
            yield cur
        con.commit()
    except Exception:
        con.rollback()
        raise
    finally:
        con.close()


def initialize_database():
    con = pymysql.connect(**DB)
    with con.cursor() as cur:
        cur.execute(f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}` CHARACTER SET utf8mb4")
    con.close()
    with db() as cur:
        cur.execute("""CREATE TABLE IF NOT EXISTS movies (
            id INT AUTO_INCREMENT PRIMARY KEY, title VARCHAR(150) NOT NULL,
            genre VARCHAR(60), language VARCHAR(40), duration_minutes INT,
            show_time VARCHAR(20) NOT NULL, price DECIMAL(8,2) NOT NULL,
            total_seats INT NOT NULL, available_seats INT NOT NULL) ENGINE=InnoDB""")
        cur.execute("""CREATE TABLE IF NOT EXISTS bookings (
            id INT AUTO_INCREMENT PRIMARY KEY, movie_id INT NOT NULL,
            customer_name VARCHAR(100) NOT NULL, seats INT NOT NULL,
            seat_numbers VARCHAR(100) NOT NULL, total_amount DECIMAL(10,2) NOT NULL,
            status VARCHAR(10) NOT NULL DEFAULT 'BOOKED', booked_at DATETIME NOT NULL,
            FOREIGN KEY (movie_id) REFERENCES movies(id) ON DELETE CASCADE) ENGINE=InnoDB""")


class ApiError(Exception):
    def __init__(self, message, code=400):
        self.message, self.code = message, code


@app.errorhandler(ApiError)
def api_error(e):
    return jsonify(error=e.message), e.code


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "username" not in session:
            raise ApiError("Please log in to continue.", 401)
        return view(*args, **kwargs)
    return wrapped


@app.get("/assets/<path:filename>")
def frontend_assets(filename):
    return send_from_directory(os.path.join(FRONTEND_DIST, "assets"), filename)


@app.get("/")
def home():
    index_file = os.path.join(FRONTEND_DIST, "index.html")
    if not os.path.isfile(index_file):
        return ("CineWave frontend is not built. Run: cd frontend && npm install && npm run build", 503)
    return send_from_directory(FRONTEND_DIST, "index.html")


@app.get("/login")
def login_page():
    return redirect(url_for("home"))


@app.post("/auth/login")
def auth_login():
    d = request.get_json(silent=True) or {}
    username = str(d.get("username", "")).strip()
    password = str(d.get("password", ""))
    if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
        session.clear()
        session["username"] = ADMIN_USERNAME
        return jsonify(username=ADMIN_USERNAME)
    return jsonify(error="Incorrect username or password."), 401


@app.get("/auth/me")
def auth_me():
    if "username" not in session:
        return jsonify(error="Not signed in"), 401
    return jsonify(username=session["username"])


@app.post("/auth/logout")
def auth_logout():
    session.clear()
    return jsonify(message="Signed out")


def movie_json(m):
    return {**m, "price": float(m["price"])}


def find_movie(cur, movie_id, lock=False):
    cur.execute("SELECT * FROM movies WHERE id=%s" + (" FOR UPDATE" if lock else ""), (movie_id,))
    movie = cur.fetchone()
    if not movie:
        raise ApiError("Movie not found", 404)
    return movie


def movie_data():
    d = request.get_json(silent=True) or {}
    try:
        out = {k: str(d.get(k) or "").strip() for k in ("title", "genre", "language")}
        out["duration_minutes"] = int(d.get("duration_minutes") or 0)
        out["show_time"] = datetime.fromisoformat(d["show_time"]).strftime("%Y-%m-%d %H:%M")
        out["price"] = float(d["price"])
    except (KeyError, TypeError, ValueError):
        raise ApiError("Enter a valid show time, price and duration.")
    if not out["title"] or not 0 < out["price"] < 100000:
        raise ApiError("Title and a price above 0 are required.")
    return out


@app.get("/movies")
@app.get("/available-shows", defaults={"only_free": True})
@login_required
def list_movies(only_free=False):
    with db() as cur:
        where = "WHERE available_seats > 0" if only_free else ""
        cur.execute(f"SELECT * FROM movies {where} ORDER BY show_time")
        return jsonify([movie_json(m) for m in cur.fetchall()])


@app.get("/search-movie/<name>")
@login_required
def search_movie(name):
    with db() as cur:
        cur.execute("SELECT * FROM movies WHERE title LIKE %s", (f"%{name}%",))
        rows = cur.fetchall()
    if not rows:
        raise ApiError("No movie found", 404)
    return jsonify([movie_json(m) for m in rows])


@app.get("/movies/<int:movie_id>")
@login_required
def get_movie(movie_id):
    with db() as cur:
        movie = movie_json(find_movie(cur, movie_id))
        cur.execute("SELECT seat_numbers FROM bookings WHERE movie_id=%s AND status='BOOKED'", (movie_id,))
        movie["booked"] = [s for r in cur.fetchall() for s in r["seat_numbers"].split(",")]
    return jsonify(movie)


@app.post("/movies")
@login_required
def add_movie():
    d = movie_data()
    try:
        seats = int((request.get_json(silent=True) or {}).get("total_seats"))
    except (TypeError, ValueError):
        seats = 0
    if not 1 <= seats <= 200:
        raise ApiError("Total seats must be 1 to 200.")
    d.update(total_seats=seats, available_seats=seats)
    with db() as cur:
        cur.execute(f"INSERT INTO movies ({','.join(d)}) VALUES ({','.join(['%s'] * len(d))})", list(d.values()))
        return jsonify(id=cur.lastrowid), 201


@app.put("/movies/<int:movie_id>")
@login_required
def update_movie(movie_id):
    d = movie_data()
    with db() as cur:
        find_movie(cur, movie_id)
        cur.execute(f"UPDATE movies SET {','.join(k + '=%s' for k in d)} WHERE id=%s", [*d.values(), movie_id])
    return jsonify(message="Movie updated")


@app.delete("/movies/<int:movie_id>")
@login_required
def delete_movie(movie_id):
    with db() as cur:
        find_movie(cur, movie_id)
        cur.execute("DELETE FROM movies WHERE id=%s", (movie_id,))
    return jsonify(message="Movie deleted")


@app.post("/book-ticket/<int:movie_id>")
@login_required
def book_ticket(movie_id):
    d = request.get_json(silent=True) or {}
    name = str(d.get("customer_name") or "").strip()[:100]
    seats = d.get("seats")
    if not name or not isinstance(seats, list) or not 1 <= len(seats) <= 10:
        raise ApiError("Enter a name and pick 1 to 10 seats.")
    with db() as cur:
        movie = find_movie(cur, movie_id, lock=True)  # row lock stops double booking
        valid = {f"{chr(65 + i // 10)}{i % 10 + 1}" for i in range(movie["total_seats"])}
        cur.execute("SELECT seat_numbers FROM bookings WHERE movie_id=%s AND status='BOOKED' FOR UPDATE", (movie_id,))
        taken = {s for r in cur.fetchall() for s in r["seat_numbers"].split(",")}
        if len({str(s) for s in seats}) != len(seats) or not all(str(s) in valid for s in seats):
            raise ApiError("Invalid seat selection.")
        if taken & set(seats):
            raise ApiError("Some seats were just booked. Pick others.", 409)
        total = movie["price"] * len(seats)
        cur.execute("""INSERT INTO bookings (movie_id,customer_name,seats,seat_numbers,total_amount,booked_at)
                       VALUES (%s,%s,%s,%s,%s,%s)""",
                    (movie_id, name, len(seats), ",".join(seats), total, datetime.now()))
        booking_id = cur.lastrowid
        cur.execute("UPDATE movies SET available_seats=available_seats-%s WHERE id=%s", (len(seats), movie_id))
    return jsonify(id=booking_id, total_amount=float(total)), 201


@app.post("/cancel-ticket/<int:booking_id>")
@login_required
def cancel_ticket(booking_id):
    with db() as cur:
        cur.execute("SELECT * FROM bookings WHERE id=%s FOR UPDATE", (booking_id,))
        b = cur.fetchone()
        if not b:
            raise ApiError("Booking not found", 404)
        if b["status"] == "CANCELLED":
            raise ApiError("Booking already cancelled")
        cur.execute("UPDATE bookings SET status='CANCELLED' WHERE id=%s", (booking_id,))
        cur.execute("UPDATE movies SET available_seats=available_seats+%s WHERE id=%s", (b["seats"], b["movie_id"]))
    return jsonify(message="Booking cancelled")


@app.get("/bookings")
@login_required
def get_bookings():
    with db() as cur:
        cur.execute("""SELECT b.*, m.title, m.show_time FROM bookings b
                       JOIN movies m ON m.id=b.movie_id ORDER BY b.id DESC""")
        rows = cur.fetchall()
    return jsonify([{**r, "total_amount": float(r["total_amount"]), "booked_at": r["booked_at"].isoformat()} for r in rows])
