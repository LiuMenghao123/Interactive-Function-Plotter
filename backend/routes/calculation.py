from ..api_common import *
from ..calc_command_parser import preprocess_calc_request
from ..calc_response_handlers import (
    handle_inequality,
    handle_equation,
    handle_general_expression,
)


@main_bp.post("/api/calc")
def api_calc():
    data = request.get_json(force=True, silent=True) or {}
    ctx = preprocess_calc_request(data)
    if ctx.get("response") is not None:
        return ctx["response"]
    expr_str = ctx["expr_str"]
    want_detail = ctx["want_detail"]
    parts = ctx["parts"]
    raw_target = ctx["raw_target"]
    cmd_used = ctx["cmd_used"]
    cmd = ctx["cmd"]
    try:
        from sympy import Matrix, MatrixBase

        if any(op in expr_str for op in ["<", ">", "<=", ">="]):
            return handle_inequality(expr_str, want_detail)
        if "=" in expr_str and "integrate" not in expr_str and "limit" not in expr_str:
            return handle_equation(expr_str, want_detail)
        return handle_general_expression(
            expr_str, raw_target, parts, cmd_used, cmd, want_detail
        )
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 400
