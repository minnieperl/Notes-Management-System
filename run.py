import os
from app import create_app, db
from app.models.user import User
from app.models.note import Note, Tag

app = create_app(os.getenv("FLASK_ENV", "development"))


@app.cli.command("init-db")
def init_db():
    """Create all database tables."""
    with app.app_context():
        db.create_all()
        print("Database tables created.")


@app.cli.command("seed-admin")
def seed_admin():
    """Create a default admin user."""
    with app.app_context():
        if User.query.filter_by(email="admin@notes.com").first():
            print("Admin already exists.")
            return
        admin = User(username="admin", email="admin@notes.com", role="admin")
        admin.set_password("Admin@1234")
        db.session.add(admin)
        db.session.commit()
        print("Admin user created: admin@notes.com / Admin@1234")


@app.shell_context_processor
def make_shell_context():
    return {"db": db, "User": User, "Note": Note, "Tag": Tag}


if __name__ == "__main__":
    app.run(debug=True)
