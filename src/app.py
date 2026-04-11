import os
from flask import Flask, request, jsonify, url_for
from flask_migrate import Migrate
from flask_swagger import swagger
from flask_cors import CORS
from utils import APIException, generate_sitemap
from admin import setup_admin
from models import db, User, Character, Planet, Favorite # <--- IMPORTANTE: Importar todos tus modelos

app = Flask(__name__)
app.url_map.strict_slashes = False

# Configuración de la base de datos
db_url = os.getenv("DATABASE_URL")
if db_url is not None:
    app.config['SQLALCHEMY_DATABASE_URI'] = db_url.replace("postgres://", "postgresql://")
else:
    app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:////tmp/test.db"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

MIGRATE = Migrate(app, db)
db.init_app(app)
CORS(app)
setup_admin(app)

# Manejador de errores
@app.errorhandler(APIException)
def handle_invalid_usage(error):
    return jsonify(error.to_dict()), error.status_code

# Generar el sitemap (la página principal con la lista de rutas)
@app.route('/')
def sitemap():
    return generate_sitemap(app)

# --- 1. ENDPOINTS DE PERSONAJES (PEOPLE) ---

@app.route('/people', methods=['GET'])
def get_all_people():
    people = Character.query.all()
    # Convertimos cada objeto de la DB en un diccionario JSON
    return jsonify([p.serialize() for p in people]), 200

@app.route('/people/<int:people_id>', methods=['GET'])
def get_one_person(people_id):
    person = Character.query.get(people_id)
    if not person: 
        return jsonify({"msg": "Personaje no encontrado"}), 404
    return jsonify(person.serialize()), 200

# --- 2. ENDPOINTS DE PLANETAS ---

@app.route('/planets', methods=['GET'])
def get_all_planets():
    planets = Planet.query.all()
    return jsonify([p.serialize() for p in planets]), 200

@app.route('/planets/<int:planet_id>', methods=['GET'])
def get_one_planet(planet_id):
    planet = Planet.query.get(planet_id)
    if not planet: 
        return jsonify({"msg": "Planeta no encontrado"}), 404
    return jsonify(planet.serialize()), 200

# --- 3. ENDPOINTS DE USUARIOS Y FAVORITOS ---

@app.route('/users', methods=['GET'])
def get_all_users():
    users = User.query.all()
    return jsonify([u.serialize() for u in users]), 200

@app.route('/users/favorites', methods=['GET'])
def get_user_favorites():
    # El ejercicio asume que consultamos los favoritos del "usuario actual".
    # Como no hay login, usamos el ID 1 (el primero que creas en el Admin).
    favs = Favorite.query.filter_by(user_id=1).all()
    return jsonify([f.serialize() for f in favs]), 200

# --- 4. ENDPOINTS PARA AÑADIR FAVORITOS (POST) ---

@app.route('/favorite/planet/<int:planet_id>', methods=['POST'])
def add_planet_fav(planet_id):
    # Verificamos si ya existe para no duplicar
    exists = Favorite.query.filter_by(user_id=1, planet_id=planet_id).first()
    if exists: return jsonify({"msg": "Ya es favorito"}), 400
    
    new_fav = Favorite(user_id=1, planet_id=planet_id)
    db.session.add(new_fav)
    db.session.commit()
    return jsonify({"msg": "Planeta añadido a favoritos"}), 200

@app.route('/favorite/people/<int:people_id>', methods=['POST'])
def add_people_fav(people_id):
    exists = Favorite.query.filter_by(user_id=1, character_id=people_id).first()
    if exists: return jsonify({"msg": "Ya es favorito"}), 400
    
    new_fav = Favorite(user_id=1, character_id=people_id)
    db.session.add(new_fav)
    db.session.commit()
    return jsonify({"msg": "Personaje añadido a favoritos"}), 200

# --- 5. ENDPOINTS PARA ELIMINAR FAVORITOS (DELETE) ---

@app.route('/favorite/planet/<int:planet_id>', methods=['DELETE'])
def delete_planet_fav(planet_id):
    fav = Favorite.query.filter_by(user_id=1, planet_id=planet_id).first()
    if not fav: 
        return jsonify({"msg": "No se encontró el favorito"}), 404
    db.session.delete(fav)
    db.session.commit()
    return jsonify({"msg": "Planeta eliminado de favoritos"}), 200

@app.route('/favorite/people/<int:people_id>', methods=['DELETE'])
def delete_people_fav(people_id):
    fav = Favorite.query.filter_by(user_id=1, character_id=people_id).first()
    if not fav: 
        return jsonify({"msg": "No se encontró el favorito"}), 404
    db.session.delete(fav)
    db.session.commit()
    return jsonify({"msg": "Personaje eliminado de favoritos"}), 200

# Ejecución del servidor
if __name__ == '__main__':
    PORT = int(os.environ.get('PORT', 3000))
    app.run(host='0.0.0.0', port=PORT, debug=False)