from app import create_app
from extensions import db, bcrypt
from models import User

app = create_app()
with app.app_context():
    user = User.query.filter_by(email='test@example.com').first()
    if not user:
        hashed_pass = bcrypt.generate_password_hash('test123').decode('utf-8')
        new_user = User(username='test', email='test@example.com', password_hash=hashed_pass)
        db.session.add(new_user)
        db.session.commit()
        print('✅ Test account created')
    else:
        print('✅ Account already exists')
    print('📧 Email: test@example.com')
    print('🔑 Password: test123')
