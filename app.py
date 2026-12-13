from flask import Flask, render_template, request, redirect
import mysql.connector
import config
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)

# Database connection
db = mysql.connector.connect(
    host=config.DB_HOST,
    user=config.DB_USER,
    password=config.DB_PASSWORD,
    database=config.DB_NAME
)

# Home Page
@app.route("/")
def home():
    return render_template("index.html")

# About Page
@app.route("/about")
def about():
    return render_template("about.html")

# Projects Page
@app.route("/projects")
def projects():
    cursor = db.cursor()
    cursor.execute("SELECT * FROM projects")
    project_list = cursor.fetchall()
    return render_template("projects.html", projects=project_list)
@app.route("/contact", methods=["GET","POST"])
def contact():

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        message = request.form["message"]

        cursor = db.cursor()

        query = "INSERT INTO contacts (name,email,message) VALUES (%s,%s,%s)"
        cursor.execute(query,(name,email,message))

        db.commit()

        return render_template("contact.html", success=True)

    return render_template("contact.html")


# Admin Login
@app.route("/admin", methods=["GET","POST"])
def admin():

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        cursor = db.cursor()
        query = "SELECT * FROM admin WHERE username=%s AND password=%s"
        cursor.execute(query,(username,password))

        user = cursor.fetchone()

        if user:
            return redirect("/dashboard")
        else:
            return "Invalid Login"

    return render_template("admin.html")


# Dashboard
@app.route("/dashboard")
def dashboard():

    cursor = db.cursor()
    cursor.execute("SELECT * FROM projects")

    projects = cursor.fetchall()

    return render_template("dashboard.html", projects=projects)
# Add Project
@app.route("/add_project", methods=["POST"])
def add_project():

    title = request.form["title"]
    description = request.form["description"]

    cursor = db.cursor()

    query = "INSERT INTO projects (title, description) VALUES (%s,%s)"
    cursor.execute(query,(title,description))

    db.commit()

    return redirect("/dashboard")


# Delete Project
@app.route("/delete_project/<int:id>")
def delete_project(id):

    cursor = db.cursor()

    query = "DELETE FROM projects WHERE id=%s"
    cursor.execute(query,(id,))

    db.commit()

    return redirect("/dashboard")
@app.route("/messages")
def messages():

    cursor = db.cursor()
    cursor.execute("SELECT * FROM contacts")

    messages = cursor.fetchall()

    return render_template("messages.html", messages=messages)
UPLOAD_FOLDER = "static/images"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
#----MODIFY PROFILE PHOTO---#

@app.route("/upload_profile", methods=["POST"])
def upload_profile():

    file = request.files["profile"]

    if file:
        filename = secure_filename("profile.jpg")
        filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)

        file.save(filepath)

    return redirect("/dashboard")
@app.route("/delete_profile")
def delete_profile():

    filepath = "static/images/profile.jpg"

    if os.path.exists(filepath):
        os.remove(filepath)

    return redirect("/dashboard")

# Start Server
if __name__ == "__main__":
    app.run(debug=True)