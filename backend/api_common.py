from flask import (
    Blueprint,
    render_template,
    request,
    jsonify,
    session,
    redirect,
    url_for,
)
from werkzeug.security import generate_password_hash, check_password_hash
import json
import os
import re
from sympy import symbols, lambdify, latex as sympy_latex, E
from sympy import solve, I, reduce_inequalities
import numpy as np
import time
import sqlite3
from openai import OpenAI
from functools import lru_cache
from sympy.integrals.manualintegrate import integral_steps, manualintegrate
from sympy import Integral


def latex(expr, **kwargs):
    kwargs.setdefault("root_notation", True)
    kwargs.setdefault("mul_symbol", "dot")
    res = sympy_latex(expr, **kwargs)
    import re

    pattern = (
        r"(\\left\([^)]+\\right\)|[a-zA-Z_]\w*|\([^)]+\))\^\{\\frac\{(\d+)\}\{(\d+)\}\}"
    )
    res = re.sub(pattern, r"\\sqrt[\3]{\1^{\2}}", res)
    res = res.replace(r"\sqrt[2]{", r"\sqrt{")
    res = re.sub(r"\\sqrt\[(\d+)\]\{([^}]+)\^\{1\}\}", r"\\sqrt[\1]{\2}", res)
    res = re.sub(r"\\sqrt\{([^}]+)\^\{1\}\}", r"\\sqrt{\1}", res)
    return res


from .math_parser import (
    safe_parse,
    discover_params,
    _is_valid_symbol_name,
    x,
    y,
    _wrap_matrices,
)
from .numeric_core import (
    _safe_eval_on_grid,
    _find_roots_bisection,
    _dedupe_points,
    _classify_extrema,
    _trapz_integral,
)
from .utils import to_json_safe, to_float

try:
    import scipy.special

    _PLOT_MODULES = ["numpy", "scipy"]
except ImportError:
    _PLOT_MODULES = ["numpy"]
_MATH_CACHE = {}

main_bp = Blueprint("main", __name__)

from dotenv import load_dotenv

load_dotenv()

DB_PATH = "database.db"
API_KEY = os.getenv("API_KEY")
DESMOS_API_KEY = os.getenv("DESMOS_API_KEY")
FLASK_SECRET_KEY = os.getenv("FLASK_SECRET_KEY", "interactive_plotter_secret_key")
LLM_MODEL = os.getenv("LLM_MODEL", "glm-4.6v-flash")


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()
    c = conn.cursor()
    try:
        c.execute("SELECT security_question FROM users LIMIT 1")
    except sqlite3.OperationalError:
        c.execute("DROP TABLE IF EXISTS users")

    c.execute(
        """CREATE TABLE IF NOT EXISTS users (username TEXT PRIMARY KEY, password TEXT, security_question TEXT, security_answer TEXT)"""
    )
    c.execute(
        """CREATE TABLE IF NOT EXISTS history (username TEXT PRIMARY KEY, functions TEXT)"""
    )
    conn.commit()
    conn.close()


init_db()


def expand_shortcuts(expr_str):
    import re

    expr_str = str(expr_str).strip()
    parts = expr_str.split()
    if len(parts) > 1:
        cmd = parts[0].lower()
        if cmd in ["int", "integrate"]:
            if len(parts) >= 5 and re.match(r"^[a-zA-Z]$", parts[-3]):
                return f"integrate({' '.join(parts[1:-3])}, ({parts[-3]}, {parts[-2]}, {parts[-1]}))"
            elif len(parts) >= 4 and not re.match(r"^[a-zA-Z]$", parts[-2]):
                return (
                    f"integrate({' '.join(parts[1:-2])}, (x, {parts[-2]}, {parts[-1]}))"
                )
            elif len(parts) >= 3 and re.match(r"^[a-zA-Z]$", parts[-1]):
                return f"integrate({' '.join(parts[1:-1])}, {parts[-1]})"
            elif "integrate(" not in expr_str:
                return f"integrate({' '.join(parts[1:])}, x)"
        elif cmd in ["lim", "limit"]:
            if len(parts) >= 4 and re.match(r"^[a-zA-Z]$", parts[-2]):
                return f"limit({' '.join(parts[1:-2])}, {parts[-2]}, {parts[-1]})"
            elif len(parts) >= 3:
                return f"limit({' '.join(parts[1:-1])}, x, {parts[-1]})"
        elif cmd in ["diff", "d/dx", "d/dy", "d/dz", "derive", "der"]:
            var = parts[0][-1] if parts[0].startswith("d/d") else "x"
            if len(parts) >= 3 and re.match(r"^[a-zA-Z]$", parts[-1]):
                return f"diff({' '.join(parts[1:-1])}, {parts[-1]})"
            elif "diff(" not in expr_str:
                return f"diff({' '.join(parts[1:])}, {var})"
        elif cmd in ["sum", "summation"]:
            if len(parts) >= 5:
                return f"Sum({' '.join(parts[1:-3])}, ({parts[-3]}, {parts[-2]}, {parts[-1]}))"
        elif cmd in ["prod", "product"]:
            if len(parts) >= 5:
                return f"Product({' '.join(parts[1:-3])}, ({parts[-3]}, {parts[-2]}, {parts[-1]}))"
        elif cmd in ["ser", "series"]:
            if len(parts) >= 3:
                return f"series({' '.join(parts[1:-1])}, x, 0, {parts[-1]})"
    return expr_str


def normalize_math(s):
    if not s:
        return ""
    import re

    s = s.replace("\\", "")
    s = re.sub(r"\|([^|]+)\|", r"abs(\1)", s)
    sups = {
        "⁰": "0",
        "¹": "1",
        "²": "2",
        "³": "3",
        "⁴": "4",
        "⁵": "5",
        "⁶": "6",
        "⁷": "7",
        "⁸": "8",
        "⁹": "9",
        "ⁿ": "n",
        "ˣ": "x",
        "ʸ": "y",
    }

    def rep_sup(m):
        base = "".join(sups.get(c, c) for c in m.group(1))
        dec = m.group(2) or ""
        return f"**({base}{dec})"

    s = re.sub(r"([⁰¹²³⁴⁵⁶⁷⁸⁹ⁿˣʸ]+)(\.[0-9]+)?", rep_sup, s)
    reps = {
        "√": "sqrt",
        "π": "pi",
        "θ": "theta",
        "·": "*",
        "×": "*",
        "∫": "integrate",
        "∑": "Sum",
        "≥": ">=",
        "≤": "<=",
    }
    for k, v in reps.items():
        s = s.replace(k, v)
    return s
