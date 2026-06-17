import streamlit as st
import json
import os
from google import genai
from dotenv import load_dotenv

# Automatically load a local .env file if available during offline execution
load_dotenv()

# Extract the key variable quietly from the runtime environment instance
api_key = os.getenv("GEMINI_API_KEY")

# Hard structural boundary checking to guarantee runtime safety
if not api_key:
    st.error("⚠️ System Error: GEMINI_API_KEY configuration variable missing. Provide a valid token inside Streamlit Secrets.")
    st.stop()

# Instantiate the official Google GenAI pipeline engine
client = genai.Client(api_key=api_key)

# ─── FRONTEND WORKSPACE PAGE SETUP ───
st.set_page_config(
    page_title="AI Study Buddy",
    page_icon="🎓",
    layout="centered"
)

st.title("🎓 AI-Powered Study Buddy")
st.write("Deconstruct dense academic text, summarize files, and generate interactive quizzes instantly.")
st.markdown("---")

# ─── STATE STABILITY DEFINITIONS ───
# Establishes internal key-value storage variables across hot-reloading loops
if "quiz_data" not in st.session_state:
    st.session_state.quiz_data = None
if "last_topic" not in st.session_state:
    st.session_state.last_topic = ""
if "last_mode" not in st.session_state:
    st.session_state.last_mode = ""

# ─── CONTROL CONTROLLER AND INPUTS ───
topic = st.text_area(
    "📥 Paste your text or specify a core learning concept:",
    placeholder="Paste a textbook excerpt or prompt a topic (e.g., 'Mitochondrial DNA', 'Newtonian Mechanics')...",
    height=150
)

mode = st.radio(
    "Select Assistant Mode:",
    ["💡 Simple Explanation", "📝 Summarize Content", "🧠 Interactive Quiz"],
    horizontal=True
)

# Reset Mechanism: Purges current UI state if raw inputs change
if topic != st.session_state.last_topic or mode != st.session_state.last_mode:
    st.session_state.quiz_data = None
    st.session_state.last_topic = topic
    st.session_state.last_mode = mode

# ─── ALGORITHM PIPELINE EXECUTION ───
if st.button("Execute Model Processing ✨", type="primary"):
    if not topic.strip():
        st.warning("Input space cannot be empty. Please provide text data.")
    else:
        with st.spinner("Processing text through Neural Network Model..."):
            
            # Context prompt engineering wrappers
            if mode == "💡 Simple Explanation":
                prompt = f"Explain this topic simply for a beginner using everyday real-world structural analogies: '{topic}'"
            elif mode == "📝 Summarize Content":
                prompt = f"Provide a structural breakdown summary with clear bullet points and core vocabulary definitions of: '{topic}'"
            elif mode == "🧠 Interactive Quiz":
                prompt = f"""Generate a 3-question multiple-choice quiz derived from: '{topic}'. 
                You MUST return your response ONLY as a clean, parsable raw JSON array without markdown formatting wrappers like ```json.
                Follow this exact object schema:
                [
                  {{
                    "question": "Question text here?",
                    "options": ["Choice A", "Choice B", "Choice C", "Choice D"],
                    "answer": "Choice B"
                  }}
                ]"""

            try:
                # Dispatches API calls to the optimal gemini-2.5-flash standard
                response = client.models.generate_content(
                    model='gemini-2.5-flash',
                    contents=prompt
                )
                
                if mode == "🧠 Interactive Quiz":
                    # Sanitizes potential backtick string injections out of the content stream
                    clean_json = response.text.replace("```json", "").replace("```", "").strip()
                    st.session_state.quiz_data = json.loads(clean_json)
                else:
                    st.session_state.quiz_data = response.text

            except Exception as e:
                st.error(f"Execution processing failed: {e}")

# ─── COMPONENT DISPLAY RENDERING ───
if st.session_state.quiz_data:
    st.markdown("### 📋 Generated System Output")
    
    if mode != "🧠 Interactive Quiz":
        st.write(st.session_state.quiz_data)
    else:
        # Step-by-step interactive quiz object rendering
        for idx, q in enumerate(st.session_state.quiz_data):
            st.markdown(f"**Q{idx+1}: {q['question']}**")
            
            choice_key = f"quiz_q_{idx}"
            user_selection = st.radio(
                "Pick your answer:", 
                q['options'], 
                index=None, 
                key=choice_key
            )
            
            if user_selection:
                if user_selection == q['answer']:
                    st.success("Correct! 🎉 Valuable conceptual mastery demonstrated.")
                else:
                    st.error(f"Incorrect response. True matching point is: {q['answer']}")
            st.markdown("---")