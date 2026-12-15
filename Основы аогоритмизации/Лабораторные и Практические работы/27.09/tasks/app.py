import os
import secrets
import sqlite3
from pathlib import Path
from flask import Flask, request, g, render_template, redirect, url_for, abort
from flask_wtf import CSRFProtect

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY') or secrets.token_hex(32)
CSRFProtect(app)


def database():
    if 'db' not in g:
        g.db = sqlite3.connect(Path(__file__).with_name('tasks.db'))
        g.db.row_factory = sqlite3.Row
        g.db.execute("""CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY, title TEXT NOT NULL, description TEXT NOT NULL,
            done BOOLEAN NOT NULL DEFAULT 0, category TEXT NOT NULL)""")
    return g.db


@app.teardown_appcontext
def close_db(error):
    if 'db' in g:
        g.db.close()


def find(task_id):
    return database().execute('SELECT * FROM tasks WHERE id=?', (task_id,)).fetchone() or abort(404)


@app.get('/')
def index():
    db = database()
    category = request.args.get('category', '')
    order = request.args.get('sort', 'open')
    query = 'SELECT * FROM tasks'
    if category:
        query += ' WHERE category=?'
    query += ' ORDER BY done ' + ('DESC' if order == 'done' else 'ASC') + ', id DESC'
    tasks = db.execute(query, (category,) if category else ()).fetchall()
    categories = [r[0] for r in db.execute('SELECT DISTINCT category FROM tasks ORDER BY category')]
    return render_template('index.html', tasks=tasks, categories=categories, category=category,
                           order=order, completed=sum(t['done'] for t in tasks))


@app.route('/add', methods=['GET', 'POST'])
@app.route('/edit/<int:task_id>', methods=['GET', 'POST'])
def edit(task_id=None):
    task = find(task_id) if task_id else {}
    error = ''
    if request.method == 'POST':
        task = {k: request.form.get(k, '').strip() for k in ('title','description','category')}
        if task['title'] and task['category']:
            db = database()
            if task_id:
                db.execute('UPDATE tasks SET title=:title, description=:description, category=:category WHERE id=:id',
                           dict(task, id=task_id))
            else:
                db.execute('INSERT INTO tasks(title,description,category) VALUES(:title,:description,:category)', task)
            db.commit()
            return redirect(url_for('index'))
        error = 'Укажите название и категорию.'
    return render_template('edit.html', task=task, editing=bool(task_id), error=error)


@app.post('/toggle/<int:task_id>')
def toggle(task_id):
    find(task_id)
    db = database()
    db.execute('UPDATE tasks SET done=NOT done WHERE id=?', (task_id,))
    db.commit()
    return redirect(url_for('index', category=request.args.get('category',''), sort=request.args.get('sort','open')))


@app.post('/delete/<int:task_id>')
def delete(task_id):
    find(task_id)
    db = database()
    db.execute('DELETE FROM tasks WHERE id=?', (task_id,))
    db.commit()
    return redirect(url_for('index'))


if __name__ == '__main__':
    app.run()
