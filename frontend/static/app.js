// Ugandan Agricultural Assistant - Frontend JavaScript

const API_BASE_URL = 'http://localhost:5000/api';

// State management
let recordedAudioBlob = null;
let selectedImageFile = null;
let isRecording = false;
let mediaRecorder = null;
let recordingTimer = null;
let startTime = null;

// DOM Elements
const languageSelect = document.getElementById('language-select');
const textQuery = document.getElementById('text-query');
const submitTextBtn = document.getElementById('submit-text-btn');
const recordBtn = document.getElementById('record-btn');
const recordStatus = document.getElementById('record-status');
const recordingTimer = document.getElementById('recording-timer');
const audioPreview = document.getElementById('audio-preview');
const submitVoiceBtn = document.getElementById('submit-voice-btn');
const imageInput = document.getElementById('image-input');
const imagePreview = document.getElementById('image-preview');
const submitImageBtn = document.getElementById('submit-image-btn');
const responseSection = document.getElementById('response-section');
const loading = document.getElementById('loading');
const responseContent = document.getElementById('response-content');
const userQueryEl = document.getElementById('user-query');
const assistantResponseEl = document.getElementById('assistant-response');
const responseAudio = document.getElementById('response-audio');
const playAudioBtn = document.getElementById('play-audio-btn');
const newQueryBtn = document.getElementById('new-query-btn');
const errorMessage = document.getElementById('error-message');
const chips = document.querySelectorAll('.chip');
const tabBtns = document.querySelectorAll('.tab-btn');
const tabContents = document.querySelectorAll('.tab-content');

// Initialize event listeners
document.addEventListener('DOMContentLoaded', () => {
    setupTabNavigation();
    setupTextQuery();
    setupVoiceRecording();
    setupImageUpload();
    setupQuickQuestions();
    setupResponseControls();
});

// Tab Navigation
function setupTabNavigation() {
    tabBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const tabName = btn.dataset.tab;
            
            // Update active tab button
            tabBtns.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            
            // Update active tab content
            tabContents.forEach(content => {
                content.classList.remove('active');
                if (content.id === `${tabName}-tab`) {
                    content.classList.add('active');
                }
            });
        });
    });
}

// Text Query
function setupTextQuery() {
    submitTextBtn.addEventListener('click', async () => {
        const query = textQuery.value.trim();
        if (!query) {
            showError('Please enter a question');
            return;
        }
        
        await sendQuery({ query, language: languageSelect.value });
    });
    
    textQuery.addEventListener('keypress', (e) => {
        if (e.key === 'Enter' && e.ctrlKey) {
            submitTextBtn.click();
        }
    });
}

// Voice Recording
async function setupVoiceRecording() {
    recordBtn.addEventListener('click', async () => {
        if (!isRecording) {
            await startRecording();
        } else {
            stopRecording();
        }
    });
    
    submitVoiceBtn.addEventListener('click', async () => {
        if (!recordedAudioBlob) {
            showError('Please record a voice note first');
            return;
        }
        
        await sendVoiceQuery();
    });
}

async function startRecording() {
    try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        mediaRecorder = new MediaRecorder(stream);
        const audioChunks = [];
        
        mediaRecorder.ondataavailable = (event) => {
            audioChunks.push(event.data);
        };
        
        mediaRecorder.onstop = () => {
            recordedAudioBlob = new Blob(audioChunks, { type: 'audio/webm' });
            const audioUrl = URL.createObjectURL(recordedAudioBlob);
            audioPreview.src = audioUrl;
            audioPreview.style.display = 'block';
            submitVoiceBtn.disabled = false;
        };
        
        mediaRecorder.start();
        isRecording = true;
        recordBtn.classList.add('recording');
        recordStatus.textContent = 'Recording...';
        startTime = Date.now();
        
        // Start timer
        recordingTimer.textContent = '00:00';
        recordingTimerInterval = setInterval(updateTimer, 1000);
        
    } catch (err) {
        showError('Could not access microphone. Please check permissions.');
        console.error('Microphone error:', err);
    }
}

function stopRecording() {
    if (mediaRecorder && isRecording) {
        mediaRecorder.stop();
        mediaRecorder.stream.getTracks().forEach(track => track.stop());
        isRecording = false;
        recordBtn.classList.remove('recording');
        recordStatus.textContent = 'Tap to Record';
        clearInterval(recordingTimerInterval);
    }
}

