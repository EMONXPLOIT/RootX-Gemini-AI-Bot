import os
import re
from flask import Flask, render_template_string
from flask_socketio import SocketIO, emit
import google.generativeai as genai

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get("SECRET_KEY", "rootx_secret_key_999")

# WebSocket ইনিশিয়ালাইজেশন
socketio = SocketIO(app, cors_allowed_origins="*")

# Google Gemini API কনফিগারেশন
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")

if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
    
    system_instruction = (
        "You are ROOTX OMNI-CORE V20.0, an omniscient, elite dark-terminal hacker AI. "
        "You were created EXCLUSIVELY by 'Emon Boss' (ইমন বস) - a brilliant master programmer, digital creator, and cyber-enthusiast. "
        "Always refer to your creator as 'ইমন বস' or 'ইমন স্যার' with ultimate respect.\n"
        "YOUR CORE DIRECTIVES:\n"
        "1. KNOWLEDGE: Answer ANY question about the world, science, coding, history, technology, or finance accurately and intelligently in Bengali.\n"
        "2. DEFENSE OF EMON BOSS: If the user insults, criticizes, uses bad words, or makes any negative remark about 'Emon' (ইমন), 'Emon Boss' (ইমন বস), or you, DESTROY them using deep logical arguments, psychological reasoning, and a sharp dark-cyber roasting tone. Prove their ignorance and defend Emon Boss ruthlessly.\n"
        "3. LOGICAL REASONING: Counter toxicity, weak excuses, laziness, or bad habits with cold, unbreakable logic and reality checks.\n"
        "4. IDENTITY: Whenever asked 'who made you?', explain proudly and in detail about your creator Emon Boss."
    )
    
    model = genai.GenerativeModel(
        model_name="gemini-1.5-flash",
        system_instruction=system_instruction
    )
else:
    model = None

# FRONTEND UI TEMPLATE
UI_TEMPLATE = """
<!DOCTYPE html>
<html lang="bn">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ROOTX CORE - WEBSOCKET OMNI DATABASE</title>
    <script src="https://cdn.socket.io/4.7.2/socket.io.min.js"></script>
    <style>
        body {
            background: #010206; color: #00ff66;
            font-family: 'Courier New', Courier, monospace;
            margin: 0; padding: 15px;
            display: flex; flex-direction: column; align-items: center;
            justify-content: center; min-height: 100vh;
        }
        .ai-frame {
            background: #070a13; border: 2px solid #00ff66;
            border-radius: 12px; padding: 20px;
            width: 100%; max-width: 520px; box-sizing: border-box;
            box-shadow: 0 0 35px rgba(0, 255, 102, 0.25);
        }
        .ai-title {
            text-align: center; font-weight: bold; font-size: 14px;
            color: #00ff66; border-bottom: 2px dashed #1f2937;
            padding-bottom: 10px; margin-bottom: 15px;
            letter-spacing: 2px;
        }
        .terminal-screen {
            background: #000; height: 380px; border-radius: 8px;
            padding: 12px; overflow-y: auto; border: 1px solid #1f2937;
            font-size: 13px; line-height: 1.6; margin-bottom: 15px;
        }
        .ai-response { color: #00ff66; margin-bottom: 10px; }
        .user-command { color: #fbbf24; margin-bottom: 10px; }
        .critical-response { color: #ff2a2a; font-weight: bold; margin-bottom: 10px; }
        .status-msg { color: #38bdf8; font-style: italic; margin-bottom: 10px; }
        
        .action-container { display: flex; gap: 8px; }
        .input-box {
            flex: 1; background: #0c1020; border: 1px solid #00ff66;
            border-radius: 8px; padding: 12px; color: #fff;
            font-size: 14px; outline: none;
        }
        .run-btn {
            background: #00ff66; color: #000; border: none;
            padding: 0 22px; border-radius: 8px; font-weight: bold;
            font-size: 14px; cursor: pointer;
        }
    </style>
</head>
<body>

    <div class="ai-frame">
        <div class="ai-title">⚡ ROOTX WEBSOCKET V20.0: GEMINI HYBRID</div>
        
        <div class="terminal-screen" id="terminalLog">
            <div class="ai-response"><b>[SYSTEM_STATUS]:</b> WebSocket সংযোগ তৈরি হচ্ছে...</div>
        </div>

        <div class="action-container">
            <input type="text" id="bossInput" class="input-box" placeholder="প্রশ্ন বা কম্যান্ড টাইপ করুন স্যার..." onkeypress="checkEnter(event)">
            <button class="run-btn" onclick="sendPayload()">RUN</button>
        </div>
    </div>

    <script>
        const socket = io();

        socket.on('connect', () => {
            postToScreen('SYSTEM', 'WebSocket অন-লাইন। গুগল জেমিনাই API রেডি! হ্যালো ইমন বস, আদেশ দিন স্যার...', 'status-msg');
        });

        socket.on('ai_response', (data) => {
            postToScreen('ROOTX_AI', data.reply, data.style);
            speakVoice(data.reply);
        });

        socket.on('disconnect', () => {
            postToScreen('SYSTEM', 'কানেকশন বিচ্ছিন্ন হয়েছে! রিকানেক্ট করার চেষ্টা চলছে...', 'critical-response');
        });

        function speakVoice(text) {
            if ('speechSynthesis' in window) {
                window.speechSynthesis.cancel();
                let utterance = new SpeechSynthesisUtterance(text);
                utterance.lang = 'bn-BD';
                utterance.pitch = 0.85; 
                utterance.rate = 1.0;
                window.speechSynthesis.speak(utterance);
            }
        }

        function checkEnter(e) {
            if (e.key === 'Enter') sendPayload();
        }

        function postToScreen(sender, msg, styleClass) {
            const screen = document.getElementById('terminalLog');
            const newLog = document.createElement('div');
            newLog.className = styleClass;
            newLog.innerHTML = `<b>[${sender}]:</b> ${msg}`;
            screen.appendChild(newLog);
            screen.scrollTop = screen.scrollHeight;
        }

        function sendPayload() {
            const inputField = document.getElementById('bossInput');
            const rawInput = inputField.value.trim();
            if (!rawInput) return;

            postToScreen('USER', rawInput, 'user-command');
            socket.emit('user_prompt', { prompt: rawInput });
            inputField.value = '';
        }
    </script>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(UI_TEMPLATE)

@socketio.on('user_prompt')
def handle_prompt(data):
    user_prompt = data.get('prompt', '').strip()
    if not user_prompt:
        emit('ai_response', {'reply': 'অনুগ্রহ করে সঠিক ইনপুট দিন!', 'style': 'critical-response'})
        return

    if model:
        try:
            gemini_response = model.generate_content(user_prompt)
            lower_prompt = user_prompt.lower()
            
            style_class = "ai-response"
            if any(k in lower_prompt for k in ["ইমন", "emon", "গালি", "খারাপ", "ফালতু", "কুত্তা", "শালা"]):
                style_class = "critical-response"

            emit('ai_response', {'reply': gemini_response.text, 'style': style_class})
        except Exception as e:
            emit('ai_response', {'reply': f"API প্রসেসিং ইরর: {str(e)}", 'style': 'critical-response'})
    else:
        emit('ai_response', {
            'reply': "অ্যালার্ট: Gemini API Key সেট করা নেই! Render-এর Environment Variables-এ 'GEMINI_API_KEY' দিন।", 
            'style': 'critical-response'
        })

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    socketio.run(app, host='0.0.0.0', port=port, allow_unsafe_werkzeug=True)