import os
import re
from datetime import datetime, timedelta, timezone
from functools import wraps

import certifi
from dotenv import load_dotenv
from flask import Flask, jsonify, request, session
from mongoengine import (
    BooleanField, DateTimeField, Document, IntField, NotUniqueError,
    StringField, connect, disconnect
)
from pymongo.errors import OperationFailure, ServerSelectionTimeoutError

load_dotenv()
MONGO_URL = os.getenv("MONGO_URL", "mongodb+srv://narigejuhi01_db_user:Juhi123@cluster0.lyaqc0y.mongodb.net//").strip()
if not MONGO_URL:
    raise SystemExit("MONGO_URL is missing. Copy .env.example to .env and add your MongoDB Atlas connection string.")

try:
    connect(
        host=MONGO_URL,
        tlsCAFile=certifi.where(),
        serverSelectionTimeoutMS=10000,
        connectTimeoutMS=10000,
        alias="default",
    )
except Exception as exc:
    raise SystemExit(f"MongoDB connection could not be configured: {exc}") from exc

LOAN_DAYS = int(os.getenv("LOAN_DAYS", "7"))
FINE_PER_DAY = int(os.getenv("FINE_PER_DAY", "5"))

app = Flask(__name__, static_folder="static", static_url_path="/static")
app.secret_key = os.getenv("SECRET_KEY") or os.urandom(32)
app.config.update(
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SECURE=os.getenv("COOKIE_SECURE", "0") == "1",
)
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")


class BookDB(Document):
    id = IntField(primary_key=True)
    title = StringField(required=True)
    author = StringField(required=True)
    category = StringField(default="General")
    borrower = StringField(null=True)
    is_issued = BooleanField(default=False)
    issued_date = DateTimeField(null=True)
    due_date = DateTimeField(null=True)
    is_deleted = BooleanField(default=False)
    deleted_date = DateTimeField(null=True)
    meta = {"collection": "books", "strict": False}


class HistoryDB(Document):
    book_id = IntField(required=True)
    title = StringField()
    borrower = StringField()
    action = StringField()
    penalty = IntField(default=0)
    date = DateTimeField()
    meta = {"collection": "history", "ordering": ["-date"]}


class ApiError(Exception):
    def __init__(self, message, code=400):
        self.message, self.code = message, code


@app.errorhandler(ApiError)
def api_error(error):
    return jsonify(error=error.message), error.code


@app.errorhandler(OperationFailure)
def mongo_auth_error(error):
    app.logger.exception("MongoDB operation failed")
    return jsonify(error="MongoDB Atlas authentication failed. Check the database username/password in your .env file and URL-encode special password characters."), 503


@app.errorhandler(ServerSelectionTimeoutError)
def mongo_connection_error(error):
    app.logger.exception("MongoDB server unavailable")
    return jsonify(error="Cannot reach MongoDB Atlas. Check your internet connection, Atlas Network Access IP allowlist, cluster status and MONGO_URL."), 503


def now():
    return datetime.now(timezone.utc)


def iso(value):
    if not value:
        return None
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def overdue(book):
    if not book.is_issued or not book.due_date:
        return 0
    due = book.due_date.date()
    return max((now().date() - due).days, 0)


def to_json(book):
    late_days = overdue(book)
    return {
        "id": book.id, "title": book.title, "author": book.author,
        "category": book.category or "General", "borrower": book.borrower,
        "is_issued": bool(book.is_issued), "is_deleted": bool(book.is_deleted),
        "due_date": iso(book.due_date), "days_overdue": late_days,
        "penalty": late_days * FINE_PER_DAY,
    }


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user" not in session:
            raise ApiError("Your session has expired. Please log in again.", 401)
        return view(*args, **kwargs)
    return wrapped


def body():
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


def clean_text(data, key, default=""):
    return str(data.get(key) or default).strip()[:150]


def find_book(book_id, deleted=False):
    book = BookDB.objects(id=book_id, is_deleted=deleted).first()
    if not book:
        raise ApiError("Book not found.", 404)
    return book


def book_fields():
    data = body()
    fields = {
        "title": clean_text(data, "title"),
        "author": clean_text(data, "author"),
        "category": clean_text(data, "category", "General") or "General",
    }
    if not fields["title"] or not fields["author"]:
        raise ApiError("Please enter both the book title and author.")
    return fields


def next_book_id():
    # Atomic counter prevents duplicate IDs when multiple librarians add books.
    counter = BookDB._get_db().counters.find_one_and_update(
        {"_id": "books"},
        {"$inc": {"value": 1}},
        upsert=True,
        return_document=True,
    )
    candidate = int(counter["value"])
    # Keep compatibility with records that may have been added before counters existed.
    highest = BookDB.objects.order_by("-id").only("id").first()
    if highest and candidate <= highest.id:
        candidate = highest.id + 1
        BookDB._get_db().counters.update_one(
            {"_id": "books"}, {"$max": {"value": candidate}}, upsert=True
        )
    return candidate


