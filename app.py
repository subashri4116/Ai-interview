import streamlit as st
import cv2
import numpy as np
import speech_recognition as sr
import base64

# -----------------------------
# PAGE CONFIG
# -----------------------------
st.set_page_config(page_title="AI Interview System", layout="wide")

# -----------------------------
# BACKGROUND IMAGE FUNCTION
# -----------------------------
def set_bg(image_file):
    with open(image_file, "rb") as f:
        encoded = base64.b64encode(f.read()).decode()

    bg = f"""
    <style>
    .stApp {{
        background-image: url("data:image/png;base64,{encoded}");
        background-size: cover;
        background-attachment: fixed;
    }}

    .block-container {{
        background-color: rgba(255,255,255,0.85);
        padding: 20px;
        border-radius: 15px;
    }}
    </style>
    """
    st.markdown(bg, unsafe_allow_html=True)

# 👉 Put your image name here (keep inside project folder)
set_bg("bg.jpg")

# -----------------------------
# TITLE
# -----------------------------
st.title("🤖 AI Virtual Interview System")
st.write("Voice + Webcam + Anti-Cheat + Smart Scoring System")

# -----------------------------
# QUESTIONS
# -----------------------------
questions = [
    "What is HTML?",
    "Explain HTML heading tags.",
    "What is div tag?",
    "Difference between HTML and CSS?",
    "What is form tag?"
]

keywords = [
    ["hypertext", "markup", "language"],
    ["h1", "h2", "heading"],
    ["division", "container"],
    ["css", "style", "difference"],
    ["input", "form", "submit"]
]

# -----------------------------
# SESSION STATE
# -----------------------------
if "i" not in st.session_state:
    st.session_state.i = 0
    st.session_state.scores = []
    st.session_state.answers = []
    st.session_state.suspicious = 0
    st.session_state.answer = ""

# -----------------------------
# FACE DETECTION
# -----------------------------
face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)

def detect_face(image):
    if image is None:
        return "NO_FACE"

    file_bytes = np.asarray(bytearray(image.read()), dtype=np.uint8)
    frame = cv2.imdecode(file_bytes, 1)

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.3, 5)

    if len(faces) == 0:
        return "NO_FACE"
    elif len(faces) > 1:
        return "MULTIPLE"
    return "OK"

# -----------------------------
# VOICE TO TEXT
# -----------------------------
def voice_to_text():
    r = sr.Recognizer()
    try:
        with sr.Microphone() as source:
            st.info("🎤 Listening...")
            r.adjust_for_ambient_noise(source, duration=1)
            audio = r.listen(source, timeout=10, phrase_time_limit=10)

        return r.recognize_google(audio).lower()

    except:
        return "⚠ Error / No speech"

# -----------------------------
# SCORING
# -----------------------------
def score_answer(ans, keys):
    score = 0
    for k in keys:
        if k in ans:
            score += 2
    return min(score, 10)

# -----------------------------
# CAMERA
# -----------------------------
st.subheader("📷 Live Proctoring Check")
image = st.camera_input("Capture Face")

if image:
    status = detect_face(image)

    if status == "NO_FACE":
        st.error("No face detected ❌")
        st.session_state.suspicious += 1
    elif status == "MULTIPLE":
        st.error("Multiple faces detected ❌")
        st.session_state.suspicious += 2
    else:
        st.success("Face Verified ✅")

# -----------------------------
# INTERVIEW FLOW
# -----------------------------
if st.session_state.i < len(questions):

    q = questions[st.session_state.i]
    st.subheader(f"Q{st.session_state.i+1}: {q}")

    mode = st.radio("Answer Mode", ["Text", "Voice"])

    if mode == "Text":
        st.session_state.answer = st.text_area("Type your answer")

    if mode == "Voice":
        if st.button("🎤 Start Recording"):
            text = voice_to_text()
            st.session_state.answer = text
            st.success(text)

    if st.button("Submit Answer"):

        ans = st.session_state.answer

        if ans.strip() == "" or "⚠" in ans:
            st.warning("Invalid answer")
        else:
            score = score_answer(ans.lower(), keywords[st.session_state.i])

            st.session_state.scores.append(score)
            st.session_state.answers.append(ans)

            st.success(f"Score: {score}/10")

            st.session_state.i += 1
            st.session_state.answer = ""
            st.rerun()

# -----------------------------
# RESULT PAGE
# -----------------------------
else:
    st.header("🎯 Interview Completed")

    total = sum(st.session_state.scores)
    max_score = len(questions) * 10

    st.metric("Final Score", f"{total}/{max_score}")
    st.metric("Suspicious Activity", st.session_state.suspicious)

    if st.session_state.suspicious > 2:
        st.error("❌ Candidate Flagged (Cheating Detected)")
    else:
        st.success("✅ Candidate Passed")

    st.subheader("📄 Full Report")

    for i in range(len(questions)):
        st.write(f"Q{i+1}: {questions[i]}")
        st.write(f"A: {st.session_state.answers[i]}")
        st.write(f"Score: {st.session_state.scores[i]}")
        st.write("---")

    if st.button("🔄 Restart"):
        st.session_state.i = 0
        st.session_state.scores = []
        st.session_state.answers = []
        st.session_state.suspicious = 0
        st.session_state.answer = ""
        st.rerun()
