import os
import base64
from flask import Flask, render_template, request, jsonify, send_file
from product_compositor import create_composite_image
from werkzeug.utils import secure_filename
import uuid
from io import BytesIO
from PIL import Image

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['OUTPUT_FOLDER'] = 'outputs'

# Create necessary folders
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)

# Store session data (in production, use proper session management)
sessions = {}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_images():
    """Handle image uploads from file input, drag-drop, or paste"""
    if 'images' not in request.files and 'image_data' not in request.form:
        return jsonify({'error': 'No images provided'}), 400

    session_id = request.form.get('session_id')
    if not session_id:
        session_id = str(uuid.uuid4())

    # Initialize session if it doesn't exist
    if session_id not in sessions:
        sessions[session_id] = []

    uploaded_images = []

    # Handle file uploads (drag-drop and file input)
    if 'images' in request.files:
        files = request.files.getlist('images')
        for file in files:
            if file and file.filename.lower().endswith('.png'):
                # Generate unique filename
                filename = f"{uuid.uuid4()}.png"
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)

                sessions[session_id].append(filepath)
                uploaded_images.append({
                    'id': filename,
                    'url': f'/preview/{filename}'
                })

    # Handle paste (base64 image data)
    if 'image_data' in request.form:
        image_data = request.form['image_data']
        # Remove data URL prefix if present
        if ',' in image_data:
            image_data = image_data.split(',')[1]

        # Decode base64
        image_bytes = base64.b64decode(image_data)
        img = Image.open(BytesIO(image_bytes))

        # Convert to PNG and save
        filename = f"{uuid.uuid4()}.png"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        img.save(filepath, 'PNG')

        sessions[session_id].append(filepath)
        uploaded_images.append({
            'id': filename,
            'url': f'/preview/{filename}'
        })

    return jsonify({
        'session_id': session_id,
        'images': uploaded_images,
        'total_count': len(sessions[session_id])
    })

@app.route('/preview/<filename>')
def preview_image(filename):
    """Serve preview images"""
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    if os.path.exists(filepath):
        return send_file(filepath, mimetype='image/png')
    return '', 404

@app.route('/remove', methods=['POST'])
def remove_image():
    """Remove an image from the session"""
    data = request.get_json()
    session_id = data.get('session_id')
    image_id = data.get('image_id')

    if not session_id or session_id not in sessions:
        return jsonify({'error': 'Invalid session'}), 400

    # Find and remove the image
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], image_id)

    # Normalize path for comparison (handle Windows/Unix differences)
    normalized_filepath = os.path.normpath(filepath)
    normalized_sessions = [os.path.normpath(p) for p in sessions[session_id]]

    if normalized_filepath in normalized_sessions:
        # Find the original path in the session and remove it
        for i, session_path in enumerate(sessions[session_id]):
            if os.path.normpath(session_path) == normalized_filepath:
                sessions[session_id].pop(i)
                break

        # Delete the file
        if os.path.exists(filepath):
            os.remove(filepath)

    return jsonify({
        'success': True,
        'total_count': len(sessions[session_id])
    })

@app.route('/composite', methods=['POST'])
def create_composite():
    """Create the composite image"""
    data = request.get_json()
    session_id = data.get('session_id')

    if not session_id or session_id not in sessions:
        return jsonify({'error': 'Invalid session'}), 400

    image_paths = sessions[session_id]

    if not (2 <= len(image_paths) <= 10):
        return jsonify({'error': f'Please provide 2-10 images. Currently have {len(image_paths)}'}), 400

    # Generate output filename
    output_filename = f"composite_{session_id}.png"
    output_path = os.path.join(app.config['OUTPUT_FOLDER'], output_filename)

    try:
        # Create the composite
        create_composite_image(image_paths, output_path)

        return jsonify({
            'success': True,
            'image_url': f'/output/{output_filename}',
            'download_url': f'/download/{output_filename}'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/output/<filename>')
def output_image(filename):
    """Serve the composite output image"""
    filepath = os.path.join(app.config['OUTPUT_FOLDER'], filename)
    if os.path.exists(filepath):
        return send_file(filepath, mimetype='image/png')
    return '', 404

@app.route('/download/<filename>')
def download_image(filename):
    """Download the composite image"""
    filepath = os.path.join(app.config['OUTPUT_FOLDER'], filename)
    if os.path.exists(filepath):
        return send_file(filepath, mimetype='image/png', as_attachment=True, download_name='composite_output.png')
    return '', 404

@app.route('/clear', methods=['POST'])
def clear_session():
    """Clear all images from session"""
    data = request.get_json()
    session_id = data.get('session_id')

    if session_id and session_id in sessions:
        # Delete all files
        for filepath in sessions[session_id]:
            if os.path.exists(filepath):
                os.remove(filepath)
        sessions[session_id] = []

    return jsonify({'success': True})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