@app.get("/")
def home():
    return app.send_static_file("index.html")


@app.get("/health")
def health():
    BookDB._get_db().command("ping")
    return jsonify(status="ok", database="connected")


@app.post("/auth/login")
def login():
    data = body()
    if data.get("username") != ADMIN_USERNAME or data.get("password") != ADMIN_PASSWORD:
        raise ApiError("Incorrect username or password.", 401)
    session.clear()
    session["user"] = ADMIN_USERNAME
    return jsonify(username=ADMIN_USERNAME)


@app.get("/auth/me")
@login_required
def me():
    return jsonify(username=session["user"])


@app.post("/auth/logout")
def logout():
    session.clear()
    return jsonify(message="Signed out")


@app.get("/stats")
@login_required
def stats():
    active = BookDB.objects(is_deleted=False)
    total = active.count()
    available = active.filter(is_issued=False).count()
    issued = active.filter(is_issued=True).count()
    overdue_books = [book for book in active.filter(is_issued=True) if overdue(book) > 0]
    fine_total = sum(overdue(book) * FINE_PER_DAY for book in overdue_books)
    recent = HistoryDB.objects.order_by("-date")[:5]
    return jsonify(
        total=total, available=available, issued=issued,
        overdue=len(overdue_books), fines=fine_total,
        recent=[{
            "title": h.title, "borrower": h.borrower, "action": h.action,
            "penalty": h.penalty, "date": iso(h.date)
        } for h in recent],
    )


@app.get("/books")
@login_required
def list_books():
    deleted = request.args.get("deleted") == "1"
    query = BookDB.objects(is_deleted=deleted)
    term = request.args.get("q", "").strip()
    if term:
        regex = re.compile(re.escape(term), re.IGNORECASE)
        query = query.filter(__raw__={"$or": [{"title": regex}, {"author": regex}, {"category": regex}]})
    return jsonify([to_json(book) for book in query.order_by("id")])


@app.post("/books")
@login_required
def add_book():
    fields = book_fields()
    for _ in range(5):
        try:
            book = BookDB(id=next_book_id(), **fields).save(force_insert=True)
            return jsonify(to_json(book)), 201
        except NotUniqueError:
            continue
    raise ApiError("Could not create a unique book ID. Please try again.", 409)


@app.put("/books/<int:book_id>")
@login_required
def update_book(book_id):
    book = find_book(book_id)
    book.update(**book_fields())
    return jsonify(message="Book details updated successfully.")


@app.delete("/books/<int:book_id>")
@login_required
def delete_book(book_id):
    find_book(book_id)
    if not BookDB.objects(id=book_id, is_issued=False).update_one(
        set__is_deleted=True, set__deleted_date=now()
    ):
        raise ApiError("This book is currently issued. Return it before deleting.")
    return jsonify(message="Book moved to Recently deleted.")


@app.post("/restore-book/<int:book_id>")
@login_required
def restore_book(book_id):
    find_book(book_id, deleted=True).update(set__is_deleted=False, set__deleted_date=None)
    return jsonify(message="Book restored to the collection.")


@app.post("/issue-book/<int:book_id>")
@login_required
def issue_book(book_id):
    borrower = clean_text(body(), "borrower")
    if not borrower:
        raise ApiError("Please enter the borrower's name.")
    book = find_book(book_id)
    started = now()
    updated = BookDB.objects(id=book_id, is_deleted=False, is_issued=False).update_one(
        set__is_issued=True, set__borrower=borrower, set__issued_date=started,
        set__due_date=started + timedelta(days=LOAN_DAYS),
    )
    if not updated:
        raise ApiError("This book is no longer available.", 409)
    HistoryDB(book_id=book_id, title=book.title, borrower=borrower,
              action="Issued", date=started).save()
    return jsonify(message=f'"{book.title}" issued successfully.')


@app.post("/return-book/<int:book_id>")
@login_required
def return_book(book_id):
    book = find_book(book_id)
    fine = overdue(book) * FINE_PER_DAY
    updated = BookDB.objects(id=book_id, is_issued=True).update_one(
        set__is_issued=False, set__borrower=None, set__issued_date=None, set__due_date=None
    )
    if not updated:
        raise ApiError("This book is not currently issued.")
    HistoryDB(book_id=book_id, title=book.title, borrower=book.borrower,
              action="Returned", penalty=fine, date=now()).save()
    return jsonify(message="Book returned successfully.", penalty=fine)


@app.get("/history")
@login_required
def history():
    return jsonify([{
        "title": h.title, "borrower": h.borrower, "action": h.action,
        "penalty": h.penalty, "date": iso(h.date)
    } for h in HistoryDB.objects[:200]])


if __name__ == "__main__":
    print("Granthalaya is starting at http://127.0.0.1:5000")
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", "5000")), debug=False)
