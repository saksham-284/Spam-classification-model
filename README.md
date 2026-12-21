# Spam-classification-model

# Spam Classifier API

SMS/email spam classifier using Multinomial Naive Bayes, served as a FastAPI API, packaged with Docker, and deployed on Render, with a Streamlit frontend.

**Live demo:** https://spam-classification-model-filrba589latbat5om8xhm.streamlit.app
**API docs:** https://spam-classification-model-x42h.onrender.com/docs

> Hosted on free tiers: the first request after inactivity can take ~50 seconds while the server wakes up.

## Results

Two vectorizers were compared on the same split (80/20, `random_state=42`, stratified), both with Multinomial Naive Bayes.

| Model | Test accuracy | False negatives | False positives | Spam recall | Spam precision |
|---|---|---|---|---|---|
| NB + CountVectorizer | 0.9865 | 13 | 2 | 0.91 | 0.99 |
| NB + TF-IDF | 0.9596 | 45 | 0 | 0.70 | 1.00 |

**Chosen model: CountVectorizer + Naive Bayes.** It missed far less spam (13 vs 45) at the cost of 2 real messages wrongly flagged. TF-IDF never flagged a real message but let about 3x more spam through. I prioritized catching spam.

**Why TF-IDF did worse (hypothesis, not yet tested):** Multinomial Naive Bayes is designed for word counts, and TF-IDF produces fractional weights, so the default smoothing (`alpha=1`) may affect them differently. Next step: tune `alpha`.

Earlier I also compared Logistic Regression and Random Forest; Naive Bayes gave the fewest false negatives.

## Project structure

| File | Purpose |
|---|---|
| `model.py` | FastAPI app: loads the model, validates input, rate limits |
| `spam_model.pkl` | Saved trained pipeline (vectorizer + model) |
| `requirements.txt` | API dependencies |
| `Dockerfile`, `.dockerignore` | Container setup |
| `frontend/frontend.py` | Streamlit UI that calls the API |
| `frontend/requirements.txt` | Frontend dependencies (`streamlit`, `requests`) |

## Architecture

The frontend and the API are separate programs that only talk over HTTP:

Streamlit UI (Streamlit Cloud) → `POST /emails` → FastAPI in Docker (Render)

The frontend reads the API address from the `API_URL` environment variable (defaults to `http://localhost:8000`).

## Run locally

**API (Docker):**

```bash
docker build -t spam-api .
docker run -d -p 8000:8000 spam-api
```

Docs at `http://localhost:8000/docs`.

**Frontend:**

```bash
cd frontend
pip install -r requirements.txt
streamlit run frontend.py
```

## API

`POST /emails`

Request:

```json
{ "emails": "Congratulations! You won a free reward, click here" }
```

Response:

```json
{ "prediction": "spam email" }
```

`prediction` is either `"spam email"` or `"not a spam email"`.

Input rules (violations return `422`):

- Not empty, max 500 characters
- Must contain letters
- Must contain at least 2 words

Rate limit: 20 requests per minute per IP (`429` when exceeded).

## Deployment

- **API:** Render web service, Docker runtime, built from this repo's `Dockerfile`. The server binds to Render's `$PORT`.
- **Frontend:** Streamlit Community Cloud, main file `frontend/frontend.py`, with `API_URL` set in app secrets to the Render URL.

## Limitations

- Trained on one dataset, so it may not carry over to other kinds of messages.
- Bag-of-words ignores word order and context.
- Free-tier hosting means cold starts after inactivity.
- The model is saved with pickle: only load `.pkl` files you created yourself, since unpickling untrusted files can run arbitrary code. Pin the same scikit-learn version as in `requirements.txt`.
