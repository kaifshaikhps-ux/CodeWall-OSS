from flask_wtf.csrf import CSRFProtect
from flask import session
from werkzeug.security import generate_password_hash, check_password_hash
from database import create_user, get_user_by_email
from mysql.connector import IntegrityError
from database import delete_result, clear_history
from flask import send_file
from report import generate_pdf
from flask import send_file
from report import generate_pdf
from flask import (
    Flask, render_template, request,
    redirect, url_for, flash, Response, abort
)
from config import Config, ALLOWED_EXTENSIONS
from database import save_result, get_history, get_result
from similarity import compare_code, highlight_matches
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config.from_object(Config)
csrf = CSRFProtect(app)

print("SECRET_KEY loaded:", bool(app.config.get("SECRET_KEY")), flush=True)


def allowed_file(filename):
    return (
        "." in filename and
        filename.rsplit(".", 1)[1].lower()
        in ALLOWED_EXTENSIONS
    )


@app.route("/")
def index():
    if "user_id" not in session:
        return redirect(url_for("login"))

    history = get_history(session["user_id"])

    return render_template(
        "index.html",
        history=history[:5],
        total=len(history),
        high=sum(r["level"] == "High" for r in history)
    )


@app.route("/compare", methods=["POST"])
def compare():
    file1 = request.files.get("file1")
    file2 = request.files.get("file2")

    if not file1 or not file2:
        flash("Please select both files.")
        return redirect(url_for("index"))

    if not all(allowed_file(f.filename)
               for f in [file1, file2]):
        flash("Unsupported file format.")
        return redirect(url_for("index"))

    try:
        name1 = secure_filename(file1.filename)
        name2 = secure_filename(file2.filename)

        code1 = file1.read().decode("utf-8")
        code2 = file2.read().decode("utf-8")

        result = compare_code(
            code1, code2, name1, name2
        )
        lines1, lines2 = highlight_matches(
            code1, code2, name1, name2
        )

        comparison_id = save_result(
            name1, name2,
            result["jaccard"],
            result["lcs"],
            result["similarity"],
            result["level"],
            session["user_id"]
        )

        return render_template(
            "result.html",
            result=result,
            file1=name1,
            file2=name2,
            comparison_id=comparison_id,
            lines1=lines1,
            lines2=lines2
        )

    except (ValueError, UnicodeError):
        flash("Invalid source code, encoding or token limit exceeded.")
        return redirect(url_for("index"))


@app.route("/history")
def history():
    if "user_id" not in session:
        return redirect(url_for("login"))

    return render_template(
        "history.html",
        history=get_history(session["user_id"])
    )


@app.route("/download/<int:comparison_id>")
def download(comparison_id):

    result = get_result(comparison_id, session["user_id"])

    if not result:
        abort(404)

    pdf = generate_pdf(result)

    return send_file(
        pdf,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f"CodeWall_Report_{comparison_id}.pdf"
    )
@app.route("/delete/<int:comparison_id>", methods=["POST"])
def delete(comparison_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    delete_result(comparison_id, session["user_id"])
    flash("Comparison deleted successfully.")
    return redirect(url_for("history"))


@app.route("/clear-history", methods=["POST"])
def clear():
    if "user_id" not in session:
        return redirect(url_for("login"))

    clear_history(session["user_id"])
    flash("Comparison history cleared successfully.")
    return redirect(url_for("history"))

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"].strip()
        email = request.form["email"].strip().lower()
        password = request.form["password"]

        if not username or not email:
            flash("Please fill in all fields.")
            return redirect(url_for("register"))

        if len(password) < 8:
            flash("Password must contain at least 8 characters.")
            return redirect(url_for("register"))

        if get_user_by_email(email):
            flash("Email already registered.")
            return redirect(url_for("register"))

        password_hash = generate_password_hash(password)

        try:
            create_user(username, email, password_hash)
        except IntegrityError:
            flash("Unable to register. Email may already exist.")
            return redirect(url_for("register"))

        flash("Account created successfully.")
        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        password = request.form["password"]

        user = get_user_by_email(email)

        if user and check_password_hash(
            user["password_hash"], password
        ):
            session.clear()
            session["user_id"] = user["id"]
            session["username"] = user["username"]

            flash("Login successful.")
            return redirect(url_for("index"))

        flash("Invalid email or password.")

    return render_template("login.html")


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("Logged out successfully.")
    return redirect(url_for("login"))

@app.before_request
def require_login():

    public_routes = ["login", "register", "static"]

    if request.endpoint is None:
        return

    if request.endpoint not in public_routes:
        if "user_id" not in session:
            return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=False)




