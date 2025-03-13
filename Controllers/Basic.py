from .login_controller import register_login_routes
from .admin_controller import register_admin_routes
from .user_controller import register_user_routes
from .quiz_controller import register_quiz_routes

def register_routes(app, api):
    register_login_routes(app)
    register_user_routes(app, api)
    register_admin_routes(app)
    register_quiz_routes(app)
