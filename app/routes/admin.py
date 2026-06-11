from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from app import db
from app.models.user import User
from app.models.note import Note
from app.utils.validators import admin_required

admin_bp = Blueprint("admin", __name__)


@admin_bp.route("/users", methods=["GET"])
@jwt_required()
@admin_required
def list_users():
    page = int(request.args.get("page", 1))
    per_page = min(int(request.args.get("per_page", 20)), 100)
    role = request.args.get("role")

    query = User.query
    if role:
        query = query.filter_by(role=role)

    paginated = query.order_by(User.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )

    return jsonify({
        "users": [u.to_dict() for u in paginated.items],
        "total": paginated.total,
        "pages": paginated.pages,
        "current_page": page,
    }), 200


@admin_bp.route("/users/<int:user_id>", methods=["GET"])
@jwt_required()
@admin_required
def get_user(user_id):
    user = User.query.get_or_404(user_id)
    return jsonify({"user": user.to_dict()}), 200


@admin_bp.route("/users/<int:user_id>/toggle-status", methods=["PATCH"])
@jwt_required()
@admin_required
def toggle_user_status(user_id):
    user = User.query.get_or_404(user_id)
    user.is_active = not user.is_active
    db.session.commit()
    status = "activated" if user.is_active else "deactivated"
    return jsonify({"message": f"User {status}.", "user": user.to_dict()}), 200


@admin_bp.route("/users/<int:user_id>/role", methods=["PATCH"])
@jwt_required()
@admin_required
def change_user_role(user_id):
    user = User.query.get_or_404(user_id)
    data = request.get_json()
    role = data.get("role")
    if role not in ("user", "admin"):
        return jsonify({"error": "Role must be 'user' or 'admin'."}), 422
    user.role = role
    db.session.commit()
    return jsonify({"message": f"Role updated to {role}.", "user": user.to_dict()}), 200


@admin_bp.route("/users/<int:user_id>", methods=["DELETE"])
@jwt_required()
@admin_required
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    return jsonify({"message": "User deleted."}), 200


@admin_bp.route("/stats", methods=["GET"])
@jwt_required()
@admin_required
def platform_stats():
    total_users = User.query.count()
    active_users = User.query.filter_by(is_active=True).count()
    admin_count = User.query.filter_by(role="admin").count()
    total_notes = Note.query.count()
    archived_notes = Note.query.filter_by(is_archived=True).count()

    return jsonify({
        "users": {
            "total": total_users,
            "active": active_users,
            "admins": admin_count,
        },
        "notes": {
            "total": total_notes,
            "archived": archived_notes,
            "active": total_notes - archived_notes,
        },
    }), 200
