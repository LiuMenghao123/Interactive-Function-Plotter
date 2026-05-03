import os
from dotenv import load_dotenv
from backend import app

load_dotenv()

app.secret_key = os.getenv("FLASK_SECRET_KEY", "interactive_plotter_secret_key")

if __name__ == "__main__":
    print("RUNNING FILE:", os.path.abspath(__file__))
    app.run(host="0.0.0.0", port=5000, debug=True)
