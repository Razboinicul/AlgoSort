from hashlib import sha256
from flask import Flask
from itsdangerous import URLSafeTimedSerializer
from flask import request, jsonify, send_file
from functools import wraps
import algo
from pathlib import Path

#Variables for the server
app = Flask(__name__)
app.config["SECRET_KEY"] = "change-this-secret"
PASSWORD_HASH = None
serializer = URLSafeTimedSerializer(app.config["SECRET_KEY"])

def safe_path(rel_path: str) -> Path: #Sanitize the path so users don't escape the folder(for the safety of your server, IDC if you disable it)
    base = Path(algo.sort_path).resolve()

    target = (base / rel_path).resolve()

    if not str(target).startswith(str(base)):
        raise ValueError("Invalid path")

    return target

def require_auth(f): #Authentication for user
    @wraps(f)
    def wrapper(*args, **kwargs):
        token = request.headers.get("Authorization")
        if not token or not verify_token(token):
            return jsonify({"error": "Unauthorized"}), 401
        return f(*args, **kwargs)
    return wrapper

#Helper functions
def verify_password(password: str) -> bool:
    return sha256(password.encode("utf-8")).hexdigest() == PASSWORD_HASH

def generate_token():
    return serializer.dumps({"auth": True})

def verify_token(token, max_age=3600):
    try:
        serializer.loads(token, max_age=max_age)
        return True
    except Exception:
        return False
    

@app.route("/login", methods=["POST"])
def login(): #This is where you log in
    data = request.get_json()
    password = data.get("password", "")

    if not verify_password(password):
        return jsonify({"error": "Invalid password"}), 401

    token = generate_token()
    return jsonify({"token": token})

@app.route("/sort", methods=["POST"])
@require_auth
def sort_files(): #This is what you POST to for sorting
    if algo.BASE_PATH:
        algo.sort()
    return jsonify({"status": "sorting started"}), 200

@app.route("/files", methods=["GET"])
@require_auth
def list_files(): #Lists the files(can do from different directories too)
    rel_path = request.args.get("path", "")
    try:
        path = safe_path(rel_path)
    except ValueError:
        return jsonify({"error": "Invalid path"}), 400

    if not path.exists() or not path.is_dir():
        return jsonify({"error": "Folder not found"}), 404

    items = []
    for item in path.iterdir():
        items.append({
            "name": item.name,
            "type": "dir" if item.is_dir() else "file",
            "size": item.stat().st_size if item.is_file() else None
        })

    return jsonify({
        "path": rel_path,
        "items": items
    })

@app.route("/download", methods=["GET"])
@require_auth
def download_file(): #This is where you GET for files
    rel_path = request.args.get("path", "")

    try:
        path = safe_path(rel_path)
    except ValueError:
        return jsonify({"error": "Invalid path"}), 400

    if not path.exists() or not path.is_file():
        return jsonify({"error": "File not found"}), 404

    return send_file(
        path,
        as_attachment=True,
        download_name=path.name
    )

@app.route("/preview")
@require_auth
def preview(): #Preview for text-based files
    path = safe_path(request.args["path"])

    if path.suffix.lower() not in (".txt", ".md", ".log", ".py", ".json"):
        return {"error": "Unsupported preview type"}, 400

    return {
        "content": path.read_text(errors="ignore")[:100_000]
    }

@app.route("/")
def webui(): #This just runs the web UI
    return send_file("index.html")


def run(port, public, folder, passwd):
    #Set up the variables
    global PASSWORD_HASH
    algo.BASE_PATH = Path(folder).resolve()
    algo.update()
    algo.sort()
    PASSWORD_HASH = passwd
    if public: #Run on 0.0.0.0 for hosting on the web
        app.run("0.0.0.0", int(port))
    else: #Run on just your machine
        app.run("127.0.0.1", int(port))