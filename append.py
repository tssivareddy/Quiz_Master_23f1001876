from app import app, db
from models import User
import bcrypt

with app.app_context():
    hashed_password = bcrypt.hashpw(b'adminpassword', bcrypt.gensalt())
    admin_user = User(
        username='admin',
        email='admin@example.com',
        password=hashed_password,
        full_name='Admin User',
        role='admin'
    )

    db.session.add(admin_user)
    db.session.commit()
    print("Admin user created successfully!")