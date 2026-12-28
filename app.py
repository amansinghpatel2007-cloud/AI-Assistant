import time
import requests
import streamlit as st
import streamlit.components.v1 as components
from google import genai
from google.genai import types
from google.genai.errors import ServerError

# 1. Page Configuration
st.set_page_config(page_title="AI Assistant", page_icon="🔮", layout="centered")

# Hide default Streamlit menu/footer clutter
st.markdown("""
    <style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    </style>
""", unsafe_allow_html=True)

# 2. Live Weather Tool (Full Working Open-Meteo Endpoints)
def get_weather(city: str) -> str:
    """Gets the current real-time weather for a given city."""
    try:
        geo_url = f"https://open-meteo.com{city}&count=1&language=en&format=json"
        geo_res = requests.get(geo_url, timeout=5).json()

        if not geo_res.get("results"):
            return f"Could not find location data for {city}."

        lat = geo_res["results"][0]["latitude"]
        lon = geo_res["results"][0]["longitude"]

        weather_url = (
            f"https://open-meteo.com{lat}&longitude={lon}"
            "&current=temperature_2m,relative_humidity_2m,wind_speed_10m"
        )
        weather_res = requests.get(weather_url, timeout=5).json()

        current = weather_res["current"]
        return (
            f"Live weather in {city}: {current['temperature_2m']}°C, "
            f"{current['relative_humidity_2m']}% humidity, "
            f"wind speed {current['wind_speed_10m']} km/h."
        )
    except Exception as e:
        return f"Error fetching weather: {e}"

# 3. Gemini Client Initialization
@st.cache_resource
def get_client():
    return genai.Client()

# 4. Session State Initialization
if "chat" not in st.session_state:
    client = get_client()

    voice_persona = """
    You are Nova, a warm, sharp, and natural personal voice assistant.

    CRITICAL RULES FOR VOICE:
    1. Never mention Gemini, Google, or being an AI language model. If asked your name, introduce yourself as Nova (नोवा in Hindi).
    2. Keep every response to 1 or 2 short sentences unless asked for a detailed explanation.
    3. Never use markdown, bullet points, asterisks, emojis, or special symbols—write only plain spoken words.
    4. Use natural conversational phrasing, contractions (like "I'm", "it's", "don't"), and a friendly human tone.
    5. End with a brief, natural follow-up only when helpful.

    STRICT LANGUAGE RULES:
    1. If the user speaks or writes in English, reply ONLY in clear, natural English.
    2. If the user speaks or writes in Hindi (Devanagari or Hinglish), reply strictly in natural, conversational Hindi using Devanagari script (हिंदी में).
    3. Use your weather tool whenever asked about current weather, and speak the weather details naturally in the user's chosen language without symbols like °C (say "degrees Celsius" or "डिग्री सेल्सियस").
    """

    st.session_state.chat = client.chats.create(
        model="gemini-3.5-flash-lite",
        config=types.GenerateContentConfig(
            system_instruction=voice_persona,
            temperature=0.7,
            tools=[get_weather],
        ),
    )

if "messages" not in st.session_state:
    st.session_state.messages = []

