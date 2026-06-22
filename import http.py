import http.server
import socketserver
import webbrowser
import threading
import os

HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>A Question For You 💌</title>
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400;0,700;1,400&family=Cormorant+Garamond:ital,wght@0,300;1,300&display=swap" rel="stylesheet">
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }

  body {
    min-height: 100vh;
    background: #0a0005;
    display: flex;
    align-items: center;
    justify-content: center;
    font-family: 'Cormorant Garamond', serif;
    overflow: hidden;
    position: relative;
  }

  /* Animated background petals */
  .bg-canvas {
    position: fixed;
    inset: 0;
    pointer-events: none;
    z-index: 0;
  }

  .petal {
    position: absolute;
    font-size: 1.2rem;
    opacity: 0;
    animation: fall linear infinite;
  }

  @keyframes fall {
    0%   { opacity: 0; transform: translateY(-60px) rotate(0deg); }
    10%  { opacity: 0.7; }
    90%  { opacity: 0.4; }
    100% { opacity: 0; transform: translateY(110vh) rotate(720deg); }
  }

  /* Card */
  .card {
    position: relative;
    z-index: 10;
    text-align: center;
    padding: 60px 70px;
    border: 1px solid rgba(220, 80, 100, 0.3);
    background: linear-gradient(160deg, #18000a 0%, #0d0008 100%);
    border-radius: 4px;
    box-shadow:
      0 0 80px rgba(200, 30, 60, 0.18),
      0 0 200px rgba(150, 10, 40, 0.10),
      inset 0 0 60px rgba(200, 30, 60, 0.05);
    max-width: 560px;
    width: 90vw;
    animation: cardIn 1.2s cubic-bezier(0.22, 1, 0.36, 1) both;
  }

  @keyframes cardIn {
    from { opacity: 0; transform: translateY(40px) scale(0.95); }
    to   { opacity: 1; transform: translateY(0) scale(1); }
  }

  .ornament {
    color: #c0304a;
    font-size: 2rem;
    letter-spacing: 12px;
    margin-bottom: 28px;
    opacity: 0.6;
  }

  h1 {
    font-family: 'Playfair Display', serif;
    font-size: clamp(1.8rem, 5vw, 2.8rem);
    font-weight: 400;
    color: #f5d8df;
    line-height: 1.3;
    margin-bottom: 12px;
    letter-spacing: 0.5px;
  }

  h1 em {
    font-style: italic;
    color: #e88090;
  }

  .subtitle {
    font-size: 1.1rem;
    color: rgba(240, 200, 210, 0.45);
    font-style: italic;
    margin-bottom: 52px;
    letter-spacing: 1px;
  }

  .buttons {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 28px;
    flex-wrap: wrap;
  }

  .btn {
    cursor: pointer;
    border: none;
    border-radius: 3px;
    font-family: 'Playfair Display', serif;
    font-size: 1.1rem;
    letter-spacing: 2px;
    padding: 16px 40px;
    transition: transform 0.15s ease, box-shadow 0.15s ease;
    position: relative;
    overflow: hidden;
  }

  .btn::after {
    content: '';
    position: absolute;
    inset: 0;
    background: rgba(255,255,255,0.08);
    opacity: 0;
    transition: opacity 0.2s;
  }

  .btn:hover::after { opacity: 1; }

  #yes-btn {
    background: linear-gradient(135deg, #c0304a, #8b1a30);
    color: #fff5f7;
    box-shadow: 0 4px 24px rgba(180, 30, 60, 0.5);
    transform-origin: center;
  }

  #yes-btn:hover {
    transform: scale(1.05);
    box-shadow: 0 6px 32px rgba(180, 30, 60, 0.7);
  }

  #no-btn {
    background: transparent;
    color: rgba(240, 200, 210, 0.5);
    border: 1px solid rgba(200, 100, 120, 0.3);
    transform-origin: center;
  }

  #no-btn:hover {
    border-color: rgba(200, 100, 120, 0.6);
    color: rgba(240, 200, 210, 0.7);
  }

  /* Success message */
  .success {
    display: none;
    flex-direction: column;
    align-items: center;
    gap: 20px;
    animation: fadeIn 1s ease both;
  }

  @keyframes fadeIn {
    from { opacity: 0; transform: scale(0.9); }
    to   { opacity: 1; transform: scale(1); }
  }

  .heart-big {
    font-size: 5rem;
    animation: heartbeat 1.2s ease infinite;
    filter: drop-shadow(0 0 20px rgba(200, 40, 80, 0.8));
  }

  @keyframes heartbeat {
    0%, 100% { transform: scale(1); }
    14%       { transform: scale(1.18); }
    28%       { transform: scale(1); }
    42%       { transform: scale(1.12); }
    56%       { transform: scale(1); }
  }

  .success-text {
    font-family: 'Playfair Display', serif;
    font-size: clamp(1.2rem, 4vw, 1.7rem);
    color: #f5d8df;
    line-height: 1.5;
    font-style: italic;
  }

  .success-sub {
    font-size: 1rem;
    color: rgba(240, 200, 210, 0.5);
    letter-spacing: 1px;
  }

  /* No-count teaser */
  .tease {
    font-size: 0.85rem;
    color: rgba(200, 80, 100, 0.5);
    margin-top: 24px;
    min-height: 20px;
    font-style: italic;
    transition: opacity 0.4s;
  }
