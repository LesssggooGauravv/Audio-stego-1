from flask import Flask, render_template, request, send_file, jsonify
from werkzeug.utils import secure_filename
import os
from io import BytesIO
import stego_core

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size

ALLOWED_AUDIO = {'wav'}


def allowed_audio_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_AUDIO


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/embed', methods=['POST'])
def embed():
    try:
        # Validate files
        if 'audio_file' not in request.files or 'secret_file' not in request.files:
            return jsonify({'error': 'Missing files'}), 400
        
        audio_file = request.files['audio_file']
        secret_file = request.files['secret_file']
        
        if audio_file.filename == '' or secret_file.filename == '':
            return jsonify({'error': 'No files selected'}), 400
        
        if not allowed_audio_file(audio_file.filename):
            return jsonify({'error': 'Only .wav files are supported'}), 400
        
        # Read files
        audio_data = audio_file.read()
        secret_data = secret_file.read()
        secret_ext = os.path.splitext(secret_file.filename)[1]
        
        # Load audio
        audioInt, Fs = stego_core.load_audio(audio_data)
        
        # Prepare payload
        payload, fileSize, extension = stego_core.prepare_payload(secret_data, secret_ext)
        
        # Check capacity
        has_capacity, info = stego_core.check_capacity(audioInt, payload, Fs)
        
        if not has_capacity:
            return jsonify({
                'error': 'Insufficient audio capacity',
                'details': info
            }), 400
        
        # Embed
        audioIntLSB = stego_core.embed_lsb(audioInt, payload)
        
        # Create stego audio
        stego_data = stego_core.create_stego_audio(audioIntLSB, Fs)
        
        # Return file
        return send_file(
            BytesIO(stego_data),
            mimetype='audio/wav',
            as_attachment=True,
            download_name='stego.wav'
        )
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/extract', methods=['POST'])
def extract():
    try:
        # Validate file
        if 'stego_file' not in request.files:
            return jsonify({'error': 'Missing stego file'}), 400
        
        stego_file = request.files['stego_file']
        
        if stego_file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_audio_file(stego_file.filename):
            return jsonify({'error': 'Only .wav files are supported'}), 400
        
        # Read file
        stego_data = stego_file.read()
        
        # Load audio
        stegoInt, Fs = stego_core.load_audio(stego_data)
        
        # Extract payload
        recovered_data, extension = stego_core.extract_payload(stegoInt)
        
        # Determine MIME type
        mime_types = {
            '.txt': 'text/plain',
            '.pdf': 'application/pdf',
            '.jpg': 'image/jpeg',
            '.jpeg': 'image/jpeg',
            '.png': 'image/png',
            '.zip': 'application/zip',
        }
        mime_type = mime_types.get(extension, 'application/octet-stream')
        
        # Return recovered file
        return send_file(
            BytesIO(recovered_data),
            mimetype=mime_type,
            as_attachment=True,
            download_name=f'recovered{extension}'
        )
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
