from ..api_common import *


@main_bp.route("/api/auth/register", methods=["POST"])
def register():
    data = request.get_json()
    u, p = data.get("username", ""), data.get("password", "")
    sq, sa = data.get("security_question", ""), data.get("security_answer", "")
    if not re.match(r"^[a-zA-Z0-9_]{4,20}$", u):
        return (
            jsonify(
                {"ok": False, "error": "Username: 4-20 chars (letters, numbers, _)"}
            ),
            400,
        )
    if not re.match(
        r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{8,}$", p
    ):
        return (
            jsonify(
                {"ok": False, "error": "Password: ≥8 chars, upper, lower, num, special"}
            ),
            400,
        )
    if not sq or not sa:
        return (
            jsonify({"ok": False, "error": "Security question and answer required"}),
            400,
        )
    conn = get_db_connection()
    if conn.execute("SELECT * FROM users WHERE username = ?", (u,)).fetchone():
        conn.close()
        return jsonify({"ok": False, "error": "User already exists"}), 400
    conn.execute(
        "INSERT INTO users (username, password, security_question, security_answer) VALUES (?, ?, ?, ?)",
        (u, generate_password_hash(p), sq, generate_password_hash(sa.lower())),
    )
    conn.commit()
    conn.close()
    return jsonify({"ok": True})


@main_bp.route("/api/auth/login", methods=["POST"])
def login():
    data = request.get_json()
    u = data.get("username", "")
    p = data.get("password", "")

    conn = get_db_connection()
    user = conn.execute("SELECT * FROM users WHERE username = ?", (u,)).fetchone()
    conn.close()

    if not user:
        return (
            jsonify(
                {"ok": False, "error": "User does not exist. Please register first."}
            ),
            404,
        )

    if not check_password_hash(user["password"], p):
        return (
            jsonify({"ok": False, "error": "Incorrect password. Please try again."}),
            401,
        )

    session["user"] = {"name": u}
    return jsonify({"ok": True})


@main_bp.route("/api/auth/get_question", methods=["POST"])
def get_question():
    u = request.get_json().get("username", "")
    conn = get_db_connection()
    user = conn.execute(
        "SELECT security_question FROM users WHERE username = ?", (u,)
    ).fetchone()
    conn.close()
    if not user:
        return jsonify({"ok": False, "error": "User not found"}), 404
    return jsonify({"ok": True, "question": user["security_question"]})


@main_bp.route("/api/auth/reset_password", methods=["POST"])
def reset_password():
    data = request.get_json()
    u, sa, np = (
        data.get("username", ""),
        data.get("security_answer", ""),
        data.get("new_password", ""),
    )
    if not re.match(
        r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{8,}$", np
    ):
        return jsonify({"ok": False, "error": "New password format invalid"}), 400
    conn = get_db_connection()
    user = conn.execute("SELECT * FROM users WHERE username = ?", (u,)).fetchone()
    if not user or not check_password_hash(user["security_answer"], sa.lower()):
        conn.close()
        return (
            jsonify({"ok": False, "error": "Invalid username or security answer"}),
            401,
        )
    conn.execute(
        "UPDATE users SET password = ? WHERE username = ?",
        (generate_password_hash(np), u),
    )
    conn.commit()
    conn.close()
    return jsonify({"ok": True})


@main_bp.route("/login")
def login_page():
    return render_template("login.html")


@main_bp.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/")
