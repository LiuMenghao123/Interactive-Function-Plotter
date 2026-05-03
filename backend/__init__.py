import os
from flask import Flask

app = Flask(
    __name__,
    template_folder=os.path.abspath(
        os.path.join(os.path.dirname(__file__), "../templates")
    ),
    static_folder=os.path.abspath(os.path.join(os.path.dirname(__file__), "../static")),
)

from .routes import main_bp

app.register_blueprint(main_bp)
