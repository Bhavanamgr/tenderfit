# TenderFit

TenderFit checks whether a business meets the eligibility conditions of a government tender. You upload the tender PDF, the app finds the eligibility requirements, compares them with your business profile and tells you, requirement by requirement, whether you meet it, with the page number and the exact line from the tender.

I built it as a portfolio project while learning Python full stack development and generative AI.

![Tender results page](docs/screenshots/results.png)

## Why I built it

Indian government tenders are long PDFs, and the eligibility conditions (turnover, years of experience, similar past work, certificates, registrations) are spread across different sections. Small businesses often find out they weren't eligible only after spending time on a bid. I wanted a tool that reads the tender, lists the conditions and checks them against the business's own details, without pretending to be sure when it isn't.

## Features

- Register and log in (passwords hashed with Argon2, JWT tokens)
- Business profile: start date, GSTIN, Udyam number, turnover per financial year, certificates and past projects
- Upload a tender PDF; the text is extracted and stored page by page
- AI (Google Gemini) finds the eligibility requirements, each with a category, page number and exact quote
- Every quote is checked in Python against the page text; anything not found is marked "needs review"
- Rule-based eligibility check: **Eligible**, **Not eligible** or **Unclear** for each requirement, with a reason
- Conditions that code can't check (for example "not blacklisted") can be confirmed by the user, and the report shows that clearly
- Ask questions about a tender ("What is the EMD amount?") and get answers with page numbers, using RAG with pgvector
- Dashboard with totals and the latest result for each tender
- Login is blocked for 15 minutes after 5 wrong passwords
- Delete a tender with all its results; expired logins send you back to the login page

## Screenshots

**Dashboard:** a summary of uploaded tenders and their latest results.

![Dashboard](docs/screenshots/dashboard.png)

**Requirements found by AI:** each requirement has its page number and a quote that was checked against the tender text.

![Requirements found by AI](docs/screenshots/requirements.png)

**Questions about the tender:** answers come only from the tender, with the pages they used.

![Questions about the tender](docs/screenshots/questions.png)

## How it works

The main design decision is that **AI reads the tender, but Python decides eligibility**.

1. **Upload:** the PDF is validated (real PDF, max 20 MB, max 300 pages) and its text is saved per page with `pdfplumber`.
2. **Extraction:** the page-labelled text is sent to Gemini with a fixed JSON schema. Pydantic validates the response. The tender text is wrapped in tags and treated as untrusted data, so instructions hidden inside a PDF are ignored.
3. **Quote check:** Python confirms each quote really appears on the page the AI gave. If it doesn't, the requirement is flagged and never counts as a pass.
4. **Rules:** plain Python functions compare each requirement with the profile. For example, turnover uses the average of the last three completed financial years. Missing information gives **Unclear**, never a guess.
5. **Overall result:** any failed mandatory rule means Not eligible; otherwise any unclear mandatory rule means Unclear; only when everything passes is it Eligible.
6. **Questions (RAG):** pages are split into chunks, each chunk gets an embedding, and pgvector finds the chunks closest to the question. Gemini answers only from those chunks, and Python removes any page number it wasn't given.

## Tech stack

| Part | Tools |
|---|---|
| Frontend | React, Vite, React Router, Axios, Tailwind CSS |
| Backend | Python, FastAPI, Pydantic, SQLAlchemy 2.0, Alembic |
| Database | PostgreSQL 17 with pgvector |
| AI | Google Gemini (text generation and embeddings) |
| PDF | pdfplumber |
| Testing | Pytest (70+ tests) |
| Running | Docker and Docker Compose |

## Running it locally

You need Docker Desktop and a Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey).

1. Clone the repository and create your settings file:

   ```bash
   git clone https://github.com/<your-username>/tenderfit.git
   cd tenderfit
   cp .env.example .env
   ```

2. Edit `.env`:
   - set `POSTGRES_PASSWORD` to any password
   - set `JWT_SECRET_KEY` to a random string of at least 32 characters
   - set `GEMINI_API_KEY` to your key
   - check `GEMINI_MODEL` and `GEMINI_EMBEDDING_MODEL` are models your key can use (Google retires models, so the defaults may need updating)
   - change `POSTGRES_PORT` if port 5432 is already in use on your machine

3. Start everything and create the tables:

   ```bash
   docker compose up -d --build
   docker compose exec api alembic upgrade head
   ```

4. Open:
   - the app: http://localhost:5173
   - the API docs: http://127.0.0.1:8000/docs

### Running the tests

The tests use a separate database and fake AI responses, so they don't use your Gemini quota.

```bash
docker compose exec db createdb -U tenderfit tenderfit_test
docker compose exec api python -m pytest -q
```

## Project structure

```
backend/
  app/
    ai/                   Gemini calls: requirement extraction, embeddings, answers
    document_processing/  PDF text and chunking
    eligibility_engine/   the eligibility rules (no AI, no database)
    models/               database tables
    routers/              API endpoints
    schemas/              request and response shapes
    services/             application logic
  migrations/             Alembic migrations
  tests/
frontend/
  src/
    components/  pages/  context/  services/
docs/
compose.yaml
```

## Problems I ran into

- **Port 5432 was blocked on Windows**, so PostgreSQL wouldn't start. I moved the port into `.env` and used 5433.
- **Windows Smart App Control blocked Python packages** on my laptop. Instead of turning security off, I ran the backend in Docker.
- **The AI model I chose was retired** and the API returned 404. Because the model name was in `.env`, switching took one line.
- **Only page 1 could be answered in the question feature**, although all tests passed. The embedding model I first used returned one combined vector for a list of texts, so only one chunk was saved. I switched models and added a check that fails loudly if the number of embeddings doesn't match.

## Limitations

- Scanned PDFs (images without text) aren't supported yet; they need OCR.
- The AI can miss or misread a requirement, so results are guidance. Always check the original tender.
- Complex conditions like "three works of X, or two of Y" are simplified.
- It runs locally and isn't deployed yet.
- On Gemini's free tier, submitted text may be used by Google to improve its products, so I only tested with public or sample tenders.

## Next steps

- OCR for scanned tenders
- Deployment with HTTPS, and limits on AI requests per user
- Exporting the eligibility report as a PDF

## Disclaimer

This is a learning project and not affiliated with any government body. It gives automated guidance only. Verify every condition in the original tender document before applying.
