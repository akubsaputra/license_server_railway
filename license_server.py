from flask import Flask, request, jsonify
import os, json, hashlib, time
from datetime import datetime
app = Flask(__name__)

USERS_FILE = "users.json"

def load_users():
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_users(users):
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, indent=2)

def hash_device(device_info: str) -> str:
    return hashlib.sha256(device_info.encode("utf-8")).hexdigest()

@app.route("/")
def index():
    return "Indotex License Server (Railway) ✅"

@app.route("/login", methods=["POST"])
def login():
    data = request.get_json() or {}
    username = data.get("username")
    password = data.get("password")
    device = data.get("device", "")

    if not username or not password:
        return jsonify({"status":"error","message":"username/password required"}), 400

    users = load_users()
    user = users.get(username)
    if not user:
        return jsonify({"status":"error","message":"user not found"}), 404

    # password stored as plain in this simple example (CHANGE to hashed in production)
    if user.get("password") != password:
        return jsonify({"status":"error","message":"invalid credentials"}), 401

    # check expiry (unix timestamp or ISO)
    expires = user.get("expires")
    if expires:
        try:
            # allow both numeric (unix) or ISO date string
            if isinstance(expires, (int, float)):
                if time.time() > float(expires):
                    return jsonify({"status":"error","message":"license expired"}), 403
            else:
                # try parse YYYY-MM-DD
                dt = datetime.strptime(expires, "%Y-%m-%d")
                if datetime.now() > dt:
                    return jsonify({"status":"error","message":"license expired"}), 403
        except Exception:
            pass

    device_id = hash_device(device)
    devices = user.get("devices") or {}

    max_devices = int(user.get("max_devices", 1))
    if device_id in devices:
        return jsonify({"status":"ok","message":"login successful","username":username,"devices":list(devices.keys())})
    else:
        if len(devices) < max_devices:
            devices[device_id] = {"activated": datetime.utcnow().isoformat()}
            user["devices"] = devices
            users[username] = user
            save_users(users)
            return jsonify({"status":"ok","message":"device registered and login successful","username":username,"devices":list(devices.keys())})
        else:
            return jsonify({"status":"error","message":"device limit reached","max_devices":max_devices,"devices":list(devices.keys())}), 403

# admin endpoints (no auth in this simple example) -- you can wrap with basic auth later
@app.route("/admin/list", methods=["GET"])
def admin_list():
    users = load_users()
    return jsonify(users)

@app.route("/admin/create", methods=["POST"])
def admin_create():
    data = request.get_json() or {}
    username = data.get("username")
    password = data.get("password")
    max_devices = int(data.get("max_devices", 1))
    expires = data.get("expires")  # expect 'YYYY-MM-DD' or unix timestamp
    if not username or not password:
        return jsonify({"status":"error","message":"username & password required"}), 400
    users = load_users()
    if username in users:
        return jsonify({"status":"error","message":"user exists"}), 400
    users[username] = {"password": password, "devices": {}, "max_devices": max_devices, "expires": expires}
    save_users(users)
    return jsonify({"status":"ok","message":"user created", "username": username})

@app.route("/admin/delete/<username>", methods=["DELETE"])
def admin_delete(username):
    users = load_users()
    if username in users:
        del users[username]
        save_users(users)
        return jsonify({"status":"ok","message":"user deleted"})
    return jsonify({"status":"error","message":"user not found"}), 404

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)