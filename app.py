
import os
from pathlib import Path
from flask import Flask, jsonify, send_file

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent


@app.get("/")
def home():
    return send_file(BASE_DIR / "index.html")


@app.get("/health")
def health():
    return jsonify(
        service="AVALUNE COMPILER",
        status="online"
    )


@app.post("/compile")
def compile_plugin():
    return jsonify(
        error="Secure build worker is not ready yet."
    ), 503


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000))
    )
