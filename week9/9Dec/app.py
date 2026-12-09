from flask import Flask, request, jsonify
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity, get_jwt
from models import db, User, BookRequest

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///library.db'
app.config['JWT_SECRET_KEY'] = 'super-secret-key'

db.init_app(app)
jwt = JWTManager(app)

with app.app_context():
    db.create_all()


# ---------- API Index ----------

@app.route('/', methods=['GET'])
def home():
    return jsonify({
        'message': 'Library API is running',
        'endpoints': {
            'register': 'POST /register',
            'login': 'POST /login',
            'request_book': 'POST /request-book (JWT required)',
            'export_report': 'GET /export-report (JWT required)',
            'run_example_tasks': 'POST /run-example-tasks'
        }
    }), 200

# ---------- Auth Routes ----------

@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    user = User(
        username=data['username'],
        email=data['email'],
        password=data['password'],
        role=data.get('role', 'user')
    )
    db.session.add(user)
    db.session.commit()
    return jsonify({'msg': 'User registered'}), 201

@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    user = User.query.filter_by(username=data['username'], password=data['password']).first()
    if not user:
        return jsonify({'msg': 'Invalid credentials'}), 401
    token = create_access_token(identity=str(user.id), additional_claims={'role': user.role})
    return jsonify({'access_token': token}), 200

# ---------- Book Request Routes ----------

@app.route('/run-example-tasks', methods=['POST'])
def run_example_tasks():
    data = request.get_json(silent=True) or {}
    name = data.get('name', 'Alice')
    first_number = data.get('first_number', 3)
    second_number = data.get('second_number', 5)

    from tasks import add_numbers, greet_user

    greeting_task = greet_user.delay(name)
    addition_task = add_numbers.delay(first_number, second_number)

    return jsonify({
        'msg': 'Two Celery tasks were queued.',
        'task_ids': [greeting_task.id, addition_task.id]
    }), 202

@app.route('/request-book', methods=['POST'])
@jwt_required()
def request_book():
    data = request.get_json()
    user_id = int(get_jwt_identity())
    req = BookRequest(user_id=user_id, book_name=data['book_name'])
    db.session.add(req)
    db.session.commit()
    return jsonify({'msg': 'Book requested'}), 201

# ---------- Trigger Export (Async Task) ----------

@app.route('/export-report', methods=['GET'])
@jwt_required()
def export_report():
    user_id = int(get_jwt_identity())

    # Import here to avoid circular imports
    from tasks import generate_user_report

    # .delay() sends the task to Celery worker in background
    task = generate_user_report.delay(user_id)

    return jsonify({
        'msg': 'Report is being generated.',
        'task_id': task.id
    }), 202

if __name__ == '__main__':
    app.run(debug=True)
