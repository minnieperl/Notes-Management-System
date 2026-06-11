from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy import func, extract
from datetime import datetime, date
from app import db
from app.models.note import Note
from app.utils.validators import active_user_required

reports_bp = Blueprint("reports", __name__)


@reports_bp.route("/summary", methods=["GET"])
@jwt_required()
@active_user_required
def user_summary():
    user_id = get_jwt_identity()

    total = Note.query.filter_by(user_id=user_id).count()
    active = Note.query.filter_by(user_id=user_id, is_archived=False).count()
    archived = Note.query.filter_by(user_id=user_id, is_archived=True).count()
    pinned = Note.query.filter_by(user_id=user_id, is_pinned=True).count()

    return jsonify({
        "total_notes": total,
        "active_notes": active,
        "archived_notes": archived,
        "pinned_notes": pinned,
    }), 200


@reports_bp.route("/by-category", methods=["GET"])
@jwt_required()
@active_user_required
def notes_by_category():
    user_id = get_jwt_identity()

    results = (
        db.session.query(Note.category, func.count(Note.id).label("count"))
        .filter_by(user_id=user_id)
        .group_by(Note.category)
        .all()
    )

    return jsonify({
        "by_category": [
            {"category": row.category, "count": row.count} for row in results
        ]
    }), 200


@reports_bp.route("/monthly", methods=["GET"])
@jwt_required()
@active_user_required
def monthly_report():
    user_id = get_jwt_identity()
    year = int(request.args.get("year", datetime.utcnow().year))

    results = (
        db.session.query(
            extract("month", Note.created_at).label("month"),
            func.count(Note.id).label("count"),
        )
        .filter(
            Note.user_id == user_id,
            extract("year", Note.created_at) == year,
        )
        .group_by("month")
        .order_by("month")
        .all()
    )

    MONTH_NAMES = [
        "", "Jan", "Feb", "Mar", "Apr", "May", "Jun",
        "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"
    ]

    monthly_data = {i: 0 for i in range(1, 13)}
    for row in results:
        monthly_data[int(row.month)] = row.count

    return jsonify({
        "year": year,
        "monthly_breakdown": [
            {"month": MONTH_NAMES[m], "month_number": m, "count": monthly_data[m]}
            for m in range(1, 13)
        ],
        "total_for_year": sum(monthly_data.values()),
    }), 200


@reports_bp.route("/activity", methods=["GET"])
@jwt_required()
@active_user_required
def recent_activity():
    user_id = get_jwt_identity()
    limit = min(int(request.args.get("limit", 5)), 20)

    recent_notes = (
        Note.query.filter_by(user_id=user_id)
        .order_by(Note.updated_at.desc())
        .limit(limit)
        .all()
    )

    return jsonify({
        "recent_notes": [n.to_dict(include_content=False) for n in recent_notes]
    }), 200
