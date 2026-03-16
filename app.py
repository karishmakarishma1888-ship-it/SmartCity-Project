from flask import Flask, render_template, request, redirect, url_for, send_from_directory
import sqlite3
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# Create uploads folder if it doesn't exist
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)


# Create database and table
def init_db():
    conn = sqlite3.connect("complaints.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS complaints (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        problem_type TEXT,
        location TEXT,
        description TEXT,
        photo TEXT,
        status TEXT DEFAULT 'Pending'
    )
    """)

    conn.commit()
    conn.close()

init_db()


# Home page
@app.route("/")
def home():
    return render_template("report.html")


# Submit complaint
@app.route("/submit", methods=["POST"])
def submit():

    problem_type = request.form["problem_type"]
    location = request.form["location"]
    description = request.form["description"]

    photo = request.files["photo"]
    filename = ""

    if photo and photo.filename != "":
        filename = secure_filename(photo.filename)
        photo.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))

    conn = sqlite3.connect("complaints.db")
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO complaints (problem_type, location, description, photo) VALUES (?, ?, ?, ?)",
        (problem_type, location, description, filename)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("admin"))


# Admin panel
@app.route("/admin")
def admin():

    conn = sqlite3.connect("complaints.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM complaints")
    complaints = cursor.fetchall()

    conn.close()

    return render_template("admin.html", complaints=complaints)


# Resolve complaint
@app.route("/resolve/<int:id>")
def resolve(id):

    conn = sqlite3.connect("complaints.db")
    cursor = conn.cursor()

    cursor.execute("UPDATE complaints SET status='Resolved' WHERE id=?", (id,))

    conn.commit()
    conn.close()

    return redirect(url_for("admin"))


# Delete complaint
@app.route("/delete/<int:id>")
def delete(id):

    conn = sqlite3.connect("complaints.db")
    cursor = conn.cursor()

    cursor.execute("DELETE FROM complaints WHERE id=?", (id,))

    conn.commit()
    conn.close()

    return redirect(url_for("admin"))


# Show uploaded images
@app.route("/uploads/<filename>")
def uploaded_file(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)


if __name__ == "__main__":
    app.run(debug=True)