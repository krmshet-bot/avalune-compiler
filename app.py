
import os
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

from flask import Flask, request, jsonify, send_file

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024


@app.get("/")
def home():
    return """
    <html>
      <head><title>AVALUNE COMPILER</title></head>
      <body style="background:#080808;color:#f5f5f5;font-family:Arial;text-align:center;padding:60px">
        <h1 style="color:#ff263f">AVALUNE COMPILER</h1>
        <p>Backend service is online.</p>
      </body>
    </html>
    """


@app.get("/health")
def health():
    return jsonify(
        status="online",
        service="AVALUNE COMPILER"
    )


@app.post("/compile")
def compile_plugin():
    api_key = os.environ.get("COMPILER_API_KEY")

    if not api_key or request.headers.get("X-API-Key") != api_key:
        return jsonify(error="Unauthorized"), 401

    if "file" not in request.files:
        return jsonify(error="No ZIP file uploaded"), 400

    uploaded = request.files["file"]

    if not uploaded.filename or not uploaded.filename.lower().endswith(".zip"):
        return jsonify(error="Upload a ZIP file"), 400

    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        archive = root / "source.zip"
        extract_dir = root / "project"
        extract_dir.mkdir()

        uploaded.save(archive)

        try:
            with zipfile.ZipFile(archive) as z:
                for item in z.infolist():
                    target = (extract_dir / item.filename).resolve()

                    if not target.is_relative_to(extract_dir.resolve()):
                        return jsonify(error="Invalid ZIP path"), 400

                z.extractall(extract_dir)

        except zipfile.BadZipFile:
            return jsonify(error="Invalid ZIP archive"), 400

        pom_files = list(extract_dir.rglob("pom.xml"))

        if len(pom_files) != 1:
            return jsonify(error="Project must contain exactly one pom.xml"), 400

        project_dir = pom_files[0].parent

        if not (project_dir / "src").is_dir():
            return jsonify(error="Missing src directory"), 400

        try:
            result = subprocess.run(
                [
                    "mvn",
                    "-B",
                    "-DskipTests",
                    "package"
                ],
                cwd=project_dir,
                capture_output=True,
                text=True,
                timeout=300
            )

        except subprocess.TimeoutExpired:
            return jsonify(error="Build timed out"), 408

        except FileNotFoundError:
            return jsonify(error="Maven is unavailable"), 500

        if result.returncode != 0:
            return jsonify(
                error="Compilation failed",
                log=(result.stdout + "\n" + result.stderr)[-12000:]
            ), 400

        jars = [
            p for p in (project_dir / "target").glob("*.jar")
            if not p.name.endswith(("-sources.jar", "-javadoc.jar"))
        ]

        if len(jars) != 1:
            return jsonify(error="Could not identify one output JAR"), 400

        output = root / jars[0].name
        shutil.copy2(jars[0], output)

        return send_file(
            output,
            as_attachment=True,
            download_name=jars[0].name,
            mimetype="application/java-archive"
        )


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000))
    )
import os
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

from flask import Flask, request, jsonify, send_file

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024


@app.get("/")
def home():
    return """
    <html>
      <head><title>AVALUNE COMPILER</title></head>
      <body style="background:#080808;color:#f5f5f5;font-family:Arial;text-align:center;padding:60px">
        <h1 style="color:#ff263f">AVALUNE COMPILER</h1>
        <p>Backend service is online.</p>
      </body>
    </html>
    """


@app.get("/health")
def health():
    return jsonify(
        status="online",
        service="AVALUNE COMPILER"
    )


@app.post("/compile")
def compile_plugin():
    api_key = os.environ.get("COMPILER_API_KEY")

    if not api_key or request.headers.get("X-API-Key") != api_key:
        return jsonify(error="Unauthorized"), 401

    if "file" not in request.files:
        return jsonify(error="No ZIP file uploaded"), 400

    uploaded = request.files["file"]

    if not uploaded.filename or not uploaded.filename.lower().endswith(".zip"):
        return jsonify(error="Upload a ZIP file"), 400

    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        archive = root / "source.zip"
        extract_dir = root / "project"
        extract_dir.mkdir()

        uploaded.save(archive)

        try:
            with zipfile.ZipFile(archive) as z:
                for item in z.infolist():
                    target = (extract_dir / item.filename).resolve()

                    if not target.is_relative_to(extract_dir.resolve()):
                        return jsonify(error="Invalid ZIP path"), 400

                z.extractall(extract_dir)

        except zipfile.BadZipFile:
            return jsonify(error="Invalid ZIP archive"), 400

        pom_files = list(extract_dir.rglob("pom.xml"))

        if len(pom_files) != 1:
            return jsonify(error="Project must contain exactly one pom.xml"), 400

        project_dir = pom_files[0].parent

        if not (project_dir / "src").is_dir():
            return jsonify(error="Missing src directory"), 400

        try:
            result = subprocess.run(
                [
                    "mvn",
                    "-B",
                    "-DskipTests",
                    "package"
                ],
                cwd=project_dir,
                capture_output=True,
                text=True,
                timeout=300
            )

        except subprocess.TimeoutExpired:
            return jsonify(error="Build timed out"), 408

        except FileNotFoundError:
            return jsonify(error="Maven is unavailable"), 500

        if result.returncode != 0:
            return jsonify(
                error="Compilation failed",
                log=(result.stdout + "\n" + result.stderr)[-12000:]
            ), 400

        jars = [
            p for p in (project_dir / "target").glob("*.jar")
            if not p.name.endswith(("-sources.jar", "-javadoc.jar"))
        ]

        if len(jars) != 1:
            return jsonify(error="Could not identify one output JAR"), 400

        output = root / jars[0].name
        shutil.copy2(jars[0], output)

        return send_file(
            output,
            as_attachment=True,
            download_name=jars[0].name,
            mimetype="application/java-archive"
        )


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000))
    )
