#!/usr/bin/env python3
import os
import uuid
import time
import logging
import jwt
from functools import wraps
from urllib.parse import urlencode
from datetime import datetime, timedelta
from markupsafe import escape
import re

from flask import Flask, request, jsonify, session
from flask_cors import CORS
from flask_login import (
    LoginManager, UserMixin, login_user, logout_user,
    login_required, current_user
)
from werkzeug.security import generate_password_hash, check_password_hash

import boto3
from botocore.exceptions import ClientError
from boto3.dynamodb.conditions import Key, Attr
import pyotp  # pip install pyotp

# ----------------- Config -----------------
REGION        = os.environ.get("AWS_REGION", "us-east-2")
BUCKET        = os.environ.get("BUCKET", "projectbucket4810")
USERS_TABLE   = os.environ.get("USERS_TABLE", "Users")
FRONT_ORIGIN  = os.environ.get("FRONT_ORIGIN", "https://minidriveproject.com")
SENDER_EMAIL  = os.environ.get("SENDER_EMAIL", "")  # verified in SES
EMAIL_INDEX   = os.environ.get("USERS_EMAIL_INDEX", "EmailIndex")

MFA_TTL_SECONDS = 600  # 10 minutes

ALLOWED_ORIGINS = list({
    FRONT_ORIGIN,
    FRONT_ORIGIN.replace("https://", "http://"),
    "https://minidriveproject.com",
    "http://minidriveproject.com",
    "https://www.minidriveproject.com",
    "http://www.minidriveproject.com",
})

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-change-me")
logging.basicConfig(level=logging.INFO)

# --- CORS (cookie-friendly) ---
CORS(
    app,
    supports_credentials=True,
    resources={
        r"/*": {
            "origins": ALLOWED_ORIGINS,
            "methods": ["GET", "POST", "OPTIONS", "DELETE"],
            "allow_headers": ["Content-Type"],
            "expose_headers": ["Set-Cookie"],
        }
    },
)

# ----------------- AWS clients -----------------
boto3_session = boto3.session.Session(region_name=REGION)
dynamodb = boto3_session.resource("dynamodb")
users_table = dynamodb.Table(USERS_TABLE)
s3 = boto3_session.client("s3")
ses = boto3_session.client("ses")

# ----------------- Auth (Flask-Login) -----------------
login_manager = LoginManager()
login_manager.init_app(app)

class User(UserMixin):
    def __init__(self, user_id: str, username: str):
        self.id = user_id
        self.username = username

@login_manager.user_loader
def load_user(user_id):
    return User(user_id, user_id)

# ---------- Canonical identity helpers ----------
def current_username():
    return session.get("username")  # DynamoDB PK

def current_user_id():
    return session.get("user_id") or (current_user.get_id() if current_user.is_authenticated else None)

# ----------------- Helpers -----------------
def get_user_item(username: str):
    resp = users_table.get_item(Key={"username": username})
    return resp.get("Item")

def get_user_by_email(email: str):
    """Lookup user by email (lowercased). Tries GSI first; falls back to a scan if the GSI isn't present."""
    email = (email or "").strip().lower()
    if not email:
        return None
    # Try GSI
    try:
        resp = users_table.query(IndexName=EMAIL_INDEX, KeyConditionExpression=Key('email').eq(email), Limit=1)
        items = resp.get('Items', [])
        if items:
            return items[0]
    except Exception:
        pass
    # Fallback scan (slower)
    try:
        resp = users_table.scan(
            ProjectionExpression="#u, email, userId, password, emailVerified, verifyToken, mfaSecret, mfaEnabled, mfaVerified, resetToken",
            FilterExpression=Attr('email').eq(email),
            ExpressionAttributeNames={"#u": "username"},
        )
        items = resp.get('Items', [])
        return items[0] if items else None
    except Exception:
        app.logger.exception("get_user_by_email scan failed")
        return None

