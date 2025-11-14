import os
import base64
from flask import Flask, render_template, request, jsonify, send_file
from product_compositor import create_composite_image, create_custom_composite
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
# Structure: {session_id: {'images': [...], 'metadata': {...}, 'composite_path': '...'}}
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
        sessions[session_id] = {'images': [], 'metadata': None, 'composite_path': None}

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

                sessions[session_id]['images'].append(filepath)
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

        sessions[session_id]['images'].append(filepath)
        uploaded_images.append({
            'id': filename,
            'url': f'/preview/{filename}'
        })

    return jsonify({
        'session_id': session_id,
        'images': uploaded_images,
        'total_count': len(sessions[session_id]['images'])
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
    normalized_sessions = [os.path.normpath(p) for p in sessions[session_id]['images']]

    if normalized_filepath in normalized_sessions:
        # Find the original path in the session and remove it
        for i, session_path in enumerate(sessions[session_id]['images']):
            if os.path.normpath(session_path) == normalized_filepath:
                sessions[session_id]['images'].pop(i)
                break

        # Delete the file
        if os.path.exists(filepath):
            os.remove(filepath)

    return jsonify({
        'success': True,
        'total_count': len(sessions[session_id]['images'])
    })

@app.route('/composite', methods=['POST'])
def create_composite():
    """Create the composite image"""
    data = request.get_json()
    session_id = data.get('session_id')

    if not session_id or session_id not in sessions:
        return jsonify({'error': 'Invalid session'}), 400

    image_paths = sessions[session_id]['images']

    if not (2 <= len(image_paths) <= 10):
        return jsonify({'error': f'Please provide 2-10 images. Currently have {len(image_paths)}'}), 400

    # Generate output filename
    output_filename = f"composite_{session_id}.png"
    output_path = os.path.join(app.config['OUTPUT_FOLDER'], output_filename)

    try:
        # Create the composite with metadata
        metadata = create_composite_image(image_paths, output_path, return_metadata=True)

        # Store metadata and composite path in session for editing
        sessions[session_id]['metadata'] = metadata
        sessions[session_id]['composite_path'] = output_path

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
        for filepath in sessions[session_id]['images']:
            if os.path.exists(filepath):
                os.remove(filepath)

        # Delete composite if exists
        if sessions[session_id]['composite_path'] and os.path.exists(sessions[session_id]['composite_path']):
            os.remove(sessions[session_id]['composite_path'])

        sessions[session_id] = {'images': [], 'metadata': None, 'composite_path': None}

    return jsonify({'success': True})

@app.route('/get-editor-data', methods=['POST'])
def get_editor_data():
    """Get composite metadata for editor"""
    data = request.get_json()
    session_id = data.get('session_id')

    if not session_id or session_id not in sessions:
        return jsonify({'error': 'Invalid session'}), 400

    metadata = sessions[session_id].get('metadata')
    composite_path = sessions[session_id].get('composite_path')

    if not metadata or not composite_path:
        return jsonify({'error': 'No composite found. Please create a composite first.'}), 400

    # Convert metadata to include preview URLs
    images_data = []
    for img_meta in metadata.get('images', []):
        # Get filename from path
        filename = os.path.basename(img_meta['original_path'])
        images_data.append({
            'original_path': img_meta['original_path'],
            'preview_url': f'/preview/{filename}',
            'x': img_meta['x'],
            'y': img_meta['y'],
            'width': img_meta['width'],
            'height': img_meta['height'],
            'rotation': img_meta['rotation'],
            'z_index': img_meta['z_index'],
            'origin_x': img_meta.get('origin_x', 'left'),
            'origin_y': img_meta.get('origin_y', 'top')
        })

    # Get composite filename for display
    composite_filename = os.path.basename(composite_path)

    return jsonify({
        'success': True,
        'composite_url': f'/output/{composite_filename}',
        'images': images_data,
        'canvas_size': metadata.get('canvas_size', [1000, 1000])
    })

@app.route('/save-edited-composite', methods=['POST'])
def save_edited_composite():
    """Save edited composite with custom transformations"""
    data = request.get_json()
    session_id = data.get('session_id')
    transformations = data.get('transformations', [])

    if not session_id or session_id not in sessions:
        return jsonify({'error': 'Invalid session'}), 400

    if not transformations:
        return jsonify({'error': 'No transformations provided'}), 400

    image_paths = sessions[session_id]['images']

    # Generate new output filename
    output_filename = f"composite_{session_id}_edited.png"
    output_path = os.path.join(app.config['OUTPUT_FOLDER'], output_filename)

    try:
        # Create custom composite with user transformations
        create_custom_composite(image_paths, transformations, output_path)

        # Update session with new composite path AND new metadata
        # So that clicking "Edit" again will load the edited version
        sessions[session_id]['composite_path'] = output_path

        # Update metadata to reflect the edited state
        if sessions[session_id]['metadata']:
            # Normalize transformations to match metadata structure
            normalized_images = []
            for transform in transformations:
                normalized_images.append({
                    'original_path': transform['image_id'],  # image_id is the path
                    'x': transform['x'],
                    'y': transform['y'],
                    'width': transform['width'],
                    'height': transform['height'],
                    'rotation': transform['rotation'],
                    'z_index': transform['z_index'],
                    'origin_x': transform.get('origin_x', 'left'),
                    'origin_y': transform.get('origin_y', 'top')
                })

            # Keep canvas_size, update images with new transformations
            sessions[session_id]['metadata']['images'] = normalized_images

        return jsonify({
            'success': True,
            'image_url': f'/output/{output_filename}',
            'download_url': f'/download/{output_filename}'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
