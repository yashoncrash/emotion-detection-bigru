import json
from urllib import error as url_error
from urllib import request as url_request

import streamlit as st

API_URL = "http://127.0.0.1:8000/predict"

# emotion: (main emoji, rain emojis, background color, cringe line)
MOODS = {
    "sadness": ("😭", "😭💔🥀🌧️", "#BFD7FF", "bestie noooo, who hurt u 🥺👉👈"),
    "joy": ("🤩", "🤩✨🎉💃", "#FFE66D", "slayyy!! main character energy 💅✨"),
    "love": ("🥰", "🥰💘😘🌹", "#FFC2DD", "uwu someone is down BAD 😳💞"),
    "anger": ("🤬", "🤬🔥💢👊", "#FFADA0", "sir this is a Wendy's 😤 calm down"),
    "fear": ("😱", "😱👻💀🫣", "#D5C6FF", "bro is shaking in his chappals 🫠"),
    "surprise": ("🤯", "🤯😲🎊⚡", "#B8F2D0", "NO WAYYY!! plot twist fr fr 👀🍿"),
}

st.set_page_config(page_title="Mood Detector 3000", page_icon="🤪")

result = st.session_state.get("result")
bg = MOODS[result["emotion"]][2] if result else "#FFF1B8"

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Bungee&family=Comic+Neue:wght@700&display=swap');
.stApp { background: __BG__; transition: background .6s; }
.stApp, .stApp p, .stApp label { color: #1d1135; font-family: 'Comic Neue', cursive; }
header[data-testid="stHeader"] { background: transparent; }
.title { font-family: 'Bungee', sans-serif; font-size: clamp(2rem, 7vw, 3.2rem);
  text-align: center; line-height: 1.1; text-shadow: 4px 4px 0 #fff; margin-bottom: 1rem; }
.stTextArea textarea { background: #fff; color: #1d1135; caret-color: #1d1135; font-size: 1.1rem; }
.stButton button { width: 100%; background: #fff; border: 3px solid #1d1135;
  border-radius: 14px; box-shadow: 4px 4px 0 #1d1135; }
.stButton button:active { transform: translate(4px, 4px); box-shadow: none; }
.card { background: #fff; border: 4px solid #1d1135; border-radius: 28px;
  box-shadow: 8px 8px 0 #1d1135; text-align: center; padding: 1.5rem; margin: 1.5rem 0; }
.face { font-size: 6rem; animation: wobble .8s ease-in-out infinite alternate; }
.name { font-family: 'Bungee', sans-serif; font-size: 2rem; }
.bar { background: #eee; border-radius: 99px; height: 14px; margin-bottom: 10px; }
.fill { background: #1d1135; border-radius: 99px; height: 14px; }
.drop { position: fixed; top: -10vh; font-size: 2.2rem; pointer-events: none;
  z-index: 999; animation: fall 3.5s linear forwards; }
@keyframes wobble { from { transform: rotate(-12deg); } to { transform: rotate(12deg) scale(1.15); } }
@keyframes fall { to { transform: translateY(125vh) rotate(360deg); } }
@media (prefers-reduced-motion: reduce) { .face { animation: none; } .drop { display: none; } }
</style>
"""
st.markdown(CSS.replace("__BG__", bg), unsafe_allow_html=True)
st.markdown('<div class="title">🤪 Mood Detector 3000 🔮</div>', unsafe_allow_html=True)


def set_example(sentence):
    st.session_state["text"] = sentence
    st.session_state.pop("result", None)


examples = {
    "😂 Happy": "i feel so happy and excited about my new job",
    "🥲 Sad": "i feel really lonely and miserable today",
    "😡 Angry": "i am so angry that he lied to me again",
}
for column, (label, sentence) in zip(st.columns(3), examples.items()):
    column.button(label, on_click=set_example, args=(sentence,))

text = st.text_area("Spill the tea ☕ (in English)", key="text",
                    placeholder="i feel like...")

if st.button("🔮 Read my mood"):
    st.session_state.pop("result", None)
    if not text.strip():
        st.warning("Type something first, bestie 🙄")
    else:
        try:
            with st.spinner("Peeking into your soul... 👁️👄👁️"):
                response = requests.post(API_URL, json={"text": text}, timeout=60)
            if response.status_code == 200:
                st.session_state["result"] = response.json()
                st.session_state["rain"] = True
                st.rerun()
            elif response.status_code == 400:
                st.warning(response.json()["detail"])
            else:
                st.error(f"API error {response.status_code}. Check the FastAPI terminal.")
        except requests.exceptions.RequestException:
            st.error("Cannot reach the API. Start it with: uvicorn main:app --reload")

if result:
    emotion = result["emotion"]
    face, rain, _, line = MOODS[emotion]

    st.markdown(
        f'<div class="card"><div class="face">{face}</div>'
        f'<div class="name">{emotion.upper()}</div>'
        f'<p>{line}</p><p>{result["confidence"]:.0%} sure</p></div>',
        unsafe_allow_html=True,
    )

    # Rain only once, right after a new prediction
    if st.session_state.pop("rain", False):
        drops = "".join(
            f'<span class="drop" style="left:{(i * 37) % 96}%;'
            f'animation-delay:{(i % 8) * 0.25}s">{rain[i % len(rain)]}</span>'
            for i in range(28)
        )
        st.markdown(drops, unsafe_allow_html=True)

    scores = sorted(result["all_scores"].items(), key=lambda x: x[1], reverse=True)
    for name, score in scores:
        st.markdown(
            f'{MOODS[name][0]} {name}: {score:.1%}'
            f'<div class="bar"><div class="fill" style="width:{score * 100}%"></div></div>',
            unsafe_allow_html=True,
        )