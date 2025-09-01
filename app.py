
from __future__ import annotations

from flask import Flask, jsonify, request, render_template, redirect, url_for, abort
from flask_wtf import FlaskForm
from wtforms import StringField, IntegerField, BooleanField, SubmitField
from wtforms.validators import DataRequired, Optional, NumberRange
from typing import Dict, Any
from storage import Storage

app = Flask(__name__)
app.config["SECRET_KEY"] = "change-me-in-production"

# Single JSON-backed storage (no SQL)
storage = Storage(path="data.json")

# -------------------- Forms (WTForms) --------------------
class BookForm(FlaskForm):
    title = StringField("Tytuł", validators=[DataRequired()])
    author = StringField("Autor", validators=[DataRequired()])
    year = IntegerField("Rok wydania", validators=[Optional(), NumberRange(min=0, max=9999)])
    read = BooleanField("Przeczytana?")
    submit = SubmitField("Zapisz")

# -------------------- HTML Views --------------------
@app.route("/", methods=["GET", "POST"])
def index():
    form = BookForm()
    if form.validate_on_submit():
        payload = {
            "title": form.title.data,
            "author": form.author.data,
            "year": form.year.data,
            "read": bool(form.read.data),
        }
        storage.create_book(payload)
        return redirect(url_for("index"))
    books = storage.list_books()
    return render_template("list.html", form=form, books=books)

@app.route("/edit/<int:book_id>/", methods=["GET", "POST"])
def edit(book_id: int):
    book = storage.get_book(book_id)
    if not book:
        abort(404, description="Book not found")
    form = BookForm(data=book)
    if form.validate_on_submit():
        payload = {
            "title": form.title.data,
            "author": form.author.data,
            "year": form.year.data,
            "read": bool(form.read.data),
        }
        storage.update_book(book_id, payload)
        return redirect(url_for("index"))
    return render_template("edit.html", form=form, book_id=book_id)

@app.route("/delete/<int:book_id>/", methods=["POST"])
def delete(book_id: int):
    if not storage.delete_book(book_id):
        abort(404, description="Book not found")
    return redirect(url_for("index"))

# -------------------- REST API --------------------
@app.get("/api/books")
def api_list_books():
    return jsonify(storage.list_books())

@app.post("/api/books")
def api_create_book():
    data: Dict[str, Any] = request.get_json(force=True, silent=True) or {}
    # Basic validation (server-side) to mirror WTForms
    if not data.get("title") or not data.get("author"):
        return jsonify({"error": "Fields 'title' and 'author' are required."}), 400
    if "year" in data and data["year"] not in (None, ""):
        try:
            year_val = int(data["year"])
            if year_val < 0 or year_val > 9999:
                raise ValueError
            data["year"] = year_val
        except Exception:
            return jsonify({"error": "Field 'year' must be an integer in range 0..9999."}), 400
    data["read"] = bool(data.get("read", False))
    created = storage.create_book(data)
    return jsonify(created), 201

@app.get("/api/books/<int:book_id>")
def api_get_book(book_id: int):
    book = storage.get_book(book_id)
    if not book:
        abort(404, description="Book not found")
    return jsonify(book)

@app.put("/api/books/<int:book_id>")
def api_update_book(book_id: int):
    data: Dict[str, Any] = request.get_json(force=True, silent=True) or {}
    book = storage.get_book(book_id)
    if not book:
        abort(404, description="Book not found")

    # Apply updates with validation
    title = data.get("title", book["title"])
    author = data.get("author", book["author"])
    year = data.get("year", book.get("year"))
    read = data.get("read", book.get("read", False))

    if not title or not author:
        return jsonify({"error": "Fields 'title' and 'author' are required."}), 400
    if year not in (None, ""):
        try:
            year_val = int(year)
            if year_val < 0 or year_val > 9999:
                raise ValueError
            year = year_val
        except Exception:
            return jsonify({"error": "Field 'year' must be an integer in range 0..9999."}), 400

    updated = storage.update_book(book_id, {
        "title": title,
        "author": author,
        "year": year,
        "read": bool(read),
    })
    return jsonify(updated)

@app.delete("/api/books/<int:book_id>")
def api_delete_book(book_id: int):
    ok = storage.delete_book(book_id)
    if not ok:
        abort(404, description="Book not found")
    return "", 204

# -------------------- Error handlers --------------------
@app.errorhandler(404)
def not_found(err):
    return jsonify({"error": str(err)}), 404 if request.path.startswith("/api/") else (str(err), 404)

@app.errorhandler(400)
def bad_request(err):
    return jsonify({"error": str(err)}), 400 if request.path.startswith("/api/") else (str(err), 400)

if __name__ == "__main__":
    app.run(debug=True)
