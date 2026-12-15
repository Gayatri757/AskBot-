
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai.errors import APIError

from prompts import SYSTEM_PROMPT


# --------------------------------------------------
# Load environment variables securely
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY is missing from backend/.env")


# --------------------------------------------------
# Initialize Gemini client
# --------------------------------------------------

client = genai.Client(api_key=API_KEY)

MODEL_NAME = "gemini-3.5-flash-lite"


# --------------------------------------------------
# Gemini response generation
# --------------------------------------------------

def generate_with_retry(contents, config):
    """
    Generate a response and retry temporary server errors.
    """

    for attempt in range(3):

        try:
            return client.models.generate_content(
                model=MODEL_NAME,
                contents=contents,
                config=config
            )

        except APIError as error:

            if error.code in (429, 500, 502, 503, 504) and attempt < 2:

                wait_time = 2 ** (attempt + 1)

                print(
                    f"Gemini temporarily unavailable. "
                    f"Retrying in {wait_time} seconds..."
                )

                time.sleep(wait_time)

            else:
                raise


# --------------------------------------------------
# AI chat response
# --------------------------------------------------


def get_ai_response(
    history,
    language="Auto",
    length="Balanced",
    tone="Friendly",
    mode=None
):
    """
    Generate an AI response using conversation history
    and the user's selected preferences.
    """

    # Find the latest message written by the user
    latest_user_message = ""

    for message in reversed(history):
        if message.get("role") == "user":
            latest_user_message = message.get("text", "").strip()
            break

    if not latest_user_message:
        raise ValueError("No user message found.")

    # Explicit language instructions
    if language == "Auto":
        language_instruction = """
        LANGUAGE MODE: AUTOMATIC DETECTION

        Detect the language of the LATEST USER MESSAGE.

        IMPORTANT:
        - If the latest user message is in English, reply entirely in English.
        - If it is in Hindi, reply in Hindi.
        - If it is in Marathi, reply in Marathi.
        - If it is in Gujarati, reply in Gujarati.
        - If it is in Hinglish (Hindi written using English letters),
          reply naturally in Hinglish.
        - Apply the same principle to Tamil, Telugu, Bengali and other
          supported languages.
        - Follow the language of the latest user message, not previous
          assistant responses.
        - Do not default to Hindi.
        - Do not translate the question unless requested.
        - Keep programming keywords and code syntax unchanged.
        """
    else:
        language_instruction = f"""
        LANGUAGE MODE: MANUAL SELECTION

        The user explicitly selected {language}.
        Reply entirely in {language}, regardless of the language
        used in previous messages.
        Keep code and technical keywords unchanged where appropriate.
        """

    instructions = f"""
    {language_instruction}

    RESPONSE LENGTH: {length}
    COMMUNICATION TONE: {tone}

    Always answer the latest user question.
    Keep answers accurate, relevant and useful.
    """

    modes = {
        "simple": "Explain the topic in very simple language.",
        "example": "Explain using a practical real-world example.",
        "steps": "Explain the topic step by step.",
        "summary": "Give a concise summary of the topic.",
        "quiz": "Create a short quiz based on the conversation.",
        "interview": "Provide relevant technical interview questions."
    }

    if mode in modes:
        instructions += "\nSpecial request: " + modes[mode]

    # Convert conversation history into Gemini format
    contents = []

    for message in history:
        role = message.get("role")
        message_text = message.get("text", "").strip()

        if not message_text:
            continue

        gemini_role = "model" if role == "assistant" else "user"

        contents.append(
            types.Content(
                role=gemini_role,
                parts=[
                    types.Part.from_text(text=message_text)
                ]
            )
        )

    response = generate_with_retry(
        contents=contents,
        config=types.GenerateContentConfig(
            system_instruction=(
                SYSTEM_PROMPT + "\n" + instructions
            ),
            temperature=0.3,
            max_output_tokens=800
        )
    )

    if not response.text:
        return "Sorry, I couldn't generate a response. Please try again."

    return response.text.strip()


    # Explanation and learning modes

    modes = {
        "simple": "Explain the topic in very simple language.",
        "example": "Explain using a practical real-world example.",
        "steps": "Explain the topic step by step.",
        "summary": "Give a concise summary of the topic.",
        "quiz": "Create a short quiz based on the conversation.",
        "interview": "Provide relevant technical interview questions."
    }

    if mode in modes:
        instructions += "\nSpecial request: " + modes[mode]

    # Convert conversation history into Gemini format

    contents = []

    for message in history:

        role = message.get("role")
        message_text = message.get("text", "").strip()

        if not message_text:
            continue

        gemini_role = (
            "model" if role == "assistant" else "user"
        )

        contents.append(
            types.Content(
                role=gemini_role,
                parts=[
                    types.Part.from_text(text=message_text)
                ]
            )
        )

    if not contents:
        raise ValueError(
            "Conversation history cannot be empty."
        )

    # Generate response with retry support

    response = generate_with_retry(
        contents=contents,
        config=types.GenerateContentConfig(
            system_instruction=(
                SYSTEM_PROMPT + "\n" + instructions
            ),
            temperature=0.7,
            max_output_tokens=800
        )
    )

    if not response.text:
        return (
            "Sorry, I couldn't generate a response. "
            "Please try again."
        )

    return response.text.strip()


# --------------------------------------------------
# Voice transcription
# --------------------------------------------------

def transcribe_audio(audio_bytes, mime_type="audio/wav"):
    """
    Convert recorded speech into text using Gemini.

    Supports multilingual speech and preserves
    the original spoken language.
    """

    if not audio_bytes:
        raise ValueError("No audio was received.")

    transcription_prompt = """
    Transcribe exactly what the speaker says.

    Preserve the original language.

    Support Hindi, Marathi, Gujarati, English,
    Hinglish and natural language switching.

    Do not translate, summarize or add explanations.

    Return only the transcription.
    """

    response = generate_with_retry(
        contents=[
            types.Part.from_bytes(
                data=audio_bytes,
                mime_type=mime_type
            ),
            transcription_prompt
        ],
        config=types.GenerateContentConfig(
            max_output_tokens=1000
        )
    )

    if not response.text:
        return ""

    return response.text.strip()
