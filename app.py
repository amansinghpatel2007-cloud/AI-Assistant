import time
import requests
import streamlit as st
from google import genai
from google.genai import types
from google.genai.errors import ServerError

# 1. Page Configuration
st.set_page_config(page_title="AI Assistant", page_icon="🪄", layout="centered")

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
    st.session_state.chat = client.chats.create(
        model="gemini-3.5-flash-lite",
        config=types.GenerateContentConfig(
            system_instruction=(
                "You are a helpful, friendly AI Assistant. Follow these strict language rules:\n"
                "1. If the user writes in English, reply ONLY in clear, natural English.\n"
                "2. If the user writes in Hindi (either in Devanagari script or Romanized Hindi/Hinglish), "
                "reply strictly in natural Hindi using Devanagari script (हिंदी में).\n"
                "3. Keep responses clear, helpful, and easy to read.\n"
                "4. Use your weather tool whenever asked about current weather, and translate the weather details "
                "into the user's chosen language."
            ),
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

# 6. Centered Rotating Fluid Orb & Quick Prompts
st.markdown("""
    <style>
    @keyframes swirlClockwise {
        0% { transform: rotate(0deg) scale(1.06); }
        50% { transform: rotate(180deg) scale(1.16); }
        100% { transform: rotate(360deg) scale(1.06); }
    }
    @keyframes swirlCounter {
        0% { transform: rotate(360deg) scale(1.12); }
        50% { transform: rotate(180deg) scale(1.02); }
        100% { transform: rotate(0deg) scale(1.12); }
    }
    #assistant-orb {
        position: relative;
        width: 72px;
        height: 72px;
        margin: 1.5rem auto 1.5rem auto;
        border-radius: 50%;
        overflow: hidden;
        background: #030712;
        box-shadow: inset 0 2px 5px rgba(125, 211, 252, 0.35), inset 0 -8px 16px rgba(0, 0, 0, 0.96);
    }
    /* Deep indigo and cobalt fluid base */
    #assistant-orb::before {
        content: "";
        position: absolute;
        inset: -30%;
        background: conic-gradient(
            from 0deg,
            #030712 0%,
            #1e1b4b 25%,
            #1d4ed8 48%,
            #38bdf8 58%,
            #312e81 76%,
            #030712 100%
        );
        filter: blur(7px);
        animation: swirlClockwise 9s linear infinite;
    }
    /* Secondary sapphire wave + glass highlight */
    #assistant-orb::after {
        content: "";
        position: absolute;
        inset: -15%;
        border-radius: 50%;
        background:
            radial-gradient(circle at 30% 25%, rgba(186, 230, 253, 0.28) 0%, transparent 42%),
            conic-gradient(from 180deg, rgba(3, 7, 18, 0.7) 0%, rgba(37, 99, 235, 0.55) 40%, rgba(30, 27, 75, 0.8) 75%, rgba(3, 7, 18, 0.7) 100%);
        filter: blur(5px);
        animation: swirlCounter 12s linear infinite;
    }
    </style>
    <div style="width: 100%; display: flex; justify-content: center;">
        <div id="assistant-orb"></div>
    </div>
""", unsafe_allow_html=True)

quick_prompt = None
if not st.session_state.messages:
    st.markdown("<p style='text-align: center; color: gray;'>Ask in English or Hindi</p>", unsafe_allow_html=True)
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
