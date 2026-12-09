"""CodeCraftHub: local educational REST API with JSON persistence."""
import json
import os
from datetime import date, datetime, timezone
from pathlib import Path
from threading import Lock
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

STATUSES = ('Not Started', 'In Progress', 'Completed')
FIELDS = ('name', 'description', 'target_completion_date', 'status')
ROOT = Path(__file__).resolve().parent


def validate(data):
    if not isinstance(data, dict):
        return None, 'A JSON object is required.'
    result = {}
    for key in FIELDS:
        value = data.get(key)
        if not isinstance(value, str) or not value.strip():
            return None, f'{key} is required.'
        result[key] = value.strip()
    if len(result['name']) > 160 or len(result['description']) > 4000:
        return None, 'Name must be at most 160 characters and description at most 4000.'
    if result['status'] not in STATUSES:
        return None, 'Status must be Not Started, In Progress, or Completed.'
    try:
        value = result['target_completion_date']
        if date.fromisoformat(value).isoformat() != value:
            raise ValueError
    except ValueError:
        return None, 'Use a valid YYYY-MM-DD target_completion_date.'
    return result, None


def create_app(data_file=None):
    app = Flask(__name__, static_folder=None)
    app.config['MAX_CONTENT_LENGTH'] = 64 * 1024
    CORS(app, resources={r'/api/*': {'origins': '*'}})
    file = Path(data_file or os.environ.get('COURSES_FILE', ROOT / 'courses.json'))
    lock = Lock()

    def load():
        if not file.exists():
            return []
        courses = json.loads(file.read_text(encoding='utf-8'))
        if not isinstance(courses, list):
            raise ValueError('Course storage must contain an array.')
        return courses

    def save(courses):
        file.parent.mkdir(parents=True, exist_ok=True)
        temp = file.with_suffix(file.suffix + '.tmp')
        temp.write_text(json.dumps(courses, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
        temp.replace(file)

    def error(message, status):
        return jsonify(error=message), status

    @app.get('/')
    def dashboard():
        return send_from_directory(ROOT, 'index.html')

    @app.route('/api/courses', methods=['GET', 'POST'])
    def collection():
        with lock:
            courses = load()
            if request.method == 'GET':
                q = request.args.get('q', '').strip().casefold()
                return jsonify([c for c in courses if q in (c['name'] + ' ' + c['description']).casefold()])
            data, message = validate(request.get_json(silent=True))
            if message:
                return error(message, 400)
            data.update(id=max((c['id'] for c in courses), default=0) + 1,
                        created_at=datetime.now(timezone.utc).isoformat())
            courses.append(data)
            save(courses)
            return jsonify(data), 201

    @app.route('/api/courses/<int:course_id>', methods=['GET', 'PUT', 'DELETE'])
    def item(course_id):
        with lock:
            courses = load()
            course = next((c for c in courses if c['id'] == course_id), None)
            if course is None:
                return error('Course not found.', 404)
            if request.method == 'GET':
                return jsonify(course)
            if request.method == 'DELETE':
                courses.remove(course)
                save(courses)
                return jsonify(message='Course deleted successfully.')
            data, message = validate(request.get_json(silent=True))
            if message:
                return error(message, 400)
            course.update(data)
            save(courses)
            return jsonify(course)

    @app.get('/api/courses/stats')
    @app.get('/api/stats')
    def stats():
        with lock:
            courses = load()
            return jsonify(total=len(courses), by_status={s: sum(c['status'] == s for c in courses) for s in STATUSES})

    @app.errorhandler(404)
    def not_found(exc):
        return error('Resource not found.', 404)

    @app.errorhandler(405)
    def wrong_method(exc):
        return error('Method not allowed.', 405)

    @app.errorhandler(413)
    def too_large(exc):
        return error('Request body too large.', 413)

    @app.errorhandler(500)
    def internal_error(exc):
        return error('Internal server error.', 500)

    return app


app = create_app()
if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000)
