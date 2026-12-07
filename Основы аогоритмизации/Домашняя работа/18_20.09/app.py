from flask import Flask, abort, render_template

app = Flask(__name__)
BOOKS = [
    {"id": 1, "title": "Маленький принц", "author": "Антуан де Сент-Экзюпери", "year": 1943,
     "description": "История о дружбе, ответственности и путешествиях."},
    {"id": 2, "title": "Капитанская дочка", "author": "Александр Пушкин", "year": 1836,
     "description": "Историческая повесть о чести и верности."},
]


@app.get("/")
def index():
    return render_template("index.html", books=BOOKS)


@app.get("/book/<int:book_id>")
def book_detail(book_id):
    book = next((book for book in BOOKS if book["id"] == book_id), None)
    if book is None:
        abort(404)
    return render_template("book.html", book=book)


if __name__ == "__main__":
    app.run(port=5010)
