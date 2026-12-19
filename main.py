import os
import requests
from fastapi import FastAPI
from fastapi.responses import HTMLResponse

app = FastAPI()

API_KEY = os.environ.get("DEEPSEEK_API_KEY", "")
URL = "https://api.deepseek.com/chat/completions"
MODEL = "deepseek-chat"

HTML = """<!doctype html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>DeepSeek Agent</title>
<style>
  body { font-family: system-ui, sans-serif; margin: 0; padding: 12px; background: #111; color: #eee; }
  #log { white-space: pre-wrap; min-height: 180px; padding: 12px; background: #1c1c1c;
         border-radius: 8px; margin-bottom: 10px; font-size: 15px; }
  #msg { width: 100%; box-sizing: border-box; padding: 12px; font-size: 16px;
         border-radius: 6px; border: 1px solid #444; background: #222; color: #eee; }
  button { margin-top: 8px; padding: 14px; width: 100%; font-size: 16px; border: 0;
           border-radius: 6px; background: #2c6bed; color: white; }
</style>
</head>
<body>
  <div id="log">Ready. Type a message below.</div>
  <input id="msg" placeholder="Say something...">
  <button onclick="send()">Send</button>
  <script>
    const log = document.getElementById('log');
    const msg = document.getElementById('msg');
    async function send() {
      const text = msg.value.trim();
      if (!text) return;
      msg.value = '';
      log.textContent += '\\n\\nyou> ' + text + '\\n... thinking';
      try {
        const r = await fetch('/chat', {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({message: text})
        });
        const data = await r.json();
        log.textContent = log.textContent.replace('\\n... thinking', '');
        log.textContent += '\\nai> ' + (data.reply || data.error || 'no reply');
      } catch (e) {
        log.textContent = log.textContent.replace('\\n... thinking', '');
        log.textContent += '\\nERROR: ' + e;
      }
      log.scrollTop = log.scrollHeight;
    }
    msg.addEventListener('keydown', e => { if (e.key === 'Enter') send(); });
  </script>
</body>
</html>"""


@app.get("/", response_class=HTMLResponse)
def root():
    return HTML


@app.post("/chat")
def chat(payload: dict):
    if not API_KEY:
        return {"error": "DEEPSEEK_API_KEY is not set in Render environment"}
    user_message = payload.get("message", "")
    r = requests.post(
        URL,
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json",
        },
        json={
            "model": MODEL,
            "messages": [
                {"role": "system", "content": "You are a helpful assistant. Be concise."},
                {"role": "user", "content": user_message},
            ],
            "temperature": 0.3,
        },
        timeout=60,
    )
    if r.status_code != 200:
        return {"error": f"DeepSeek returned {r.status_code}: {r.text[:300]}"}
    reply = r.json()["choices"][0]["message"]["content"]
    return {"reply": reply}