def send_verification_email(email: str, username: str, token: str):
    if not SENDER_EMAIL:
        app.logger.info("SENDER_EMAIL not set; skipping SES send.")
        return
    verify_link = f"{FRONT_ORIGIN}/verify.html?{urlencode({'token': token, 'user': username})}"
    subject = "Verify your MiniDrive email"
    text = f"Hi {username},\n\nClick to verify your email:\n{verify_link}\n\n"
    html = f"""<p>Hi {escape(username)},</p>
<p>Click to verify your email:</p>
<p><a href="{verify_link}">{verify_link}</a></p>"""
    try:
        ses.send_email(
            Source=SENDER_EMAIL,
            Destination={"ToAddresses": [email]},
            Message={
                "Subject": {"Data": subject},
                "Body": {"Text": {"Data": text}, "Html": {"Data": html}},
            },
        )
    except ClientError as e:
        app.logger.error(f"SES send failed: {e}")

def send_reset_email(email: str, username: str, token: str):
    if not SENDER_EMAIL:
        app.logger.info("SENDER_EMAIL not set - skip SES reset email.")
        return
    reset_link = f"{FRONT_ORIGIN}/reset-password.html?token={token}"
    subject = "MiniDrive Password Reset Request"
    text = f"Hi {username},\n\nA request was made to reset your MiniDrive password. Use this link to complete the reset (valid for 30 minutes):\n{reset_link}"
    html = f"""<p>Hi {escape(username)},</p>
<p>Click the link below to complete the reset (valid for 30 minutes):</p>
<p><a href="{reset_link}">{reset_link}</a></p>"""
    try:
        ses.send_email(
            Source=SENDER_EMAIL,
            Destination={"ToAddresses": [email]},
            Message={
                "Subject": {"Data": subject},
                "Body": {"Text": {"Data": text}, "Html": {"Data": html}},
            },
        )
    except ClientError as e:
        app.logger.error(f"SES send failed for reset email: {e.response.get('Error',{}).get('Message')}")

def send_share_email(to_email: str, sender_username: str, filename: str, link: str, expires_hint: str = ""):
    """Email with a shared link (pre-signed or public)."""
    if not SENDER_EMAIL:
        app.logger.info("SENDER_EMAIL not set - skip SES share email.")
        return
    safe_sender = escape(sender_username or "A MiniDrive user")
    safe_filename = escape(filename or "a file")
    subject = f"{safe_sender} shared {safe_filename} with you"
    extra = f" (expires {expires_hint})" if expires_hint else ""
    text = f"{sender_username} shared '{filename}' with you{extra}.\n\nOpen: {link}\n"
    html = f"""<p><b>{safe_sender}</b> shared <b>{safe_filename}</b> with you{escape(extra)}.</p>
<p><a href="{link}">Open file</a></p>"""
    try:
        ses.send_email(
            Source=SENDER_EMAIL,
            Destination={"ToAddresses": [to_email]},
            Message={
                "Subject": {"Data": subject},
                "Body": {"Text": {"Data": text}, "Html": {"Data": html}},
            },
        )
    except ClientError as e:
        app.logger.error(f"SES share email failed: {e}")

# ----------------- MFA helpers -----------------
def is_mfa_fresh():
    t = session.get("mfa_ok_at")
    return bool(t and (time.time() - t) < MFA_TTL_SECONDS)

def user_has_mfa_enabled(username: str) -> bool:
    """Source of truth for MFA. Only the mfaEnabled flag means 'on'."""
    item = get_user_item(username)
    return bool(item and item.get("mfaEnabled") is True)

def mfa_required(fn):
    @wraps(fn)
    def _wrap(*a, **kw):
        uname = current_username()
        if not uname or not user_has_mfa_enabled(uname):
            return fn(*a, **kw)
        if not is_mfa_fresh():
            return jsonify({"ok": False, "error": "mfa_expired"}), 403
        return fn(*a, **kw)
    return _wrap

def _set_mfa_verified(username: str, value: bool):
    try:
        users_table.update_item(
            Key={"username": username},
            UpdateExpression="SET mfaVerified = :v",
            ExpressionAttributeValues={":v": value},
        )
    except ClientError:
        app.logger.exception("Failed to update mfaVerified")

