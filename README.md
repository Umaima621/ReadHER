# ReadHer

**ReadHer turns confusing documents into simple language and reads them aloud, helping women with low literacy, dyslexia, or visual impairment understand forms, notices, and medicine leaflets alone.**

Built for the **InnovateHER Hackathon (Girls Who Code)** · Track: **Safety & Accessibility**

[Demo video: add link] · [Live demo: add link, if deployed]

<!-- Add screenshots here, for example: ![ReadHer home page](screenshots/home.png) -->

## The problem

Many women and girls struggle to read the documents that affect their lives: a medicine leaflet, a school notice, a bill, a medical report. The cause can be low literacy, dyslexia, a visual impairment, or just very complicated wording. Often no one is available to explain it, and misunderstanding a deadline, an amount, or a dose can have real consequences.

## What ReadHer does

1. **Add a document:** upload a photo or PDF, or paste text.
2. **Choose a language:** type any language or pick from 55+ suggestions.
3. **Get a clear result:** a short summary, grouped points under headings, and key points that include every deadline, amount, and action.
4. **Listen:** read the result aloud with an adjustable speed.

Also included:
- Easy-reading mode (larger text, more spacing, softer background)
- Right-to-left display for languages such as Arabic and Urdu
- Built-in example documents (medicine leaflet, school notice, utility bill)
- Clear text, remove file, and start over buttons
- Limits of 4,000 characters of text and 8 MB per file
- No accounts and no saved documents

## How it works

```
Browser (index.html) → Flask server → AI (Gemini or Claude) → JSON → Browser shows it and reads it aloud
```

- **Frontend:** HTML, CSS, and JavaScript. The font is Atkinson Hyperlegible, designed for low-vision readers. Speech uses the browser's built-in `SpeechSynthesis`.
- **Backend:** Python and Flask. The server keeps the API key private, checks file type, file size, text length, and the language field, and sends the document to the AI.
- **AI:** reads photos, PDFs, and text directly (no separate OCR step) and returns structured JSON: summary, sections, key points, the language's voice code, and text direction.
- **Reliability:** retries when the AI is busy, fallback models, and friendly error messages.

The prompt (`INSTRUCTIONS` in the server file) tells the AI to keep numbers and dates exact, keep words like "mildly" and "must" as strong as in the original, avoid adding its own advice, and remind the reader to ask a doctor, pharmacist, bank, or official when a document is about health, money, or legal matters.

## Project structure

```
readher/
├── app_gemini.py        Server using the Google Gemini API
├── app.py               Same server using the Anthropic (Claude) API
├── templates/
│   └── index.html       The whole page: layout, styling, JavaScript
├── samples/             Fictional test documents (PDF and PNG)
├── requirements.txt     Python libraries
├── .env.example         Template for your secret key
└── .gitignore           Keeps .env and venv out of GitHub
```

## Run it yourself

You need Python 3.9 or newer and an API key for either Google Gemini or Anthropic.

```bash
# 1. Create and activate a virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
source venv/bin/activate       # Mac / Linux

# 2. Install the libraries
pip install -r requirements.txt

# 3. Add your key: copy .env.example to .env, then edit .env
copy .env.example .env         # Windows
cp .env.example .env           # Mac / Linux

# 4. Run (pick one)
python app_gemini.py           # uses GEMINI_API_KEY
python app.py                  # uses ANTHROPIC_API_KEY
```

Then open http://127.0.0.1:5000

**Keep your key secret.** `.env` is listed in `.gitignore`. Never paste a key into the code or commit it.

Try the files in `samples/` to test uploads. They are fictional and contain no real person's data.

## Where to change things

| To change | Edit |
|---|---|
| How the AI behaves or writes | `INSTRUCTIONS` in the server file |
| The AI model | `MODELS` in `app_gemini.py` or `MODEL` in `app.py` |
| Colors and text size | the `:root{...}` variables in `index.html` |
| Language suggestions | the `<datalist id="languages">` in `index.html` |
| Text and file limits | `MAX_CHARS` and `MAX_CONTENT_LENGTH` in the server file, and `MAX_CHARS`, `MAX_MB` in `index.html` |

## Accessibility

High-contrast colors, visible keyboard focus, labeled inputs, error messages announced to screen readers (`role="alert"`), easy-reading mode, plain-language output, audio output, and any-language support.

## Limitations

- AI can make mistakes. ReadHer is a reading aid, **not** a medical, legal, or financial authority. Always check important details with a professional or the original document.
- Quality varies by language, and is lower for less common ones.
- Read-aloud voices depend on the user's browser and device. Some languages may have no voice installed.
- Documents are sent to the AI provider to be processed. ReadHer itself does not save them.
- Photos that are blurry or poorly lit may not be read correctly.

## What's next

- Ask questions about a document, by voice or text ("When do I have to pay?")
- Highlight each sentence as it is read aloud
- Better local voices and more language testing
- Optional private accounts to save documents, only if users want them
- Testing with real users and literacy organizations

## Built with

Python, Flask, JavaScript, HTML, CSS, Google Gemini API (and optionally the Anthropic API), Web Speech API.

## License

[Choose a license, for example MIT, or remove this section.]
