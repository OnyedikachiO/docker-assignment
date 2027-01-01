"""A small to-do app. Tasks are saved in Redis, so they outlive the app."""
import os
import uuid

import redis
from flask import Flask, redirect, render_template_string, request, url_for

app = Flask(__name__)

# REDIS_HOST is "localhost" on a laptop. In Compose, set it to the Redis service name.
db = redis.Redis(
    host=os.environ.get("REDIS_HOST", "localhost"),
    port=int(os.environ.get("REDIS_PORT", "6379")),
    decode_responses=True,
)

PAGE = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>To-Do</title>
  <style>
    :root { --bg:#0e0f13; --card:#171920; --line:#262933; --text:#f3f1ec; --muted:#8d909c; --accent:#f2b35b; }
    * { box-sizing: border-box; }
    body { margin:0; min-height:100vh; padding:48px 16px; color:var(--text);
           font-family: Inter, ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif;
           background: radial-gradient(900px 420px at 50% -10%, #2a2118 0%, var(--bg) 60%) fixed var(--bg); }
    main { max-width:440px; margin:0 auto; }
    h1 { font-size:38px; letter-spacing:-.03em; margin:0; }
    .sub { color:var(--muted); margin:6px 0 24px; }
    .bar { height:4px; background:var(--line); border-radius:9px; overflow:hidden; margin-bottom:24px; }
    .bar i { display:block; height:100%; background:var(--accent); transition:width .4s ease; }
    form { margin:0; }
    .add { display:flex; gap:8px; padding:6px; background:var(--card); border:1px solid var(--line); border-radius:16px; }
    .add:focus-within { border-color:var(--accent); }
    input { flex:1; min-width:0; background:none; border:0; outline:0; color:var(--text); font:inherit; padding:0 12px; }
    button { font:inherit; cursor:pointer; border:0; }
    .add button { background:var(--accent); color:#1b1206; font-weight:600; padding:12px 20px; border-radius:11px; }
    ul { list-style:none; padding:0; margin:20px 0 0; display:grid; gap:8px; }
    li { display:flex; align-items:center; gap:14px; padding:14px 16px; background:var(--card);
         border:1px solid var(--line); border-radius:14px; }
    li span { flex:1; overflow-wrap:anywhere; }
    .check { width:24px; height:24px; border-radius:50%; border:1.5px solid var(--muted); background:none;
             color:#1b1206; font-size:14px; line-height:1; padding:0; flex:none; }
    .done .check { background:var(--accent); border-color:var(--accent); }
    .done span { color:var(--muted); text-decoration:line-through; }
    .remove { background:none; color:var(--muted); font-size:20px; padding:0 4px; }
    .remove:hover { color:#ff8a80; }
    button:focus-visible { outline:2px solid var(--accent); outline-offset:2px; }
    .empty { justify-content:center; color:var(--muted); border-style:dashed; background:none; }
  </style>
</head>
<body>
<main>
  {% set done = tasks | selectattr('done', 'equalto', '1') | list | length %}
  <h1>Today</h1>
  <p class="sub">{{ done }} of {{ tasks | length }} done</p>
  <div class="bar"><i style="width: {{ (100 * done / tasks|length) if tasks else 0 }}%"></i></div>
  <form class="add" method="post" action="{{ url_for('add') }}">
    <input name="text" placeholder="What needs doing?" aria-label="New task" maxlength="200" required>
    <button>Add</button>
  </form>
  <ul>
  {% for task in tasks %}
    <li class="{{ 'done' if task.done == '1' }}">
      <form method="post" action="{{ url_for('toggle', task_id=task.id) }}">
        <button class="check" aria-label="Toggle done">{{ '✓' if task.done == '1' }}</button>
      </form>
      <span>{{ task.text }}</span>
      <form method="post" action="{{ url_for('delete', task_id=task.id) }}">
        <button class="remove" aria-label="Delete">×</button>
      </form>
    </li>
  {% else %}
    <li class="empty">Nothing yet. Add your first task.</li>
  {% endfor %}
  </ul>
</main>
</body>
</html>
"""


@app.get("/")
def home():
    tasks = [{"id": i, **db.hgetall(f"task:{i}")} for i in db.lrange("tasks", 0, -1)]
    return render_template_string(PAGE, tasks=tasks)


@app.post("/add")
def add():
    text = request.form.get("text", "").strip()[:200]
    if text:
        task_id = uuid.uuid4().hex
        db.hset(f"task:{task_id}", mapping={"text": text, "done": "0"})
        db.rpush("tasks", task_id)
    return redirect(url_for("home"))


@app.post("/toggle/<task_id>")
def toggle(task_id):
    key = f"task:{task_id}"
    if db.exists(key):
        db.hset(key, "done", "0" if db.hget(key, "done") == "1" else "1")
    return redirect(url_for("home"))


@app.post("/delete/<task_id>")
def delete(task_id):
    db.lrem("tasks", 0, task_id)
    db.delete(f"task:{task_id}")
    return redirect(url_for("home"))


if __name__ == "__main__":
    # 0.0.0.0 lets the app be reached from outside its container.
    app.run(host="0.0.0.0", port=5000)
