# Wisp AI — Your Pocket-Sized Study Companion

**Wisp AI** is an original, sky-blue dragon conversational AI study companion built with **Python**, **Streamlit**, and the official **Google Gen AI SDK (`google-genai`)** for **Generative AI Internship — Week 02, Task 02: Conversational Chatbot with Session Memory**.

---

## Key Features

- **Genuine Multi-Turn Session Memory (`st.session_state`)**:
  - Stores user and assistant turns in active `st.session_state`.
  - Sends formatted conversation history (`types.Content`) alongside Wisp's consistent system prompt on every Gemini API call so follow-up questions naturally reference earlier turns.
  - Clearly distinguishes **temporary active-session memory** from permanent storage (resets on **Clear Chat** or browser refresh).
- **4 Learning Modes**:
  - **Study Buddy**, **Coding Companion**, **Quiz Mode**, and **Simple Explanation**.
- **5 Quick Actions**:
  - *Explain this more simply*, *Give me an example*, *Summarize this*, *Quiz me on this topic*, and *Give me a hint*.
- **Dynamic Baby Sky-Blue Dragon Mascot (`assets/`)**:
  - Original cached local SVG illustrations for **Happy**, **Thinking**, **Excited**, and **Sleepy** moods.
- **Meaningful Gamification (`Wisp's Learning Journey`)**:
  - Awards XP, Starlight Stars, Scholar Ranks, and Achievements **only for completed study activities**.
- **Wisp's Treasure Chest**:
  - Save helpful AI explanations, filter saved notes by learning mode, and remove items anytime.
- **Study Tools & Performance**:
  - Live Focus/Break countdown timer (`25m`, `15m`, `5m`), conversation counter, Markdown export, lazy Gemini client initialization, `@st.cache_resource` client reuse, and `lru_cache` static assets/prompts.

---

## Running Locally

```bash
cd dragon_companion
python -m pip install -r requirements.txt
Copy-Item .env.example .env   # then add your GEMINI_API_KEY
python -m streamlit run app.py
```

## Deploying to Streamlit Community Cloud

1. Push `dragon_companion` to GitHub (never commit `.env` or `.streamlit/secrets.toml`).
2. Create an app at [share.streamlit.io](https://share.streamlit.io/) pointing to `dragon_companion/app.py`.
3. Add `GEMINI_API_KEY = "your_actual_gemini_api_key"` under **Advanced settings → Secrets**.
