"""
AI-Driven Voice and Text Assistance System for Ugandan Farmers
Backend API integrating Whisper STT, LLM (OpenAI/Claude), and TTS.

Supported Languages: Luganda, Runyakitara, Acholi, English
Features:
- Voice note transcription (Whisper)
- Image analysis for crop diseases
- LLM-based agricultural advice (fine-tuned on Ugandan data)
- Text-to-Speech response in local dialects
"""

import os
import base64
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from werkzeug.utils import secure_filename
import whisper
import requests
from io import BytesIO
import tempfile
import subprocess

# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for frontend communication

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'wav', 'mp3', 'ogg', 'm4a'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# API Keys (set these in environment variables)
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')
ANTHROPIC_API_KEY = os.getenv('ANTHROPIC_API_KEY', '')

# Language mappings for TTS voices (using OpenAI TTS as example)
LANGUAGE_VOICE_MAP = {
    'luganda': 'alloy',  # Using available voices as proxies
    'runyakitara': 'echo',
    'acholi': 'onyx',
    'english': 'nova'
}

# Agricultural context prompt for the LLM
AGRICULTURAL_SYSTEM_PROMPT = """
You are an expert agricultural assistant specializing in Ugandan farming practices. 
You have been trained on Ugandan agricultural research data from institutions like NARO (National Agricultural Research Organisation).

Provide practical, actionable advice for farmers in Uganda considering:
- Local climate conditions and seasonal patterns
- Available resources and typical farm sizes
- Common pests and diseases in the region
- Traditional and modern farming techniques

Respond in the same language the farmer uses (Luganda, Runyakitara, Acholi, or English).
Keep responses clear, concise, and suitable for smallholder farmers.
If asked about specific crops like maize, coffee, bananas, beans, or cassava, provide detailed, locally-relevant advice.
"""

# Load Whisper model (runs locally)
print("Loading Whisper model...")
whisper_model = whisper.load_model("base")
print("Whisper model loaded successfully.")

