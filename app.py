import os
from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename
from werkzeug.exceptions import RequestEntityTooLarge

app = Flask(__name__)

UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'txt', 'md', 'json'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def allowed_file(filename: str) -> bool:
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/health')
def health():
    return jsonify(status='ok')


@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify(error='No file part in the request'), 400

    file = request.files['file']

    if file.filename == '':
        return jsonify(error='No file selected for uploading'), 400

    if not allowed_file(file.filename):
        return jsonify(error='File type not allowed. Use PNG, JPG, JPEG, GIF, TXT, MD, or JSON.'), 400

    filename = secure_filename(file.filename)
    save_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(save_path)

    return jsonify(
        message='File successfully uploaded',
        filename=filename,
        path=f'uploads/{filename}',
        size=os.path.getsize(save_path),
    ), 201


@app.errorhandler(RequestEntityTooLarge)
def handle_large_file(_error):
    return jsonify(error='File too large. Max size is 16 MB.'), 413


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000, debug=True)