def _set_mfa_enabled(username: str, value: bool):
    try:
        users_table.update_item(
            Key={"username": username},
            UpdateExpression="SET mfaEnabled = :e",
            ExpressionAttributeValues={":e": value},
        )
    except ClientError:
        app.logger.exception("Failed to update mfaEnabled")

# ----------------- Health / Whoami -----------------
@app.get("/health")
def health():
    return {"ok": True}

@app.get("/whoami")
def whoami():
    return jsonify({
        "authenticated": current_user.is_authenticated,
        "userId": current_user_id(),
        "username": current_username()
    })

# ----------------- Register / Verify Email / Login / Logout -----------------
@app.post("/register")
def register():
    data = request.get_json(force=True)
    email = (data.get("email") or "").strip().lower()
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""
    if not email or not username or not password:
        return jsonify({"ok": False, "error": "missing_fields"}), 400

    if get_user_by_email(email):
        return jsonify({"ok": False, "error": "email_taken"}), 400

    item = {
        "username": username,            # PK
        "userId": str(uuid.uuid4()),     # S3 prefix
        "email": email,                  # stored lower-case
        "password": generate_password_hash(password),
        "emailVerified": False,
        "verifyToken": str(uuid.uuid4()),
        "mfaSecret": None,
        "mfaEnabled": False,             # optional by default
        "mfaVerified": False
    }
    try:
        users_table.put_item(
            Item=item,
            ConditionExpression="attribute_not_exists(username)",
        )
    except ClientError as e:
        if e.response["Error"]["Code"] == "ConditionalCheckFailedException":
            return jsonify({"ok": False, "error": "username_taken"}), 400
        app.logger.exception("Dynamo put error")
        return jsonify({"ok": False, "error": "server_error"}), 500

    send_verification_email(item["email"], username, item["verifyToken"])
    return jsonify({"ok": True})

@app.post("/resend")
def resend():
    data = request.get_json(force=True)
    username = (data.get("username") or "").strip()
    item = get_user_item(username)
    if not item:
        return jsonify({"ok": False, "error": "not_found"}), 404
    if item.get("emailVerified"):
        return jsonify({"ok": True, "message": "already_verified"})
    send_verification_email(item.get("email",""), username, item.get("verifyToken",""))
    return jsonify({"ok": True})

@app.get("/verify-email")
def verify_email():
    token = request.args.get("token", "")
    username = request.args.get("user", "")
    if not token or not username:
        return jsonify({"ok": False, "error": "bad_request"}), 400

    item = get_user_item(username)
    if not item:
        return jsonify({"ok": False, "error": "not_found"}), 404
    if item.get("verifyToken") != token:
        return jsonify({"ok": False, "error": "bad_token"}), 400

    try:
        users_table.update_item(
            Key={"username": username},
            UpdateExpression="SET emailVerified = :t REMOVE verifyToken",
            ExpressionAttributeValues={":t": True},
        )
        return jsonify({"ok": True})
    except ClientError:
        app.logger.exception("Verify update failed")
        return jsonify({"ok": False, "error": "server_error"}), 500

@app.post("/forgot-password")
def forgot_password():
    """Email-based password reset: accepts { email } and sends a reset link if an account exists."""
    data = request.get_json(force=True)
    email = (data.get("email") or "").strip().lower()
    if not email:
        return jsonify({"ok": True, "msg": "If an account exists, a reset link has been sent."})

    item = get_user_by_email(email)
    if not item:
        return jsonify({"ok": True, "msg": "If an account exists, a reset link has been sent."})

    username = item["username"]
    reset_token = jwt.encode(
        {"username": username, "exp": datetime.utcnow() + timedelta(minutes=30)},
        app.secret_key,
        algorithm="HS256"
     )
    try:
        users_table.update_item(
            Key={"username": username},
            UpdateExpression="SET resetToken = :t",
            ExpressionAttributeValues={":t": reset_token}
        )
    except ClientError:
        app.logger.exception("DDB update resetToken failed")
        return jsonify({"ok": True, "msg": "If an account exists, a reset link has been sent."})

    send_reset_email(email, username, reset_token)
    return jsonify({"ok": True, "msg": "If an account exists, a reset link has been sent."})

