# Fake job detector — frontend

A React + Vite UI for submitting a job posting (title, company, salary,
description) and displaying a fraud-detection result: verdict, confidence
score, and a list of flagged red signals.

## Project structure

```
frontend/
  index.html
  vite.config.js         <- temporary stand-in backend, for local testing only
  src/
    main.jsx              <- React entry point
    App.jsx
    index.css             <- all styling
    components/
      JobForm.jsx          <- the form + submit logic
      ResultReport.jsx      <- verdict / confidence / flags display
    api/
      detectFakeJob.js      <- the module that talks to your backend
```

## Running it

### 1. Install dependencies

```bash
cd frontend
npm install
```

### 2. Start a backend to talk to

```bash
cd backend
pip install -r requirements.txt
playwright install chromium
uvicorn main:app --reload --port 8000
```

This starts the FastAPI backend on `http://localhost:8000`. Company lookup
first tries a normal HTML fetch, then falls back to a headless Chromium page
load for sites that block bots or render content with JavaScript.

**Option B — point it at your real backend** once you build one. By
default the frontend calls `http://localhost:8000/api/detect`. Change
this by creating a `.env` file in `frontend/`:

```
VITE_API_BASE_URL=http://localhost:5000
```

### 3. Start the frontend

In a separate terminal:

```bash
npm run dev
```

Visit the URL it prints (usually `http://localhost:5173`).

## API contract

The frontend sends a POST request to `{BASE_URL}/api/detect` with:

```json
{
  "title": "Senior Data Entry Clerk",
  "company": "Acme Logistics LLC",
  "salary": "$45,000 - $50,000 per year",
  "description": "Full job description text..."
}
```

It expects a response shaped like:

```json
{
  "label": "fake",
  "confidence": 82,
  "flags": [
    { "text": "Unusually high pay for the listed role.", "severity": "high" },
    { "text": "Requests contact via personal email.", "severity": "medium" }
  ]
}
```

- `label`: `"fake"` or `"real"`
- `confidence`: number 0-100
- `flags`: array of `{ text, severity }`, where severity is `"high"`,
  `"medium"`, or `"low"`. Can be an empty array.

Build your real backend to match this contract and the UI will work
without any frontend changes.

## Suggested backend stack

Since the detection logic will likely involve NLP/ML, **Python + FastAPI**
is a solid choice:
- Easy to wire up scikit-learn, spaCy, or a transformer model
- Built-in request validation via Pydantic
- Auto-generated docs at `/docs`

A reasonable feature set to train on (see the EMSCAD dataset for
inspiration): job title, description text, company profile presence,
salary range sanity checks, contact method (company domain vs personal
email), presence of upfront fees, telecommuting flag, required
experience/education fields.
