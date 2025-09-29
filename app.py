from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_restful import Api, Resource, reqparse, fields, marshal_with, abort

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
db = SQLAlchemy(app)
api = Api(app)

# ---------- Modèle ----------
class UserModel(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)

    def __repr__(self):
        return f'User(name={self.name}, email={self.email})'

# ---------- Validation requêtes ----------
user_put_args = reqparse.RequestParser()
user_put_args.add_argument("name", type=str, help="Name can't be blank", required=True)
user_put_args.add_argument("email", type=str, help="Email can't be blank", required=True)

userFields = {
    'id': fields.Integer,
    'name': fields.String,
    'email': fields.String  
}

# ---------- Ressource REST (liste + ajout) ----------
class UserListResource(Resource):
    @marshal_with(userFields)
    def get(self):
        users = UserModel.query.all()
        return users
    
    @marshal_with(userFields)
    def post(self):
        args = user_put_args.parse_args()
        user = UserModel(name=args['name'], email=args['email'])
        db.session.add(user)
        db.session.commit()
        return user, 201

# ---------- Ressource REST (un seul utilisateur) ----------
class UserResource(Resource):
    @marshal_with(userFields)
    def get(self, user_id):
        user = UserModel.query.get(user_id)
        if not user:
            abort(404, message="User not found")
        return user
    
    @marshal_with(userFields)
    def put(self, user_id):
        args = user_put_args.parse_args()
        user = UserModel.query.get(user_id)
        if not user:
            abort(404, message="User not found")
        user.name = args['name']
        user.email = args['email']
        db.session.commit()
        return user, 200

    def delete(self, user_id):
        user = UserModel.query.get(user_id)
        if not user:
            abort(404, message="User not found")
        db.session.delete(user)
        db.session.commit()
        return {"message": "User deleted"}, 200

# ---------- Ajout des routes ----------
api.add_resource(UserListResource, "/app/user/")          # GET liste + POST
api.add_resource(UserResource, "/app/user/<int:user_id>") # GET, PUT, DELETE par id

# ---------- Route classique Flask ----------
@app.route('/')
def home():
    return "<h1>flask Rest api</h1>"

if __name__ == '__main__':
    with app.app_context():
        db.create_all()  # ✅ Création des tables si elles n’existent pas
    app.run(debug=True)