@app.post("/reset-password")
def reset_password():
    data = request.get_json(force=True)
    token = data.get("token")
    new_password = data.get("password")
    if not token or not new_password:
        return jsonify({"ok": False, "error": "missing_fields"}), 400
    try:
        payload = jwt.decode(token, app.secret_key, algorithms=["HS256"])
        username = payload.get("username")
        item = get_user_item(username)
        if not item or item.get("resetToken") != token:
            return jsonify({"ok": False, "error": "invalid_or_expired_token"}), 400
        hashed_password = generate_password_hash(new_password)
        users_table.update_item(
            Key={"username": username},
            UpdateExpression="SET password = :hp REMOVE resetToken",
            ExpressionAttributeValues={":hp": hashed_password}
        )
        return jsonify({"ok": True, "msg": "Password successfully reset."})
    except jwt.ExpiredSignatureError:
        return jsonify({"ok": False, "error": "token_expired"}), 400
    except Exception:
        app.logger.exception("reset_password error")
        return jsonify({"ok": False, "error": "server_error"}), 500

@app.post("/login")
def login():
    """
    Optional MFA policy:
      - If user has MFA enabled, require verification after login.
      - If not enabled, go straight to /drive.html.
    """
    data = request.get_json(force=True)
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""
    item = get_user_item(username)

    if not item or not check_password_hash(item.get("password",""), password):
        return jsonify({"ok": False, "error": "invalid_credentials"}), 401
    if not item.get("emailVerified", False):
        return jsonify({"ok": False, "error": "email_unverified"}), 403

    # Persist identity for later requests
    session["username"] = username
    session["user_id"] = item["userId"]

    user = User(item["userId"], username)
    login_user(user)

    # Clear MFA freshness; require a new code if MFA is enabled
    session.pop("mfa_ok_at", None)

    # Only the mfaEnabled flag is the source of truth
    is_enabled = bool(item.get("mfaEnabled") is True)

    next_url = "/mfa-verify.html?next=%2Fdrive.html" if is_enabled else "/drive.html"
    return jsonify({"ok": True, "mfaEnabled": is_enabled, "next": next_url})

@app.post("/logout")
@login_required
def logout():
    logout_user()
    session.clear()
    return jsonify({"ok": True})

# ----------------- MFA setup & verify -----------------
@app.get("/mfa/status")
@login_required
def mfa_status():
    itm = get_user_item(current_username())
    enabled = bool(itm and itm.get("mfaEnabled") is True)
    return jsonify({"enabled": enabled, "fresh": is_mfa_fresh() if enabled else True})

@app.post("/mfa/begin")
@login_required
def mfa_begin():
    secret = pyotp.random_base32()
    otpauth = pyotp.totp.TOTP(secret).provisioning_uri(
        name=current_username(),
        issuer_name="MiniDrive"
    )
    session["mfa_temp_secret"] = secret
    return jsonify({"ok": True, "secret": secret, "otpauth": otpauth})

@app.post("/mfa/confirm")
@login_required
def mfa_confirm():
    data = request.get_json(force=True)
    code = (data.get("code") or "").strip()
    secret = session.get("mfa_temp_secret")
    if not secret:
        return jsonify({"ok": False, "error": "no_temp_secret"}), 400

    totp = pyotp.TOTP(secret)
    if not totp.verify(code, valid_window=1):
        return jsonify({"ok": False, "error": "bad_code"}), 400

    try:
        users_table.update_item(
            Key={"username": current_username()},
            UpdateExpression="SET mfaSecret = :s, mfaEnabled = :e, mfaVerified = :v",
            ExpressionAttributeValues={":s": secret, ":e": True, ":v": True},
        )
    except ClientError:
        app.logger.exception("mfa confirm failed")
        return jsonify({"ok": False, "error": "server_error"}), 500

    session.pop("mfa_temp_secret", None)
    session["mfa_ok_at"] = time.time()
    return jsonify({"ok": True})

