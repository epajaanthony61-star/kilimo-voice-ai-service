"""
Frontend Flask Server for Ugandan Agricultural Assistant

This serves the static frontend files and proxies API requests to the backend.
"""

from flask import Flask, render_template, send_from_directory
import os

app = Flask(__name__, 
            template_folder='templates',
            static_folder='static')

@app.route('/')
def index():
    """Serve the main application page."""
    return render_template('index.html')

@app.route('/static/<path:filename>')
def serve_static(filename):
    """Serve static files (CSS, JS)."""
    return send_from_directory('static', filename)

if __name__ == '__main__':
    print("=" * 60)
    print("Ugandan Agricultural Assistant Frontend")
    print("=" * 60)
    print("Starting frontend server on http://localhost:3000")
    print("Make sure the backend is running on http://localhost:5000")
    print("=" * 60)
    
    app.run(host='0.0.0.0', port=3000, debug=True)
