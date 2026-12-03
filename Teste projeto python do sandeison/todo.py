import json
from pathlib import Path
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)


class TodoApp:
    def __init__(self):
        self.save_path = Path(__file__).resolve().with_name("dados.json")
        self.tasks = self.load_tasks()

    def load_tasks(self):
        if not self.save_path.exists():
            return []

        try:
            with self.save_path.open("r", encoding="utf-8") as file:
                tasks = json.load(file)
            if isinstance(tasks, list):
                return tasks
            print("Saved task data is invalid. Starting with an empty task list.")
        except (json.JSONDecodeError, OSError) as error:
            print(f"Could not load saved tasks: {error}")
        return []

    def save_tasks(self):
        try:
            with self.save_path.open("w", encoding="utf-8") as file:
                json.dump(self.tasks, file, ensure_ascii=False, indent=4)
        except OSError as error:
            print(f"Could not save tasks: {error}")

    def add_task(self, task):
        self.tasks.append({"task": task, "completed": False})
        self.save_tasks()
        print(f"Task '{task}' added!")

    def remove_task(self, task_index):
        try:
            task = self.tasks.pop(task_index)
            self.save_tasks()
            print(f"Task '{task['task']}' removed!")
        except IndexError:
            print("Invalid task index.")

    def mark_completed(self, task_index):
        try:
            self.tasks[task_index]["completed"] = True
            self.save_tasks()
            print(f"Task '{self.tasks[task_index]['task']}' marked as completed!")
        except IndexError:
            print("Invalid task index.")


todo_app = TodoApp()


@app.route("/")
def index():
    return render_template("index.html", tasks=todo_app.tasks)


@app.route("/add", methods=["POST"])
def add():
    task_text = request.form.get("task", "").strip()
    if task_text:
        todo_app.add_task(task_text)
    return redirect(url_for("index"))


@app.route("/complete/<int:task_index>", methods=["POST"])
def complete(task_index):
    todo_app.mark_completed(task_index)
    return redirect(url_for("index"))


@app.route("/remove/<int:task_index>", methods=["POST"])
def remove(task_index):
    todo_app.remove_task(task_index)
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)