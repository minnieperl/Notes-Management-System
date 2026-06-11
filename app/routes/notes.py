from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.note import Note, Tag
from app.utils.validators import validate_note, active_user_required

notes_bp = Blueprint("notes", __name__)


def get_or_create_tags(tag_names):
    tags = []
    for name in tag_names:
        name = name.strip().lower()
        if not name:
            continue
        tag = Tag.query.filter_by(name=name).first()
        if not tag:
            tag = Tag(name=name)
            db.session.add(tag)
        tags.append(tag)
    return tags


@notes_bp.route("", methods=["GET"])
@jwt_required()
@active_user_required
def get_notes():
    user_id = get_jwt_identity()

    category = request.args.get("category")
    search = request.args.get("search")
    is_archived = request.args.get("archived", "false").lower() == "true"
    page = int(request.args.get("page", 1))
    per_page = min(int(request.args.get("per_page", 10)), 50)

    query = Note.query.filter_by(user_id=user_id, is_archived=is_archived)

    if category:
        query = query.filter_by(category=category)
    if search:
        query = query.filter(
            Note.title.ilike(f"%{search}%") | Note.content.ilike(f"%{search}%")
        )

    query = query.order_by(Note.is_pinned.desc(), Note.updated_at.desc())
    paginated = query.paginate(page=page, per_page=per_page, error_out=False)

    return jsonify({
        "notes": [n.to_dict(include_content=False) for n in paginated.items],
        "total": paginated.total,
        "pages": paginated.pages,
        "current_page": page,
    }), 200


@notes_bp.route("/<int:note_id>", methods=["GET"])
@jwt_required()
@active_user_required
def get_note(note_id):
    user_id = get_jwt_identity()
    note = Note.query.filter_by(id=note_id, user_id=user_id).first_or_404()
    return jsonify({"note": note.to_dict()}), 200


@notes_bp.route("", methods=["POST"])
@jwt_required()
@active_user_required
def create_note():
    user_id = get_jwt_identity()
    data = request.get_json()
    if not data:
        return jsonify({"error": "Request body must be JSON."}), 400

    errors = validate_note(data)
    if errors:
        return jsonify({"errors": errors}), 422

    note = Note(
        title=data["title"].strip(),
        content=data["content"].strip(),
        category=data.get("category", "general"),
        is_pinned=data.get("is_pinned", False),
        user_id=user_id,
    )

    tag_names = data.get("tags", [])
    if tag_names:
        note.tags = get_or_create_tags(tag_names)

    db.session.add(note)
    db.session.commit()
    return jsonify({"message": "Note created.", "note": note.to_dict()}), 201


@notes_bp.route("/<int:note_id>", methods=["PUT"])
@jwt_required()
@active_user_required
def update_note(note_id):
    user_id = get_jwt_identity()
    note = Note.query.filter_by(id=note_id, user_id=user_id).first_or_404()
    data = request.get_json()
    if not data:
        return jsonify({"error": "Request body must be JSON."}), 400

    errors = validate_note(data)
    if errors:
        return jsonify({"errors": errors}), 422

    note.title = data["title"].strip()
    note.content = data["content"].strip()
    note.category = data.get("category", note.category)
    note.is_pinned = data.get("is_pinned", note.is_pinned)

    tag_names = data.get("tags")
    if tag_names is not None:
        note.tags = get_or_create_tags(tag_names)

    db.session.commit()
    return jsonify({"message": "Note updated.", "note": note.to_dict()}), 200


@notes_bp.route("/<int:note_id>", methods=["DELETE"])
@jwt_required()
@active_user_required
def delete_note(note_id):
    user_id = get_jwt_identity()
    note = Note.query.filter_by(id=note_id, user_id=user_id).first_or_404()
    db.session.delete(note)
    db.session.commit()
    return jsonify({"message": "Note deleted."}), 200


@notes_bp.route("/<int:note_id>/archive", methods=["PATCH"])
@jwt_required()
@active_user_required
def toggle_archive(note_id):
    user_id = get_jwt_identity()
    note = Note.query.filter_by(id=note_id, user_id=user_id).first_or_404()
    note.is_archived = not note.is_archived
    db.session.commit()
    status = "archived" if note.is_archived else "unarchived"
    return jsonify({"message": f"Note {status}.", "note": note.to_dict()}), 200


@notes_bp.route("/<int:note_id>/pin", methods=["PATCH"])
@jwt_required()
@active_user_required
def toggle_pin(note_id):
    user_id = get_jwt_identity()
    note = Note.query.filter_by(id=note_id, user_id=user_id).first_or_404()
    note.is_pinned = not note.is_pinned
    db.session.commit()
    status = "pinned" if note.is_pinned else "unpinned"
    return jsonify({"message": f"Note {status}.", "note": note.to_dict()}), 200
