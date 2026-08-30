# Ugandan Agricultural Assistant System

An AI-driven voice and text assistance system accessible in **Luganda**, **Runyakitara**, **Acholi**, and **English** for Ugandan farmers.

## Features

- 🎤 **Voice Input**: Record voice notes asking farming questions
- 📷 **Image Analysis**: Upload photos of diseased crops for diagnosis
- 💬 **Text Input**: Type questions directly
- 🔊 **Audio Responses**: Get spoken responses in your preferred language
- 🌍 **Multi-language Support**: Luganda, Runyakitara, Acholi, and English

## System Architecture

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│   Frontend      │────▶│   Backend API    │────▶│  External APIs  │
│   (Flask + JS)  │     │   (Flask +       │     │  - OpenAI GPT-4 │
│                 │◀────│    Whisper)      │     │  - Claude       │
└─────────────────┘     └──────────────────┘     │  - OpenAI TTS   │
                          │                      └─────────────────┘
                          ▼
                    ┌──────────────────┐
                    │  Local Whisper   │
                    │  Speech-to-Text  │
                    └──────────────────┘
```

## Quick Start

### Prerequisites

- Python 3.8+
- pip package manager
- Microphone (for voice input)
- Webcam or camera (for crop photos)

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure environment variables:
```bash
cp .env.example .env
# Edit .env and add your API keys
```

5. Set your API keys in `.env`:
```
OPENAI_API_KEY=your_openai_api_key_here
ANTHROPIC_API_KEY=your_anthropic_api_key_here  # Optional
LLM_PROVIDER=openai  # or 'claude'
```

6. Run the backend server:
```bash
python app.py
```

The backend will start on `http://localhost:5000`

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run the frontend server:
```bash
python app.py
```

The frontend will start on `http://localhost:3000`

5. Open your browser and navigate to `http://localhost:3000`

## Usage

### Text Questions
1. Select your preferred language
2. Type your farming question (e.g., "When should I plant maize?")
3. Click "Ask Question"
4. Read the response or listen to the audio

### Voice Questions
1. Select your preferred language
2. Click the "Voice" tab
3. Click the microphone button to record
4. Speak your question
5. Click "Send Voice Note"
6. Receive text and audio response

### Crop Disease Diagnosis
1. Select your preferred language
2. Click the "Photo" tab
3. Upload a photo of your crop
4. Click "Analyze Crop"
5. Get diagnosis and treatment recommendations

## API Endpoints

### Backend API (`http://localhost:5000/api`)

#### Health Check
```
GET /health
```

#### Ask Question
```
POST /ask
Content-Type: multipart/form-data

Parameters:
- query: string (optional) - Text question
- audio: file (optional) - Audio recording
- image: file (optional) - Crop photo
- language: string - Language preference (luganda, runyakitara, acholi, english)

Response:
{
  "success": true,
  "query": "transcribed or submitted text",
  "detected_language": "luganda",
  "response_text": "AI-generated answer",
  "audio_url": "/api/audio/temp_file.mp3"
}
```

#### Diagnose Crop
```
POST /diagnose
Content-Type: multipart/form-data

Parameters:
- image: file (required) - Crop photo
- language: string - Language preference

Response:
{
  "success": true,
  "diagnosis": "Detailed diagnosis and recommendations",
  "detected_language": "english",
  "audio_url": "/api/audio/temp_file.mp3"
}
```

## Supported Languages

| Language | Code | Example Question |
|----------|------|------------------|
| English | english | When should I plant maize? |
| Luganda | luganda | Lwaki olina okusimba emmere? |
| Runyakitara | runyakitara | Ni ryahi okuhinga eibishyimbo? |
| Acholi | acholi | Neneno iye tamo maing? |

## Technology Stack

### Backend
- **Flask**: Web framework
- **OpenAI Whisper**: Speech-to-text transcription
- **OpenAI GPT-4 / Anthropic Claude**: LLM for agricultural advice
- **OpenAI TTS**: Text-to-speech synthesis

### Frontend
- **HTML5/CSS3**: Modern responsive design
- **Vanilla JavaScript**: No framework dependencies
- **MediaRecorder API**: Browser-based audio recording
- **Fetch API**: HTTP requests to backend

## Configuration Options

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API key for GPT-4 and TTS | Required |
| `ANTHROPIC_API_KEY` | Anthropic API key for Claude | Optional |
| `LLM_PROVIDER` | Choose LLM provider ('openai' or 'claude') | openai |
| `FLASK_ENV` | Flask environment | development |
| `FLASK_DEBUG` | Enable debug mode | True |

## Example Queries

### Maize Farming
- "When is the best time to plant maize in Uganda?"
- "How do I control fall armyworm in my maize garden?"
- "What fertilizer should I use for maize?"

### Coffee Cultivation
- "How do I treat coffee wilt disease?"
- "When should I prune my coffee trees?"
- "What are the signs of coffee berry disease?"

### Banana/Banana Diseases
- "What are the signs of banana bacterial wilt?"
- "How do I prevent black sigatoka in bananas?"

### General Agriculture
- "How do I store cassava for long periods?"
- "What crops grow well in dry seasons?"
- "How can I improve soil fertility naturally?"

## Troubleshooting

### Backend Issues

**Whisper model loading fails:**
- Ensure you have enough disk space (~140MB for base model)
- Check internet connection for initial download

**API errors:**
- Verify your API keys are correct
- Check API quota limits
- Ensure network connectivity

### Frontend Issues

**Microphone access denied:**
- Grant microphone permissions in browser settings
- Use HTTPS in production (required for mic access)

**Cannot connect to backend:**
- Ensure backend server is running on port 5000
- Check CORS settings if using different domains

## Production Deployment

### Security Considerations
1. Use HTTPS for all communications
2. Store API keys securely (environment variables, secrets manager)
3. Implement rate limiting
4. Add authentication for API access
5. Sanitize all user inputs

### Scalability
1. Use a production WSGI server (Gunicorn, uWSGI)
2. Implement caching for common queries
3. Use a CDN for static assets
4. Consider cloud-based TTS services
5. Implement proper logging and monitoring

## License

This project is open-source and available for educational and agricultural development purposes.

## Contributing

Contributions are welcome! Please feel free to submit issues and pull requests.

## Acknowledgments

- National Agricultural Research Organisation (NARO) - Uganda
- OpenAI for Whisper and GPT models
- Anthropic for Claude API
- The farming communities of Uganda

---

**Disclaimer**: This system provides AI-generated agricultural advice. Always consult with local agricultural officers and extension workers for critical farming decisions.