function updateTimer() {
    const elapsed = Math.floor((Date.now() - startTime) / 1000);
    const minutes = Math.floor(elapsed / 60).toString().padStart(2, '0');
    const seconds = (elapsed % 60).toString().padStart(2, '0');
    recordingTimer.textContent = `${minutes}:${seconds}`;
}

async function sendVoiceQuery() {
    showLoading();
    
    const formData = new FormData();
    formData.append('audio', recordedAudioBlob, 'recording.webm');
    formData.append('language', languageSelect.value);
    
    try {
        const response = await fetch(`${API_BASE_URL}/ask`, {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.error || 'Failed to process voice query');
        }
        
        displayResponse(data.query, data.response_text, data.audio_url);
        
    } catch (err) {
        showError(err.message);
    } finally {
        hideLoading();
    }
}

// Image Upload
function setupImageUpload() {
    imageInput.addEventListener('change', (e) => {
        const file = e.target.files[0];
        if (file) {
            selectedImageFile = file;
            const reader = new FileReader();
            reader.onload = (e) => {
                imagePreview.src = e.target.result;
                imagePreview.style.display = 'block';
                submitImageBtn.disabled = false;
            };
            reader.readAsDataURL(file);
        }
    });
    
    submitImageBtn.addEventListener('click', async () => {
        if (!selectedImageFile) {
            showError('Please select an image first');
            return;
        }
        
        await sendImageQuery();
    });
}

async function sendImageQuery() {
    showLoading();
    
    const formData = new FormData();
    formData.append('image', selectedImageFile);
    formData.append('language', languageSelect.value);
    
    try {
        const response = await fetch(`${API_BASE_URL}/diagnose`, {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.error || 'Failed to analyze image');
        }
        
        displayResponse('Crop Analysis Request', data.diagnosis, data.audio_url);
        
    } catch (err) {
        showError(err.message);
    } finally {
        hideLoading();
    }
}

// Quick Questions
function setupQuickQuestions() {
    chips.forEach(chip => {
        chip.addEventListener('click', () => {
            const question = chip.dataset.question;
            textQuery.value = question;
            // Switch to text tab
            document.querySelector('[data-tab="text"]').click();
        });
    });
}

// Send Query (Text)
async function sendQuery({ query, language }) {
    showLoading();
    
    const formData = new FormData();
    formData.append('query', query);
    formData.append('language', language);
    
    try {
        const response = await fetch(`${API_BASE_URL}/ask`, {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.error || 'Failed to get response');
        }
        
        displayResponse(data.query, data.response_text, data.audio_url);
        
    } catch (err) {
        showError(err.message);
    } finally {
        hideLoading();
    }
}

// Display Response
function displayResponse(query, response, audioUrl) {
    userQueryEl.textContent = query;
    assistantResponseEl.textContent = response;
    responseAudio.src = audioUrl;
    
    responseContent.style.display = 'block';
    errorMessage.style.display = 'none';
    responseSection.style.display = 'block';
    
    // Scroll to response
    responseSection.scrollIntoView({ behavior: 'smooth' });
}

// Response Controls
function setupResponseControls() {
    playAudioBtn.addEventListener('click', () => {
        responseAudio.play();
    });
    
    newQueryBtn.addEventListener('click', () => {
        // Reset form
        textQuery.value = '';
        recordedAudioBlob = null;
        selectedImageFile = null;
        audioPreview.style.display = 'none';
        imagePreview.style.display = 'none';
        submitVoiceBtn.disabled = true;
        submitImageBtn.disabled = true;
        responseSection.style.display = 'none';
        
        // Switch to text tab
        document.querySelector('[data-tab="text"]').click();
    });
}

// UI Helpers
function showLoading() {
    loading.style.display = 'block';
    responseContent.style.display = 'none';
    errorMessage.style.display = 'none';
    responseSection.style.display = 'block';
}

function hideLoading() {
    loading.style.display = 'none';
}

function showError(message) {
    errorMessage.textContent = message;
    errorMessage.style.display = 'block';
    responseContent.style.display = 'none';
    loading.style.display = 'none';
    responseSection.style.display = 'block';
}

// Auto-check backend health on load
async function checkBackendHealth() {
    try {
        const response = await fetch(`${API_BASE_URL}/health`);
        if (!response.ok) {
            console.warn('Backend may not be running');
        }
    } catch (err) {
        console.warn('Cannot connect to backend. Make sure the server is running on port 5000.');
    }
}

checkBackendHealth();
