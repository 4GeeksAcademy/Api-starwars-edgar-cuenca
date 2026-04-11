import os
from flask_admin import Admin
from models import db, User, Character, Planet, Favorite
from flask_admin.contrib.sqla import ModelView


class MyModelView(ModelView):
    column_display_pk = True  # Muestra el ID primario
    form_columns = ['user_id', 'planet_id', 'character_id'] # Fuerza a mostrar estos campos

def setup_admin(app):
    app.secret_key = os.environ.get('FLASK_APP_KEY', 'sample key')
    app.config['FLASK_ADMIN_SWATCH'] = 'cerulean'
    admin = Admin(app, name='4Geeks Admin', template_mode='bootstrap3')

    admin.add_view(ModelView(User, db.session))
    admin.add_view(ModelView(Character, db.session))
    admin.add_view(ModelView(Planet, db.session))
    
    admin.add_view(MyModelView(Favorite, db.session))