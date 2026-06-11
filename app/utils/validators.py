import re
from functools import wraps
from flask import request, jsonify
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request
from app.models.user import User

ALLOWED_CATEGORIES = {"general", "work", "personal", "study", "ideas", "todo"}
EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")


def validate_registration(data):
    errors = {}
    if not data.get("username") or len(data["username"]) < 3:
        errors["username"] = "Username must be at least 3 characters."
    if not data.get("email") or not EMAIL_REGEX.match(data["email"]):
        errors["email"] = "A valid email is required."
    if not data.get("password") or len(data["password"]) < 6:
        errors["password"] = "Password must be at least 6 characters."
    return errors


def validate_note(data):
    errors = {}
    if not data.get("title") or not data["title"].strip():
        errors["title"] = "Title is required."
    if len(data.get("title", "")) > 200:
        errors["title"] = "Title cannot exceed 200 characters."
    if not data.get("content") or not data["content"].strip():
        errors["content"] = "Content is required."
    category = data.get("category", "general")
    if category not in ALLOWED_CATEGORIES:
        errors["category"] = f"Category must be one of: {', '.join(ALLOWED_CATEGORIES)}."
    return errors


def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        verify_jwt_in_request()
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        if not user or user.role != "admin":
            return jsonify({"error": "Admin access required."}), 403
        return fn(*args, **kwargs)
    return wrapper


def active_user_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        verify_jwt_in_request()
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        if not user or not user.is_active:
            return jsonify({"error": "Account is inactive or not found."}), 403
        return fn(*args, **kwargs)
    return wrapper
