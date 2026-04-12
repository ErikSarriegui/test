from fastapi import FastAPI
from fastapi.responses import HTMLResponse

app = FastAPI()

HTML = """
<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Hola Mundo</title>
  <style>
    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

    body {
      min-height: 100vh;
      display: flex;
      align-items: center;
      justify-content: center;
      background: linear-gradient(135deg, #1a0000, #3d0a0a, #1c0505);
      font-family: 'Segoe UI', system-ui, sans-serif;
      color: #fff;
      overflow: hidden;
    }

    .card {
      text-align: center;
      padding: 3rem 4rem;
      background: rgba(255, 255, 255, 0.05);
      border: 1px solid rgba(255, 255, 255, 0.12);
      border-radius: 24px;
      backdrop-filter: blur(16px);
      box-shadow: 0 8px 40px rgba(0, 0, 0, 0.4);
      animation: fadeUp 0.7s ease both;
    }

    .emoji {
      font-size: 4rem;
      display: block;
      margin-bottom: 1rem;
      animation: wave 2.5s ease-in-out infinite;
      transform-origin: 70% 80%;
    }

    h1 {
      font-size: clamp(2.5rem, 6vw, 4rem);
      font-weight: 800;
      letter-spacing: -1px;
      background: linear-gradient(90deg, #f87171, #fb923c, #fbbf24);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      background-clip: text;
      margin-bottom: 0.5rem;
    }

    p {
      font-size: 1.1rem;
      color: rgba(255, 255, 255, 0.55);
      letter-spacing: 0.05em;
      text-transform: uppercase;
    }

    .dots {
      margin-top: 2rem;
      display: flex;
      gap: 0.5rem;
      justify-content: center;
    }

    .dot {
      width: 8px;
      height: 8px;
      border-radius: 50%;
      background: rgba(255, 255, 255, 0.3);
      animation: pulse 1.4s ease-in-out infinite;
    }
    .dot:nth-child(2) { animation-delay: 0.2s; }
    .dot:nth-child(3) { animation-delay: 0.4s; }

    @keyframes fadeUp {
      from { opacity: 0; transform: translateY(30px); }
      to   { opacity: 1; transform: translateY(0); }
    }

    @keyframes wave {
      0%, 100% { transform: rotate(0deg); }
      15%       { transform: rotate(14deg); }
      30%       { transform: rotate(-8deg); }
      45%       { transform: rotate(14deg); }
      60%       { transform: rotate(-4deg); }
      75%       { transform: rotate(10deg); }
    }

    @keyframes pulse {
      0%, 80%, 100% { transform: scale(1);   opacity: 0.3; }
      40%            { transform: scale(1.5); opacity: 1; }
    }
  </style>
</head>
<body>
  <div class="card">
    <span class="emoji">👋</span>
    <h1>¡Hola, Mundo!</h1>
    <p>Bienvenido a mi aplicación FastAPI</p>
    <div class="dots">
      <div class="dot"></div>
      <div class="dot"></div>
      <div class="dot"></div>
    </div>
  </div>
</body>
</html>
"""

@app.get("/", response_class=HTMLResponse)
def read_root():
    return HTML