@app.post("/mfa/disable")
@login_required
def mfa_disable():
    data = request.get_json(force=True)
    code = (data.get("code") or "").strip()
    item = get_user_item(current_username())
    if not item or not item.get("mfaEnabled"):
        return jsonify({"ok": False, "error": "not_enabled"}), 400

    secret = item.get("mfaSecret")
    if not secret:
        return jsonify({"ok": False, "error": "missing_secret"}), 400
    totp = pyotp.TOTP(secret)
    if not totp.verify(code, valid_window=1):
        return jsonify({"ok": False, "error": "bad_code"}), 400

    try:
        users_table.update_item(
            Key={"username": current_username()},
            UpdateExpression="REMOVE mfaSecret SET mfaEnabled = :e, mfaVerified = :v",
            ExpressionAttributeValues={":e": False, ":v": False},
        )
    except ClientError:
        app.logger.exception("mfa disable failed")
        return jsonify({"ok": False, "error": "server_error"}), 500

    session.pop("mfa_ok_at", None)
    return jsonify({"ok": True})

@app.post("/mfa/verify")
@login_required
def mfa_verify():
    data = request.get_json(force=True)
    code = (data.get("code") or "").strip()

    if not user_has_mfa_enabled(current_username()):
        return jsonify({"ok": False, "error": "not_enabled"}), 400

    item = get_user_item(current_username())
    secret = item.get("mfaSecret")
    if not secret:
        return jsonify({"ok": False, "error": "missing_secret"}), 400

    totp = pyotp.TOTP(secret)
    if not totp.verify(code, valid_window=1):
        return jsonify({"ok": False, "error": "bad_code"}), 400

    session["mfa_ok_at"] = time.time()
    _set_mfa_verified(current_username(), True)
    return jsonify({"ok": True})

# ----------------- Files (S3) -----------------
@app.post("/presign-upload")
@login_required
@mfa_required
def presign_upload():
    data = request.get_json(force=True)
    filename = (data.get("filename") or "").strip()
    content_type = data.get("contentType", "application/octet-stream")
    if not filename:
        return jsonify({"ok": False, "error": "missing_filename"}), 400

    user = current_user_id()
    file_id = str(uuid.uuid4())
    key = f"{user}/{file_id}/{filename}"
    try:
        url = s3.generate_presigned_url(
            "put_object",
            Params={"Bucket": BUCKET, "Key": key, "ContentType": content_type},
            ExpiresIn=300,
        )
        return jsonify({"url": url, "key": key, "fileId": file_id})
    except ClientError:
        app.logger.exception("presign upload failed")
        return jsonify({"ok": False, "error": "server_error"}), 500

@app.get("/presign-download")
@login_required
@mfa_required
def presign_download():
    key = request.args.get("key","")
    user = current_user_id()
    if not key.startswith(f"{user}/"):
        return jsonify({"ok": False, "error": "forbidden"}), 403
    try:
        url = s3.generate_presigned_url(
            "get_object",
            Params={"Bucket": BUCKET, "Key": key},
            ExpiresIn=300,
        )
        return jsonify({"url": url})
    except ClientError:
        app.logger.exception("presign download failed")
        return jsonify({"ok": False, "error": "server_error"}), 500

@app.get("/list-files")
@login_required
@mfa_required
def list_files():
    user = current_user_id()
    prefix = f"{user}/"
    items, kwargs = [], {"Bucket": BUCKET, "Prefix": prefix}
    try:
        while True:
            resp = s3.list_objects_v2(**kwargs)
            for obj in resp.get("Contents", []):
                k = obj["Key"]
                if k.endswith("/"):
                    continue
                filename_raw = k.split("/")[-1]
                filename_safe = str(escape(filename_raw))
                items.append({
                    "s3Key": k,
                    "filename": filename_safe,
                    "size": obj.get("Size", 0),
                    "lastModified": obj.get("LastModified").isoformat() if obj.get("LastModified") else None,
                })
            if resp.get("IsTruncated"):
                kwargs["ContinuationToken"] = resp["NextContinuationToken"]
            else:
                break
        return jsonify(items)
    except ClientError:
        app.logger.exception("list-files failed")
        return jsonify({"ok": False, "error": "server_error"}), 500

