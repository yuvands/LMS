from flask import Flask
from flask_mysqldb import MySQL
from config import Config

# Globally accessible MySQL instance
mysql = MySQL()

def create_app(config_class=Config):
    """
    Flask application factory pattern.
    """
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize extensions
    mysql.init_app(app)

    # Register blueprints or import routes
    with app.app_context():
        from . import routes
        
        # You could register blueprints here if you had them
        # app.register_blueprint(main_blueprint)

    return app
