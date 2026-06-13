# Hindsight Support Agent

> An AI customer support agent that never forgets a customer.

![Python](https://img.shields.io/badge/Python-3.11+-blue?style=flat-square&logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.111-green?style=flat-square&logo=fastapi)
![Hindsight](https://img.shields.io/badge/Memory-Hindsight-6c63ff?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-yellow?style=flat-square)

Most support bots forget everything the moment a conversation ends. This one doesn't.

Built on [Hindsight](https://github.com/vectorize-io/hindsight) by Vectorize — a persistent memory layer for AI agents — this support agent remembers every customer interaction, learns which solutions worked, detects frustration patterns across sessions, and gets measurably better over time.

---

## What Makes This Different

| Without Memory | With Hindsight Memory |
|---|---|
| "Hi! How can I help?" | "Hi Alice — I see your login issue last week got resolved. What's up today?" |
| Suggests already-failed fixes | Skips solutions that didn't work before |
| Treats every ticket as first contact | Detects frustration pattern → auto-escalates |
| Generic responses | Adapts tone based on customer history |

---

## Architecture

```
Customer Message
      │
      ▼
┌─────────────────┐
│   FastAPI App   │
│  (backend/)     │
└────────┬────────┘
         │
    ┌────▼──────┐  recall  ┌──────────────────────┐
    │ Hindsight │◄────────►│   Memory Store       │
    │   SDK     │  retain  │ (tickets, fixes,     │
    └────┬──────┘          │  sentiment, tags)    │
         │                 └──────────────────────┘
    ┌────▼──────┐
    │    LLM    │  ← full customer history injected here
    │  (Groq /  │
    │  OpenAI)  │
    └────┬──────┘
         │
    ┌────▼──────────────┐
    │  Response         │
    │  + retain() call  │  ← stores this interaction
    └───────────────────┘
```

Every message triggers two Hindsight calls:
1. **`recall()`** — pull relevant customer history before the LLM responds
2. **`retain()`** — store the resolution so the agent learns from it

---

## Tech Stack

| Layer | Tech |
|---|---|
| Backend | Python 3.11 + FastAPI |
| Memory | [Hindsight](https://hindsight.vectorize.io/) by Vectorize |
| LLM | Groq (`llama3-70b`) — swappable with OpenAI |
| Frontend | Vanilla HTML/CSS/JS — zero build step |

---

## ⚡ Quick Start

### 1. Clone & install

```bash
git clone https://github.com/YOUR-USERNAME/hindsight-support-agent.git
cd hindsight-support-agent
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
```

Edit `.env` with your keys:

```env
HINDSIGHT_API_KEY=your_key_here
HINDSIGHT_ORG_ID=your_org_id_here
GROQ_API_KEY=your_groq_key_here
LLM_PROVIDER=groq
LLM_MODEL=llama3-70b-8192
```

Get Hindsight credentials → [ui.hindsight. vectorise.io](https://ui.hindsight.vectorize.io)
Use promo code **`MEMHACK6`** for $50 free credits.

Get a free Groq key → [console.groq.com](https://console.groq.com)

### 3. Seed demo data (optional but recommended)

Pre-loads 4 realistic customers with history so the memory layer is visible immediately:

```bash
python data/seed_customers.py
```

### 4. Run

```bash
uvicorn backend.main: app --reload
```

Open **http://localhost:8000** — the chat UI loads instantly.

---

## Demo Scenarios

### Scenario A — Returning customer
1. Select **Alice Chen** from the sidebar
2. Ask: *"I'm having trouble logging in again"*
3. The agent references her previous login fix — without being told

### Scenario B — Frustrated customer (best demo)
1. Select **Bob Martinez** (3 tickets, 1 failed resolution in history)
2. Ask: *"I was charged twice again"*
3. Watch the agent: detect the pattern, skip the fix that failed before, auto-escalate

### Scenario C — New customer
1. Select **New / Unknown Customer**
2. Ask anything
3. Agent starts fresh — no assumed history, warm onboarding tone

---

## Hindsight Integration

### retain() — storing a memory

Called after every resolved interaction:

```python
await retain_interaction(
    customer_id=customer_id,
    customer_name=customer_name,
    issue="Cannot log in — password reset email not arriving",
    resolution="Found in spam. Advised to whitelist support@ourapp.com"
    worked=True,
    sentiment=SentimentLevel.neutral,
    tags=["login", "email"],
)
```

### recall() — retrieving memory

Called on every incoming message, before the LLM:

```python
memories = await recall_customer_history(
    customer_id=customer_id,
    current_issue=message,   # semantic search — not just exact match
    top_k=5,
)
```

Recalled memories are injected into the LLM system prompt as structured context. The LLM doesn't need to be told who the customer is — it already knows their history.

---

## 📁 Project Structure

```
hindsight-support-agent/
├── backend/
│   ├── main.py          # FastAPI routes (/chat, /resolve, /history)
│   ├── agent.py         # Core agent — recall → LLM → retain flow
│   ├── memory.py        # Hindsight retain/recall wrappers
│   └── models.py        # Pydantic models
├── frontend/
│   └── index.html       # Dark-mode chat UI with memory sidebar
├── data/
│   └── seed_customers.py # Realistic demo data generator
├── docs/
│   └── hindsight-integration.md
├── .env.example
├── requirements.txt
└── README.md
```

---

## API Endpoints

| Method | Route | Description |
|---|---|---|
| `POST` | `/chat` | Send a message — triggers recall + LLM + optional retain |
| `POST` | `/resolve` | Manually store a resolved ticket to memory |
| `GET` | `/history/{customer_id}` | Get full memory summary for a customer |
| `GET` | `/health` | Health check |
| `GET` | `/` | Chat UI |

---

## Judging Criteria

| Criteria | Weight | Coverage |
|---|---|---|
| Innovation | 30% | Frustration pattern detection, auto-escalation from memory |
| Hindsight Memory | 25% | **Central** — every response uses recall + retain |
| Technical Implementation | 20% | Async FastAPI, graceful Hindsight degradation, clean separation |
| User Experience | 15% | Memory sidebar shows recalled interactions in real time |
| Real-world Impact | 10% | Directly solves enterprise support cost and CSAT problems |

---

## Resources

- [Hindsight GitHub](https://github.com/vectorize-io/hindsight)
- [Hindsight Docs](https://hindsight.vectorize.io/)
- [What is Agent Memory?](https://vectorize.io/what-is-agent-memory)

---

## License

MIT