@app.post("/delete")
@login_required
@mfa_required
def delete_file():
    data = request.get_json(force=True)
    key = data.get("key","")
    user = current_user_id()
    if not key.startswith(f"{user}/"):
        return jsonify({"ok": False, "error": "forbidden"}), 403
    try:
        s3.delete_object(Bucket=BUCKET, Key=key)
        return jsonify({"ok": True})
    except ClientError:
        app.logger.exception("delete failed")
        return jsonify({"ok": False, "error": "server_error"}), 500

# ---------- Account deletion ----------
@app.post("/delete-account")
@login_required
@mfa_required
def delete_account():
    user_id = current_user_id()
    username = current_username()

    # 1) Delete all objects in S3 under prefix f"{user_id}/"
    prefix = f"{user_id}/"
    try:
        cont = None
        while True:
            kwargs = {"Bucket": BUCKET, "Prefix": prefix}
            if cont:
                kwargs["ContinuationToken"] = cont
            resp = s3.list_objects_v2(**kwargs)

            objects = [{"Key": o["Key"]}
                       for o in resp.get("Contents", [])
                       if not o["Key"].endswith("/")]

            for i in range(0, len(objects), 1000):
                chunk = objects[i:i+1000]
                if chunk:
                    s3.delete_objects(Bucket=BUCKET, Delete={"Objects": chunk, "Quiet": True})

            if resp.get("IsTruncated"):
                cont = resp["NextContinuationToken"]
            else:
                break
    except ClientError:
        app.logger.exception("S3 deletion failed")
        return jsonify({"ok": False, "error": "s3_delete_failed"}), 500

    # 2) Delete the user in DynamoDB
    try:
        users_table.delete_item(Key={"username": username})
    except ClientError:
        app.logger.exception("Dynamo delete user failed")
        return jsonify({"ok": False, "error": "db_delete_failed"}), 500

    # 3) Log out & clear session
    try:
        logout_user()
    finally:
        session.clear()

    return jsonify({"ok": True})

# ----------------- Sharing (A: expiring link, B: public) -----------------

def _owns_key(user_id: str, key: str) -> bool:
    return bool(key and user_id and key.startswith(f"{user_id}/"))

def _public_object_url(bucket: str, region: str, key: str) -> str:
    # Virtual-hosted–style URL
    return f"https://{bucket}.s3.{region}.amazonaws.com/{key}"

@app.post("/share/link")
@login_required
@mfa_required
def share_link():
    """
    Generate an expiring pre-signed GET URL for a file you own.
    Body: { key, expiresSec? }  (default 3600)
    """
    data = request.get_json(force=True)
    key = data.get("key","")
    expires = int(data.get("expiresSec") or 3600)
    user_id = current_user_id()
    if not _owns_key(user_id, key):
        return jsonify({"ok": False, "error": "forbidden"}), 403
    expires = max(60, min(expires, 60*60*24*7))  # clamp to [1m, 7d]
    try:
        url = s3.generate_presigned_url(
            "get_object",
            Params={"Bucket": BUCKET, "Key": key},
            ExpiresIn=expires,
        )
        filename = key.split("/")[-1]
        return jsonify({"ok": True, "type": "presigned", "url": url, "expiresSec": expires, "filename": filename})
    except ClientError:
        app.logger.exception("share_link failed")
        return jsonify({"ok": False, "error": "server_error"}), 500

