from ..api_common import *


def ask_ai_service(prompt, image_data=None, is_chat=False):
    retries = 3
    for i in range(retries):
        try:
            client = OpenAI(
                api_key=API_KEY, base_url="https://open.bigmodel.cn/api/paas/v4/"
            )

            if image_data:
                sys_msg = (
                    "You are a mathematical vision assistant. "
                    "1. Analyze ONLY the curves explicitly drawn in the plot area. COMPLETELY IGNORE any functions in the legend that are unchecked or not visible in the graph, YOU DO NOT NEED TO SAY THAT 'WHAT THE ONLY EXPLICITLY DRAWN CURVE IS', JUST DESCRIBE WHAT THERE IS. "
                    "2. Keep the analysis highly concise. "
                    "3. If a drawn curve represents a famous mathematical shape, geometric curve, or physical/signal phenomenon, explicitly identify it by its specific scientific name. "
                    "Recognized examples include but are not limited to: Wave Interference (Beat phenomenon), Gaussian Wavepacket, Sombrero function (2D Sinc), Hyperbolic paraboloid (Saddle), Heart curve, Butterfly curve, Sinc function (Bessel), Lennard-Jones potential, Monkey saddle, Soliton wave (Sech squared), Fresnel sine/Chirp function, and Topologist's sine curve. "
                    "4. Use professional LaTeX formatting for ALL mathematical expressions and variables."
                )
                msg_content = [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": image_data}},
                ]
                messages = [
                    {"role": "system", "content": sys_msg},
                    {"role": "user", "content": msg_content},
                ]
            else:
                messages = [
                    {
                        "role": "system",
                        "content": "You are a mathematical assistant. Generate ONLY a clean, valid computer-algebra expression. \n1. Use 'x' as the independent variable. \n2. ALWAYS use '*' for multiplication (e.g., 'a*x' instead of 'ax' or 'a x'). \n3. DO NOT use backslashes or LaTeX commands (e.g., use 'sin(x)' NOT '\\sin(x)'). \n4. Use 'exp(u)' for exponential 'e^u'.",
                    },
                    {"role": "user", "content": prompt},
                ]

            response = client.chat.completions.create(
                model=LLM_MODEL, messages=messages, temperature=0.2
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            if "429" in str(e) and i < retries - 1:
                time.sleep(2)
                continue
            raise Exception(str(e))


@main_bp.post("/api/ai-gen")
def api_ai_gen():
    if "user" not in session:
        return jsonify({"ok": False, "error": "auth_required"}), 401
    data = request.get_json(force=True, silent=True) or {}
    prompt = data.get("prompt", "").strip()
    image = data.get("image", None)
    is_complex = bool(data.get("isComplex", False))
    if not image:
        prompt = (
            f"Context: Complex Mode is {'ON' if is_complex else 'OFF'}. Task: {prompt}"
        )

    if not prompt and not image:
        return jsonify({"ok": False, "error": "Empty request"}), 400

    try:
        is_chat = bool(image)
        expr = ask_ai_service(prompt, image, is_chat)

        if not is_chat:
            expr = (
                expr.replace("`", "").replace("python", "").replace("math", "").strip()
            )
            if "=" in expr:
                expr = expr.split("=")[-1].strip()

        return jsonify({"ok": True, "expr": expr})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500


@main_bp.post("/api/generate-report")
def api_generate_report():
    if "user" not in session:
        return jsonify({"ok": False, "error": "auth_required"}), 401
    data = request.get_json(force=True, silent=True) or {}
    exprs = data.get("exprs", [])
    if not exprs:
        return jsonify({"ok": False, "error": "No functions provided"}), 400

    exprs_str = ", ".join(exprs)
    prompt = (
        f"Act as a rigorous mathematics professor. Write a professional academic analysis report for: {exprs_str}.\n"
        f"Requirements:\n"
        f"1. Use professional LaTeX for ALL mathematical symbols and formulas. \n"
        f"2. IMPORTANT: DO NOT use '$' for formulas. Use '\\(...\\)' for inline math and '\\[...\\]' for block math.\n"
        f"3. Include a <script> tag to load MathJax (https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js) in the HTML <head>.\n"
        f"4. Format as a single HTML5 document with professional academic CSS.\n"
        f'5. Include: <div id="plot-placeholder"></div>\n'
        f"6. Output ONLY raw HTML5 code."
    )

    retries = 3
    for i in range(retries):
        try:
            client = OpenAI(
                api_key=API_KEY, base_url="https://open.bigmodel.cn/api/paas/v4/"
            )
            response = client.chat.completions.create(
                model=LLM_MODEL,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a mathematics professor. Output only HTML code without markdown wrappers.",
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0.2,
            )
            report = response.choices[0].message.content.strip()
            if report.startswith("```html"):
                report = report[7:]
            if report.endswith("```"):
                report = report[:-3]
            return jsonify({"ok": True, "report": report.strip()})
        except Exception as e:
            if "429" in str(e) and i < retries - 1:
                import time

                time.sleep(2)
                continue
            return jsonify({"ok": False, "error": str(e)}), 500
