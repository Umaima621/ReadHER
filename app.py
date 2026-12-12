"""ReadHer - backend (GEMINI version). Same as app.py, but uses Google's Gemini AI.
Run this file instead of app.py:  python app_gemini.py
"""
import json
import time

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from google import genai
from google.genai import types

load_dotenv()                       # reads your secret key from the .env file
client = genai.Client()             # automatically uses GEMINI_API_KEY
# CHANGE HERE: models are tried in order. If one is busy or its name is not available to your key,
# the app moves to the next. "gemini-flash-latest" always points to Google's newest Flash model.
MODELS = ["gemini-flash-latest", "gemini-3.5-flash-lite"]

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024   # reject uploads over 8 MB

ALLOWED_FILES = {"image/jpeg", "image/png", "image/webp", "image/gif", "application/pdf"}
MAX_CHARS = 4000   # CHANGE HERE: longest pasted text allowed (keep the same number in index.html)


@app.errorhandler(413)
def too_big(e):
    return jsonify(error="That file is too big. Please use a file under 8 MB."), 413

# CHANGE HERE to change how the AI behaves.
INSTRUCTIONS = """You help people who struggle to read understand documents.
Read the document above and reply with ONLY valid JSON, no extra text, in this shape:
{"original_text": "the full text you read from the document",
 "simple_text": "2 to 3 short sentences: what this document is and its main message",
 "sections": [{"heading": "2 to 4 word heading", "points": ["one short point", "another short point"]}],
 "key_points": ["the most important things the reader must remember or do"],
 "language_code": "the BCP-47 code of LANGUAGE, for example en-US, es-ES or ur-PK",
 "right_to_left": true or false (true only if LANGUAGE is written right to left)}
Rules:
- Write simple_text, sections and key_points in LANGUAGE.
- Use 2 to 4 sections. Group related information under a clear heading (for example what the document says, what to do, dates and amounts). Each point is one short sentence. Use several points where the content is a list (results, steps, amounts, dates); use a single point where it is just one idea.
- Give up to 5 key points. Always include every deadline, appointment, payment, amount and action the reader must take, and WHEN each is due.
- Keep every number, date, name and amount exactly correct. Never invent anything.
- Keep words like "mildly", "slightly", "may" or "must" exactly as strong as in the document.
- If the document lists results, scores or measurements, say which ones the document marks as outside the normal range, and do not judge them yourself.
- Explain difficult words in simple language.
- Do not use dashes, bullets, asterisks or other symbols inside the text.
- Do not copy the whole document back. Keep everything short enough to read in a few minutes.
- If the document is about health, money or legal matters, do not add your own advice. Make the last point of the last section a short note to ask a doctor, pharmacist, bank, or official if unsure.
- If the text is unreadable, say so in simple_text and use empty lists for sections and key_points."""


def ask_ai(parts):
    """Ask Gemini. Try each model in MODELS; if one fails (busy, rate-limited, or name not found), try the next."""
    last_error = None
    for model in MODELS:
        for attempt in range(2):
            try:
                return client.models.generate_content(
                    model=model,
                    contents=parts,
                    config=types.GenerateContentConfig(response_mime_type="application/json"),
                )
            except Exception as e:
                last_error = e
                busy = "503" in str(e) or "UNAVAILABLE" in str(e) or "429" in str(e)
                if not busy:
                    break              # e.g. model not found: skip straight to the next model
                time.sleep(2)          # busy: wait 2 seconds, then retry this model once
    raise last_error


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/simplify", methods=["POST"])
def simplify():
    language = request.form.get("language", "English").strip()
    # The language is typed by the user and goes into the AI prompt, so only allow a plain language name
    if not (2 <= len(language) <= 40 and all(c.isalpha() or c in " -()'" for c in language)):
        language = "English"
    text = request.form.get("text", "").strip()
    file = request.files.get("file")
    if len(text) > MAX_CHARS:
        return jsonify(error=f"The text is too long. Please keep it under {MAX_CHARS} characters."), 400

    parts = []   # what we send to the AI: the document first, then our instructions
    if file and file.filename:
        if file.mimetype not in ALLOWED_FILES:
            return jsonify(error="Please upload a photo (JPG, PNG) or a PDF."), 400
        parts.append(types.Part.from_bytes(data=file.read(), mime_type=file.mimetype))
    elif text:
        parts.append(text)
    else:
        return jsonify(error="Paste some text or upload a file first."), 400

    parts.append(INSTRUCTIONS.replace("LANGUAGE", language))

    try:
        reply = ask_ai(parts)
        raw = reply.text.replace("```json", "").replace("```", "").strip()
        return jsonify(json.loads(raw))
    except json.JSONDecodeError:
        return jsonify(error="The AI answer was not readable. Please try again."), 502
    except Exception as e:
        if "503" in str(e) or "UNAVAILABLE" in str(e) or "429" in str(e):
            return jsonify(error="The AI is very busy right now. Please wait a few seconds and press the button again."), 503
        return jsonify(error=f"Could not reach the AI: {e}"), 500


if __name__ == "__main__":
    app.run(debug=True)