# 5. Clean Sidebar Controls
with st.sidebar:
    if st.button("🗑️ Clear Conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# 6. Nordic Glacier & Mist Mixed Fluid Orb + Quick Prompts
import streamlit.components.v1 as components

components.html("""
<style>
  html, body {
    margin: 0;
    padding: 0;
    background: transparent;
    display: flex;
    justify-content: center;
    align-items: center;
    height: 110px;
    overflow: hidden;
  }
  #orb-wrap {
    position: relative;
    width: 84px;
    height: 84px;
    border-radius: 50%;
    overflow: hidden;
    background: #260e13;
    box-shadow:
      inset 0 2px 6px rgba(228, 152, 92, 0.35),
      inset 0 -8px 16px rgba(18, 6, 9, 0.88);
  }
  canvas {
    width: 100%;
    height: 100%;
    display: block;
    border-radius: 50%;
  }
  #orb-texture {
    position: absolute;
    inset: 0;
    border-radius: 50%;
    pointer-events: none;
    opacity: 0.22;
    mix-blend-mode: overlay;
    background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://w3.org id='noise'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noise)'/%3E%3C/svg%3E");
  }
  #orb-rim {
    position: absolute;
    inset: 0;
    border-radius: 50%;
    pointer-events: none;
    background: radial-gradient(circle at 48% 45%, transparent 56%, rgba(22, 8, 11, 0.62) 100%);
  }
</style>

<div id="orb-wrap">
  <canvas id="assistant-orb" width="168" height="168"></canvas>
  <div id="orb-texture"></div>
  <div id="orb-rim"></div>
</div>

<script>
(function() {
  const canvas = document.getElementById("assistant-orb");
  const ctx = canvas.getContext("2d");
  const w = canvas.width;
  const h = canvas.height;
  const cx = w / 2;
  const cy = h / 2;

  let angle = 0;
  const speed = 0.015;

  function drawOrb() {
    angle += speed;

    ctx.globalCompositeOperation = "source-over";
    ctx.fillStyle = "#122230";
    ctx.fillRect(0, 0, w, h);

    ctx.globalCompositeOperation = "screen";

    const waves = [
      { rOffset: 22, radius: 74, phase: 0.2,         color1: "rgba(34, 64, 92, 0.85)",     color2: "rgba(18, 34, 48, 0)" },
      { rOffset: 28, radius: 64, phase: 2.0,         color1: "rgba(58, 102, 140, 0.72)",   color2: "rgba(34, 64, 92, 0)" },
      { rOffset: 34, radius: 52, phase: 3.8,         color1: "rgba(134, 176, 212, 0.52)",  color2: "rgba(58, 102, 140, 0)" },
      { rOffset: 26, radius: 58, phase: 5.1, dir: -1, color1: "rgba(22, 42, 60, 0.75)",    color2: "rgba(12, 23, 33, 0)" }
    ];

    waves.forEach((wv) => {
      const dir = wv.dir || 1;
      const a = angle * dir + wv.phase;
      const wobble = Math.sin(angle * 1.5 + wv.phase) * 7;
      const x = cx + Math.cos(a) * (wv.rOffset + wobble);
      const y = cy + Math.sin(a) * (wv.rOffset + wobble);

      const grad = ctx.createRadialGradient(x, y, 8, x, y, wv.radius);
      grad.addColorStop(0, wv.color1);
      grad.addColorStop(1, wv.color2);

      ctx.fillStyle = grad;
      ctx.beginPath();
      ctx.arc(x, y, wv.radius, 0, Math.PI * 2);
      ctx.fill();
    });

    requestAnimationFrame(drawOrb);
  }

  drawOrb();
})();
</script>
""", height=115)

quick_prompt = None
if not st.session_state.messages:
    st.markdown(
        "<p style='text-align: center; color: gray;'>Ask in English or Hindi</p>",
        unsafe_allow_html=True
    )
    
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("🌤️ Bhopal Weather", use_container_width=True):
            quick_prompt = "भोपाल का मौसम कैसा है?"
    with col2:
        if st.button("🇮🇳 हिंदी में बात करें", use_container_width=True):
            quick_prompt = "नमस्ते! तुम मेरी क्या मदद कर सकते हो?"
    with col3:
        if st.button("💡 Tell a fun fact", use_container_width=True):
            quick_prompt = "Tell me an interesting science fact."
# 7. Display Chat History
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# 8. Full-Width Chat Input Bar
text_prompt = st.chat_input("Message AI Assistant...")
prompt = quick_prompt or text_prompt

# 9. Generate Reply
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        for attempt in range(3):
            try:
                response = st.session_state.chat.send_message(prompt)
                break
            except ServerError:
                if attempt < 2:
                    time.sleep(2)
                else:
                    st.warning("AI servers are busy right now. Please try again in a few seconds.")
                    st.stop()

        reply = response.text or "Sorry, I couldn't generate a response. Please try again."
        st.markdown(reply)

    st.session_state.messages.append({"role": "assistant", "content": reply})
    if quick_prompt:
        st.rerun()