@app.post("/share/public")
@login_required
@mfa_required
def share_public():
    """
    Make the object world-readable (ACL public-read) and return its public URL.
    Body: { key }
    NOTE: This requires that S3 Block Public Access is not preventing ACLs.
    """
    data = request.get_json(force=True)
    key = data.get("key","")
    user_id = current_user_id()
    if not _owns_key(user_id, key):
        return jsonify({"ok": False, "error": "forbidden"}), 403
    try:
        s3.put_object_acl(Bucket=BUCKET, Key=key, ACL="public-read")
        url = _public_object_url(BUCKET, REGION, key)
        filename = key.split("/")[-1]
        return jsonify({"ok": True, "type": "public", "url": url, "filename": filename})
    except ClientError as e:
        app.logger.error(f"share_public failed: {e}")
        return jsonify({"ok": False, "error": "public_blocked"}), 400

@app.post("/share/unshare")
@login_required
@mfa_required
def share_unshare():
    """
    Remove public-read ACL, making the object private again.
    Body: { key }
    """
    data = request.get_json(force=True)
    key = data.get("key","")
    user_id = current_user_id()
    if not _owns_key(user_id, key):
        return jsonify({"ok": False, "error": "forbidden"}), 403
    try:
        s3.put_object_acl(Bucket=BUCKET, Key=key, ACL="private")
        return jsonify({"ok": True})
    except ClientError:
        app.logger.exception("unshare failed")
        return jsonify({"ok": False, "error": "server_error"}), 500

@app.get("/share/status")
@login_required
@mfa_required
def share_status():
    """
    Return whether the object is currently public.
    Query: ?key=...
    """
    key = request.args.get("key","")
    user_id = current_user_id()
    if not _owns_key(user_id, key):
        return jsonify({"ok": False, "error": "forbidden"}), 403
    try:
        acl = s3.get_object_acl(Bucket=BUCKET, Key=key)
        is_public = False
        for g in acl.get("Grants", []):
            gr = g.get("Grantee", {})
            if gr.get("URI") == "http://acs.amazonaws.com/groups/global/AllUsers" and g.get("Permission") in ("READ","FULL_CONTROL"):
                is_public = True
                break
        return jsonify({"ok": True, "public": is_public})
    except ClientError:
        app.logger.exception("share_status failed")
        return jsonify({"ok": False, "error": "server_error"}), 500

_email_re = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

@app.post("/share/email")
@login_required
@mfa_required
def share_email():
    """
    Send a share link via email.
    Body: { key, mode: 'presigned'|'public', expiresSec?, toEmail }
    If mode='presigned' we create a fresh pre-signed URL; if 'public' we ensure public ACL first (idempotent).
    """
    data = request.get_json(force=True)
    key = data.get("key","")
    mode = (data.get("mode") or "presigned").lower()
    to_email = (data.get("toEmail") or "").strip()
    expires = int(data.get("expiresSec") or 3600)
    user_id = current_user_id()
    if not _owns_key(user_id, key):
        return jsonify({"ok": False, "error": "forbidden"}), 403
    if not _email_re.match(to_email):
        return jsonify({"ok": False, "error": "bad_email"}), 400

    link = None
    expires_hint = ""
    filename = key.split("/")[-1]

    try:
        if mode == "public":
            # make public (idempotent)
            try:
                s3.put_object_acl(Bucket=BUCKET, Key=key, ACL="public-read")
            except ClientError as e:
                app.logger.error(f"share_email public ACL failed: {e}")
                return jsonify({"ok": False, "error": "public_blocked"}), 400
            link = _public_object_url(BUCKET, REGION, key)
            expires_hint = ""
        else:
            # default presigned
            expires = max(60, min(expires, 60*60*24*7))
            link = s3.generate_presigned_url(
                "get_object",
                Params={"Bucket": BUCKET, "Key": key},
                ExpiresIn=expires,
            )
            expires_hint = f"in {int(expires/60)} minutes" if expires < 3600 else f"in {int(expires/3600)} hours"

        send_share_email(
            to_email,
            current_username(),
            filename,
            link,
            expires_hint=expires_hint
        )
        return jsonify({"ok": True, "url": link})
    except ClientError:
        app.logger.exception("share_email failed")
        return jsonify({"ok": False, "error": "server_error"}), 500

# ----------------- Run (dev) -----------------
if __name__ == "__main__":
    # In production Apache proxies /api to this service.
    app.run(host="0.0.0.0", port=5000)
