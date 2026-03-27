import os
from flask import Flask, render_template, request, jsonify, send_from_directory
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


@app.route('/api/uploads')
def list_uploads():
    files = []
    for name in sorted(os.listdir(app.config['UPLOAD_FOLDER']), reverse=True):
        path = os.path.join(app.config['UPLOAD_FOLDER'], name)
        if os.path.isfile(path):
            stat = os.stat(path)
            files.append({
                'name': name,
                'size': stat.st_size,
                'url': f'/uploads/{name}',
                'modified': int(stat.st_mtime),
            })
    return jsonify(files=files)


@app.route('/uploads/<path:filename>')
def serve_upload(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)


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


@app.route('/api/uploads/<path:filename>', methods=['DELETE'])
def delete_upload(filename):
    safe_name = secure_filename(filename)
    if not safe_name or safe_name != filename:
        return jsonify(error='Invalid filename'), 400

    path = os.path.join(app.config['UPLOAD_FOLDER'], safe_name)
    if not os.path.isfile(path):
        return jsonify(error='File not found'), 404

    os.remove(path)
    return jsonify(message='File deleted', filename=safe_name)


@app.errorhandler(RequestEntityTooLarge)
def handle_large_file(_error):
    return jsonify(error='File too large. Max size is 16 MB.'), 413


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000, debug=True)
