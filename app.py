from flask import Flask
from flask_login import LoginManager
from models import db, User
from flask_migrate import Migrate
from flask_restful import Api

# from Controllers.login_controller import register_login_routes
# from Controllers.quiz_controller import register_quiz_routes
# from Controllers.admin_controller import register_admin_routes
# from Controllers.user_controller import register_user_routes
from Controllers.Basic import register_routes

app = Flask(__name__)
app.config['SECRET_KEY'] = 'projecti92392379bbfb'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
migrate = Migrate(app, db)
api = Api(app)

# app.config['MAIL_SERVER'] = 'smtp.example.com' 
# app.config['MAIL_PORT'] = 587 
# app.config['MAIL_USE_TLS'] = True
# app.config['MAIL_USE_SSL'] = False

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

register_routes(app, api)

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)