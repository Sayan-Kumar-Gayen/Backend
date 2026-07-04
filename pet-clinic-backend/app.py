from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS

app = Flask(__name__)
CORS(app) # Allows React to communicate with Flask

# SQLite Database Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///pet_clinic.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Database Models
class Pet(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    species = db.Column(db.String(50), nullable=False)
    owner = db.Column(db.String(100), nullable=False)
    status = db.Column(db.String(50), default="Healthy")

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "species": self.species,
            "owner": self.owner,
            "status": self.status
        }

# Initialize Database and seed some data
with app.app_context():
    db.create_all()
    if not Pet.query.first():
        db.session.add_all([
            Pet(name="Buddy", species="Dog", owner="Alice", status="Checked In"),
            Pet(name="Whiskers", species="Cat", owner="Bob", status="In Surgery")
        ])
        db.session.commit()

# --- API ROUTES ---

# Get all pets
@app.route('/api/pets', methods=['GET'])
def get_pets():
    pets = Pet.query.all()
    return jsonify([pet.to_dict() for pet in pets])

# Add a new pet
@app.route('/api/pets', methods=['POST'])
def add_pet():
    data = request.json
    if not data or not all(k in data for k in ('name', 'species', 'owner')):
        return jsonify({"error": "Missing required fields"}), 400
    
    new_pet = Pet(
        name=data['name'],
        species=data['species'],
        owner=data['owner'],
        status=data.get('status', 'Healthy')
    )
    db.session.add(new_pet)
    db.session.commit()
    return jsonify(new_pet.to_dict()), 201

# Delete a pet record
@app.route('/api/pets/<int:id>', methods=['DELETE'])
def delete_pet(id):
    pet = Pet.query.get_or_404(id)
    db.session.delete(pet)
    db.session.commit()
    return jsonify({"message": "Pet record deleted successfully"})

if __name__ == '__main__':
    app.run(debug=True, port=5000)