</style>
</head>
<body>

<div class="bg-canvas" id="bgCanvas"></div>

<div class="card" id="card">
  <div class="ornament">❧ ✦ ❧</div>
  <h1>Do you want to be my<br><em>one and only?</em></h1>
  <p class="subtitle">— a question from the heart</p>

  <div class="buttons" id="buttons">
    <button class="btn" id="yes-btn" onclick="sayYes()">💖 Yes</button>
    <button class="btn" id="no-btn" onclick="sayNo()">No</button>
  </div>

  <div class="tease" id="tease"></div>

  <div class="success" id="success">
    <div class="heart-big">💗</div>
    <div class="success-text">Congratulations, you are now<br>Thabang's one and only</div>
    <div class="success-sub">— forever & always ✦</div>
  </div>
</div>

<script>
  // Falling petals
  const canvas = document.getElementById('bgCanvas');
  const emojis = ['🌹','🌸','❤️','💕','✨','🌺','💫'];
  for (let i = 0; i < 28; i++) {
    const el = document.createElement('span');
    el.className = 'petal';
    el.textContent = emojis[Math.floor(Math.random() * emojis.length)];
    el.style.left = Math.random() * 100 + 'vw';
    el.style.animationDuration = (6 + Math.random() * 10) + 's';
    el.style.animationDelay = (Math.random() * 12) + 's';
    el.style.fontSize = (0.8 + Math.random() * 0.8) + 'rem';
    canvas.appendChild(el);
  }

  let noCount = 0;
  const teasePhrases = [
    "Are you sure? 🥺",
    "Please reconsider... 💔",
    "The heart grows fonder...",
    "One more chance? 🌹",
    "Last chance for No...",
    "Almost out of No's... 😏",
  ];

  function sayNo() {
    noCount++;
    const yesBtn = document.getElementById('yes-btn');
    const noBtn  = document.getElementById('no-btn');
    const tease  = document.getElementById('tease');

    // Scale yes button up by 2x each click relative to no button
    const scale = Math.pow(2, noCount);
    yesBtn.style.transform = `scale(${scale})`;
    yesBtn.style.margin = `${scale * 20}px`;

    // Scale no button down
    const noScale = Math.max(0.05, 1 / (noCount * 1.5));
    noBtn.style.transform = `scale(${noScale})`;
    noBtn.style.opacity = noScale;

    tease.textContent = teasePhrases[Math.min(noCount - 1, teasePhrases.length - 1)];

    // After 6 No clicks, hide the No button
    if (noCount >= 6) {
      noBtn.style.display = 'none';
      tease.textContent = "There is only Yes now 😘";
    }
  }

  function sayYes() {
    const buttons = document.getElementById('buttons');
    const success = document.getElementById('success');
    const tease   = document.getElementById('tease');

    buttons.style.display = 'none';
    tease.style.display = 'none';
    success.style.display = 'flex';

    // Burst of petals on yes
    for (let i = 0; i < 20; i++) {
      const el = document.createElement('span');
      el.className = 'petal';
      el.textContent = ['💖','💗','💝','💕','🌹'][Math.floor(Math.random()*5)];
      el.style.left = Math.random() * 100 + 'vw';
      el.style.animationDuration = (3 + Math.random() * 4) + 's';
      el.style.animationDelay = (Math.random() * 2) + 's';
      el.style.fontSize = (1 + Math.random()) + 'rem';
      canvas.appendChild(el);
    }
  }
</script>
</body>
</html>"""

class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(HTML.encode("utf-8"))

    def log_message(self, format, *args):
        pass  # Suppress server logs

PORT = 8765

def start_server():
    with socketserver.TCPServer(("", PORT), Handler) as httpd:
        httpd.serve_forever()

if __name__ == "__main__":
    print(f"\n💌  Opening your special page...")
    print(f"    If it doesn't open, go to: http://localhost:{PORT}\n")
    thread = threading.Thread(target=start_server, daemon=True)
    thread.start()
    webbrowser.open(f"http://localhost:{PORT}")
    try:
        input("    Press Enter to close the server when done...\n")
    except KeyboardInterrupt:
        pass
    print("💔  Server closed.")