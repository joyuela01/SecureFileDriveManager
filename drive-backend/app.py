from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_login import (
    LoginManager, UserMixin, login_user, logout_user,
    login_required, current_user
)
from werkzeug.security import generate_password_hash, check_password_hash
import boto3, os, uuid, logging

# ----------------------
# Config
# ----------------------
FRONTEND_ORIGIN = "http://3.133.83.192"   # <- change to your site origin (no :5000)
REGION = os.environ.get("AWS_REGION", "us-east-2")
BUCKET = os.environ.get("BUCKET", "projectbucket4810")

# ----------------------
# App + CORS + Logging
# ----------------------
app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-change-me")
CORS(app, supports_credentials=True, origins=[FRONTEND_ORIGIN])

logging.basicConfig(level=logging.INFO)

# AWS clients/resources
s3 = boto3.client("s3", region_name=REGION)
dynamodb = boto3.resource("dynamodb", region_name=REGION)
users_table = dynamodb.Table("Users")

# ----------------------
# Auth setup (Flask-Login)
# ----------------------
login_manager = LoginManager()
login_manager.init_app(app)

class User(UserMixin):
    def __init__(self, username: str):
        self.id = username  # flask-login stores this in the session

@login_manager.user_loader
def load_user(user_id):
    # Minimal loader; we assume if it's in the session, it's valid.
    # Optionally verify against DynamoDB here.
    return User(user_id)

def current_username() -> str:
    return current_user.get_id() or "anon"

# ----------------------
# Health / whoami
# ----------------------
@app.get("/health")
def health():
    return {"ok": True}

@app.get("/whoami")
def whoami():
    return jsonify({
        "authenticated": current_user.is_authenticated,
        "user": current_username() if current_user.is_authenticated else None
    })

# ----------------------
# Registration / Login / Logout
# ----------------------
@app.post("/register")
def register():
    data = request.get_json(force=True)
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""

    if not username or not password:
        return jsonify({"ok": False, "error": "missing_fields"}), 400

    try:
        # Try to create item; prevent overwrite if exists
        users_table.put_item(
            Item={
                "username": username,
                "password": generate_password_hash(password),
                "userId": str(uuid.uuid4())
            },
            ConditionExpression="attribute_not_exists(username)"
        )
        logging.info("register ok username=%s", username)
        return jsonify({"ok": True, "user": username})
    except Exception as e:
        logging.warning("register error username=%s err=%s", username, e)
        # Most common is ConditionalCheckFailedException => username exists
        return jsonify({"ok": False, "error": "username_taken"}), 400

@app.post("/login")
def login():
    data = request.get_json(force=True)
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""

    if not username or not password:
        return jsonify({"ok": False, "error": "missing_fields"}), 400

    try:
        resp = users_table.get_item(Key={"username": username})
        item = resp.get("Item")
        if not item:
            return jsonify({"ok": False, "error": "invalid_credentials"}), 401

        if not check_password_hash(item["password"], password):
            return jsonify({"ok": False, "error": "invalid_credentials"}), 401

        login_user(User(username))
        logging.info("login ok username=%s", username)
        return jsonify({"ok": True, "user": username})
    except Exception as e:
        logging.exception("login error")
        return jsonify({"ok": False, "error": "server_error"}), 500

@app.post("/logout")
@login_required
def logout():
    u = current_username()
    logout_user()
    logging.info("logout username=%s", u)
    return jsonify({"ok": True})

# ----------------------
# File endpoints
# ----------------------
@app.post("/presign-upload")
@login_required
def presign_upload():
    try:
        data = request.get_json(silent=True) or request.form.to_dict() or {}
        filename = (data.get("filename") or "").strip()
        content_type = data.get("contentType") or "application/octet-stream"

        if not filename:
            logging.warning("presign-upload: missing filename. Payload=%s", data)
            return jsonify({"ok": False, "error": "filename_required"}), 400

        user = current_username()
        file_id = str(uuid.uuid4())
        key = f"{user}/{file_id}/{filename}"

        url = s3.generate_presigned_url(
            "put_object",
            Params={"Bucket": BUCKET, "Key": key, "ContentType": content_type},
            ExpiresIn=300
        )
        logging.info("presign-upload OK user=%s key=%s type=%s", user, key, content_type)
        return jsonify({"ok": True, "url": url, "key": key, "fileId": file_id})
    except Exception:
        logging.exception("presign-upload error")
        return jsonify({"ok": False, "error": "server_error"}), 500

@app.get("/presign-download")
@login_required
def presign_download():
    key = request.args.get("key") or ""
    user = current_username()
    if not key.startswith(f"{user}/"):
        return jsonify({"ok": False, "error": "forbidden"}), 403

    url = s3.generate_presigned_url(
        "get_object",
        Params={"Bucket": BUCKET, "Key": key},
        ExpiresIn=300
    )
    return jsonify({"ok": True, "url": url})

@app.get("/list-files")
@login_required
def list_files():
    user = current_username()
    prefix = f"{user}/"
    items, kwargs = [], {"Bucket": BUCKET, "Prefix": prefix}

    while True:
        resp = s3.list_objects_v2(**kwargs)
        for obj in resp.get("Contents", []):
            key = obj["Key"]
            if key.endswith("/"):
                continue
            items.append({
                "s3Key": key,
                "filename": key.split("/")[-1],
                "size": obj.get("Size", 0),
                "lastModified": obj.get("LastModified").isoformat()
                                if obj.get("LastModified") else None
            })
        if resp.get("IsTruncated"):
            kwargs["ContinuationToken"] = resp["NextContinuationToken"]
        else:
            break
    return jsonify(items)

@app.post("/delete")
@login_required
def delete_file():
    data = request.get_json(force=True)
    key = data.get("key") or ""
    user = current_username()
    if not key.startswith(f"{user}/"):
        return jsonify({"ok": False, "error": "forbidden"}), 403
    s3.delete_object(Bucket=BUCKET, Key=key)
    return jsonify({"ok": True})

# ----------------------
# Run
# ----------------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
