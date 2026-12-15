# AskBot – Multilingual AI Assistant

**One AI. Every Language. Every Voice. Every Question.**

AskBot is a multilingual AI-powered assistant designed to make learning, communication, and information access easier. It allows users to interact naturally through text and voice, receive AI-generated responses, and explore topics through different learning modes.

## ✨ Features

- **Multilingual Conversations:** Interact in English, Hindi, Marathi, Gujarati, and other supported languages.
- **AI-Powered Responses:** Generate contextual responses using Google's Gemini API.
- **Voice Input:** Speak your questions using microphone-based audio input.
- **Text-to-Speech:** Listen to responses with browser-based speech synthesis, including Listen, Pause, and Stop controls.
- **Flexible Response Modes:** Adjust response length and assistant personality.
- **Learning Assistance:** Explain concepts, summarize content, generate examples, quizzes, and interview questions.
- **Interactive Chat:** Continue conversations with contextual chat history.
- **Regenerate & Retry:** Generate alternative responses or retry failed requests.
- **Conversation Export:** Export conversations in Markdown format.
- **Theme Customization:** Switch between light and dark modes.

## 🏗️ Architecture

AskBot follows a frontend-backend architecture.

```text
                USER
                  |
                  v
       Streamlit Frontend
          (web/app.py)
                  |
                  | HTTP Requests
                  v
          Flask REST API
        (backend/app.py)
                  |
                  v
           AI Engine
       (backend/ai_engine.py)
                  |
                  v
            Gemini API
                  |
                  v
         AI-Generated Response
                  |
                  v
       Streamlit Chat Interface
```

## 🛠️ Tech Stack

| Component | Technology |
|---|---|
| Frontend | Streamlit |
| Backend | Python, Flask |
| AI Integration | Google Gemini API |
| API Communication | REST API, Requests |
| Voice Input | Streamlit Mic Recorder |
| Text-to-Speech | Browser SpeechSynthesis |
| Environment Management | Python dotenv |

## 📁 Project Structure

```text
AskBot/
│
├── backend/
│   ├── app.py
│   ├── ai_engine.py
│   ├── prompts.py
│   └── test_ai.py
│
├── web/
│   └── app.py
│
├── requirements.txt
├── .gitignore
└── README.md
```

## ⚙️ Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/AskBot.git
cd AskBot
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it:

**Windows PowerShell**
```powershell
.\venv\Scripts\Activate.ps1
```

**macOS/Linux**
```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the Gemini API key

Create a `.env` file inside the `backend/` directory:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Get an API key from [Google AI Studio](https://aistudio.google.com/apikey).

**Important:** Never upload your `.env` file or expose your API key on GitHub.

### 5. Run the Flask backend

Open a terminal from the project root:

```bash
cd backend
python app.py
```

### 6. Run the Streamlit frontend

Open another terminal from the project root, activate the virtual environment, and run:

```bash
streamlit run web/app.py
```

Make sure the frontend's API URL points to the running Flask backend.

## 🔐 Security

- API credentials are stored in environment variables.
- `.env` files are excluded through `.gitignore`.
- The virtual environment and Python cache files are excluded from version control.
- Never commit API keys, passwords, or other sensitive credentials.

## 🚀 Future Enhancements

- Persistent user accounts and conversation history.
- Additional language and speech support.
- Document-based question answering.
- More advanced learning and personalized assistance modes.
- Improved deployment and scalability.

## 👩‍💻 Developer

**Gayatri Adatiya**

B.E. – Artificial Intelligence & Data Science

[GitHub](https://github.com/Gayatri757) · [LinkedIn](https://www.linkedin.com/in/gayatriadatiya/)

---

*AskBot – Making AI conversations accessible across languages and voices.*