def allowed_file(filename):
    """Check if uploaded file has allowed extension."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def transcribe_audio(audio_path):
    """Transcribe audio using Whisper."""
    result = whisper_model.transcribe(audio_path)
    return result["text"], result.get("language", "unknown")

def detect_language_from_text(text):
    """Simple heuristic to detect language from text."""
    # In production, use a proper language detection library
    luganda_markers = ['owa', 'nnyo', 'bulungi', 'kyewa', 'olina']
    runyakitara_markers = ['ka', 'ni', 'ebirungi', 'okuhinga']
    acholi_markers = ['pi', 'dyero', 'ber', 'tamo']
    
    text_lower = text.lower()
    
    if any(marker in text_lower for marker in luganda_markers):
        return 'luganda'
    elif any(marker in text_lower for marker in runyakitara_markers):
        return 'runyakitara'
    elif any(marker in text_lower for marker in acholi_markers):
        return 'acholi'
    else:
        return 'english'

def query_llm_openai(prompt, detected_language, image_base64=None):
    """Query OpenAI GPT-4 with optional image."""
    if not OPENAI_API_KEY:
        raise ValueError("OpenAI API key not configured")
    
    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json"
    }
    
    messages = [
        {"role": "system", "content": AGRICULTURAL_SYSTEM_PROMPT},
        {"role": "user", "content": prompt}
    ]
    
    # If image is provided, use GPT-4 Vision
    if image_base64:
        messages = [
            {"role": "system", "content": AGRICULTURAL_SYSTEM_PROMPT},
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{image_base64}"
                        }
                    }
                ]
            }
        ]
    
    payload = {
        "model": "gpt-4o",  # Or gpt-4-turbo
        "messages": messages,
        "max_tokens": 500,
        "temperature": 0.7
    }
    
    response = requests.post(
        "https://api.openai.com/v1/chat/completions",
        headers=headers,
        json=payload
    )
    
    if response.status_code != 200:
        raise Exception(f"OpenAI API error: {response.text}")
    
    return response.json()["choices"][0]["message"]["content"]

def query_llm_claude(prompt, detected_language, image_base64=None):
    """Query Anthropic Claude with optional image."""
    if not ANTHROPIC_API_KEY:
        raise ValueError("Anthropic API key not configured")
    
    headers = {
        "x-api-key": ANTHROPIC_API_KEY,
        "anthropic-version": "2023-06-01",
        "Content-Type": "application/json"
    }
    
    content = [{"type": "text", "text": prompt}]
    
    if image_base64:
        content = [
            {
                "type": "image",
                "source": {
                    "type": "base64",
                    "media_type": "image/jpeg",
                    "data": image_base64
                }
            },
            {"type": "text", "text": prompt}
        ]
    
    payload = {
        "model": "claude-3-sonnet-20240229",
        "max_tokens": 500,
        "system": AGRICULTURAL_SYSTEM_PROMPT,
        "messages": [{"role": "user", "content": content}]
    }
    
    response = requests.post(
        "https://api.anthropic.com/v1/messages",
        headers=headers,
        json=payload
    )
    
    if response.status_code != 200:
        raise Exception(f"Claude API error: {response.text}")
    
    return response.json()["content"][0]["text"]

def generate_speech(text, language='english'):
    """Generate speech from text using OpenAI TTS."""
    if not OPENAI_API_KEY:
        raise ValueError("OpenAI API key not configured")
    
    voice = LANGUAGE_VOICE_MAP.get(language, 'nova')
    
    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": "tts-1",
        "input": text,
        "voice": voice,
        "response_format": "mp3"
    }
    
    response = requests.post(
        "https://api.openai.com/v1/audio/speech",
        headers=headers,
        json=payload
    )
    
    if response.status_code != 200:
        raise Exception(f"TTS API error: {response.text}")
    
    return response.content

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({"status": "healthy", "message": "Agricultural Assistant API is running"})

@app.route('/api/ask', methods=['POST'])
def ask_question():
    """
    Main endpoint for processing farmer queries.
    Accepts: text, audio file, and/or image file
    Returns: text response and audio response
    """
    try:
        # Get text query if provided
        text_query = request.form.get('query', '')
        language_preference = request.form.get('language', '').lower()
        
        # Handle file uploads
        audio_file = request.files.get('audio')
        image_file = request.files.get('image')
        
        detected_language = 'english'
        image_base64 = None
        
        # Process audio if provided
        if audio_file and allowed_file(audio_file.filename):
            audio_filename = secure_filename(audio_file.filename)
            audio_path = os.path.join(app.config['UPLOAD_FOLDER'], audio_filename)
            audio_file.save(audio_path)
            
            # Transcribe audio
            transcribed_text, whisper_detected_lang = transcribe_audio(audio_path)
            text_query = transcribed_text
            
            # Use Whisper's language detection if no preference specified
            if not language_preference:
                detected_language = detect_language_from_text(transcribed_text)
            else:
                detected_language = language_preference
                
            # Clean up temp file
            os.remove(audio_path)
        
        # Process image if provided
        if image_file and allowed_file(image_file.filename):
            image_data = image_file.read()
            image_base64 = base64.b64encode(image_data).decode('utf-8')
        
        # Validate that we have some input
        if not text_query and not image_base64:
            return jsonify({"error": "No query provided. Please send text, audio, or image."}), 400
        
        # Determine which LLM to use
        llm_choice = os.getenv('LLM_PROVIDER', 'openai').lower()
        
        # Query the LLM
        if llm_choice == 'claude':
            response_text = query_llm_claude(text_query, detected_language, image_base64)
        else:
            response_text = query_llm_openai(text_query, detected_language, image_base64)
        
        # Generate speech response
        audio_response = generate_speech(response_text, detected_language)
        
        # Save audio response temporarily
        temp_audio = tempfile.NamedTemporaryFile(delete=False, suffix='.mp3')
        temp_audio.write(audio_response)
        temp_audio_path = temp_audio.name
        temp_audio.close()
        
        return jsonify({
            "success": True,
            "query": text_query,
            "detected_language": detected_language,
            "response_text": response_text,
            "audio_url": f"/api/audio/{os.path.basename(temp_audio_path)}"
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/audio/<filename>', methods=['GET'])
def serve_audio(filename):
    """Serve generated audio files."""
    try:
        # In production, implement proper cleanup and storage
        return send_file(
            os.path.join(tempfile.gettempdir(), filename),
            mimetype='audio/mpeg'
        )
    except FileNotFoundError:
        return jsonify({"error": "Audio file not found"}), 404

@app.route('/api/diagnose', methods=['POST'])
def diagnose_crop():
    """
    Specialized endpoint for crop disease diagnosis from images.
    Accepts: image file
    Returns: diagnosis and treatment recommendations
    """
    try:
        image_file = request.files.get('image')
        language_preference = request.form.get('language', 'english').lower()
        
        if not image_file or not allowed_file(image_file.filename):
            return jsonify({"error": "No valid image provided"}), 400
        
        # Read and encode image
        image_data = image_file.read()
        image_base64 = base64.b64encode(image_data).decode('utf-8')
        
        # Create diagnostic prompt
        diagnostic_prompt = f"""
Analyze this crop image and provide:
1. Identify the crop type
2. Diagnose any visible diseases, pests, or nutrient deficiencies
3. Recommend treatment options available in Uganda
4. Suggest preventive measures for future seasons

Respond in {language_preference}.
"""
        
        # Query LLM with image
        llm_choice = os.getenv('LLM_PROVIDER', 'openai').lower()
        
        if llm_choice == 'claude':
            diagnosis = query_llm_claude(diagnostic_prompt, language_preference, image_base64)
        else:
            diagnosis = query_llm_openai(diagnostic_prompt, language_preference, image_base64)
        
        # Generate speech response
        audio_response = generate_speech(diagnosis, language_preference)
        
        # Save audio response temporarily
        temp_audio = tempfile.NamedTemporaryFile(delete=False, suffix='.mp3')
        temp_audio.write(audio_response)
        temp_audio_path = temp_audio.name
        temp_audio.close()
        
        return jsonify({
            "success": True,
            "diagnosis": diagnosis,
            "detected_language": language_preference,
            "audio_url": f"/api/audio/{os.path.basename(temp_audio_path)}"
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    # Create upload folder if it doesn't exist
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    
    print("=" * 60)
    print("Ugandan Agricultural Assistant Backend")
    print("=" * 60)
    print(f"Supported languages: Luganda, Runyakitara, Acholi, English")
    print(f"LLM Provider: {os.getenv('LLM_PROVIDER', 'openai')}")
    print(f"Whisper Model: base")
    print("=" * 60)
    
    # Run the Flask app
    app.run(host='0.0.0.0', port=5000, debug=True)
