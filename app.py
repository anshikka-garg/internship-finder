from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "secret123"

def get_db():
    return sqlite3.connect("database.db")


# ---------------- LOGIN ----------------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]

        db = get_db()
        user = db.execute(
            "SELECT id, role FROM users WHERE username=?",
            (username,)
        ).fetchone()

        if not user:
            db.execute(
                "INSERT INTO users (username, role) VALUES (?,?)",
                (username, "user")
            )
            db.commit()
            user = db.execute(
                "SELECT id, role FROM users WHERE username=?",
                (username,)
            ).fetchone()

        db.close()

        session["user_id"] = user[0]
        session["role"] = user[1]
        return redirect("/dashboard")

    return render_template("login.html")


# ---------------- DASHBOARD ----------------
@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect("/")

    db = get_db()

    internships = db.execute("""
        SELECT i.id, i.title, i.description,
        (SELECT status FROM applications 
         WHERE internship_id=i.id AND user_id=?) 
        FROM internships i
    """, (session["user_id"],)).fetchall()

    db.close()

    return render_template(
        "dashboard.html",
        internships=internships,
        role=session["role"]
    )


def add_notification(user_id, message):
    db = get_db()
    db.execute(
        "INSERT INTO notifications (user_id, message) VALUES (?,?)",
        (user_id, message)
    )
    db.commit()
    db.close()


# ---------------- APPLY ----------------
@app.route("/apply/<int:internship_id>")
def apply(internship_id):
    db = get_db()

    already = db.execute("""
        SELECT id FROM applications 
        WHERE internship_id=? AND user_id=?
    """, (internship_id, session["user_id"])).fetchone()

    if not already:
        db.execute("""
            INSERT INTO applications (user_id, internship_id)
            VALUES (?,?)
        """, (session["user_id"], internship_id))
        db.commit()

    db.close()
    return redirect("/dashboard")


# ---------------- USER APPLICATIONS ----------------
@app.route("/my-applications")
def my_applications():
    db = get_db()
    apps = db.execute("""
        SELECT internships.title, applications.status
        FROM applications
        JOIN internships ON internships.id = applications.internship_id
        WHERE applications.user_id=?
    """, (session["user_id"],)).fetchall()
    db.close()

    return render_template("applications.html", apps=apps)


# ---------------- ADMIN PANEL ----------------
@app.route("/admin-applications")
def admin_applications():
    if session.get("role") != "admin":
        return redirect("/dashboard")

    db = get_db()
    apps = db.execute("""
        SELECT applications.id, users.username,
               internships.title, applications.status
        FROM applications
        JOIN users ON users.id = applications.user_id
        JOIN internships ON internships.id = applications.internship_id
    """).fetchall()
    db.close()

    return render_template("admin_applications.html", apps=apps)


@app.route("/update-status", methods=["POST"])
def update_status():
    if session.get("role") != "admin":
        return redirect("/dashboard")

    app_id = request.form["app_id"]
    status = request.form["status"]

    db = get_db()

    # update status
    db.execute(
        "UPDATE applications SET status=? WHERE id=?",
        (status, app_id)
    )

    # get user_id + internship title
    user_id, title = db.execute("""
        SELECT applications.user_id, internships.title
        FROM applications
        JOIN internships ON internships.id = applications.internship_id
        WHERE applications.id=?
    """, (app_id,)).fetchone()

    # add notification
    message = f"Your application for '{title}' is now {status}"
    db.execute(
        "INSERT INTO notifications (user_id, message) VALUES (?,?)",
        (user_id, message)
    )

    db.commit()
    db.close()

    return redirect("/admin-applications")

@app.route("/notifications")
def notifications():
    if "user_id" not in session:
        return redirect("/")

    db = get_db()
    notes = db.execute("""
        SELECT id, message, is_read
        FROM notifications
        WHERE user_id=?
        ORDER BY id DESC
    """, (session["user_id"],)).fetchall()

    db.execute(
        "UPDATE notifications SET is_read=1 WHERE user_id=?",
        (session["user_id"],)
    )

    db.commit()
    db.close()

    return render_template("notifications.html", notes=notes)



# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)
