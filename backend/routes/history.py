from ..api_common import *


@main_bp.post("/api/history/save")
def api_history_save():
    if "user" not in session:
        return jsonify({"ok": False, "error": "auth_required"}), 401
    data = request.get_json(force=True, silent=True) or {}
    funcs = data.get("functions", [])
    u = session["user"]["name"]
    conn = get_db_connection()
    conn.execute(
        "REPLACE INTO history (username, functions) VALUES (?, ?)",
        (u, json.dumps(funcs)),
    )
    conn.commit()
    conn.close()
    return jsonify({"ok": True})


@main_bp.get("/api/history/load")
def api_history_load():
    if "user" not in session:
        return jsonify({"ok": False, "error": "auth_required"}), 401
    u = session["user"]["name"]
    conn = get_db_connection()
    row = conn.execute(
        "SELECT functions FROM history WHERE username = ?", (u,)
    ).fetchone()
    conn.close()
    funcs = json.loads(row["functions"]) if row else []
    return jsonify({"ok": True, "functions": funcs})


@main_bp.get("/")
def index():
    return render_template("index.html")
