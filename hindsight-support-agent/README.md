# 🧠 Hindsight Support Agent

An AI-powered customer support agent that **remembers everything** — past tickets, known issues, customer preferences, frustration levels, and what solutions actually worked.

Built with [Hindsight](https://github.com/vectorize-io/hindsight) for persistent agent memory.

---

## 🚀 The Problem

Traditional support bots forget every conversation. Customers repeat themselves. Agents re-read old notes. The same issues get "solved" over and over with the same wrong answers.

**With Hindsight memory:**
- The agent remembers every past ticket for a customer
- It knows what solutions worked (and what didn't)
- It adapts its tone based on customer frustration history
- It gets smarter with every interaction

---

## 🏗️ Architecture

```
Customer Message
      │
      ▼
┌─────────────────┐
│   FastAPI App   │
│  (backend/)     │
└────────┬────────┘
         │
    ┌────▼─────┐        ┌──────────────────┐
    │  Hindsight│◄──────►│  Memory Store    │
    │  SDK      │  recall │  (past tickets,  │
    └────┬──────┘  retain │   resolutions,   │
         │                │   preferences)   │
    ┌────▼──────┐         └──────────────────┘
    │  LLM      │
    │ (Claude/  │
    │  GPT/Groq)│
    └────┬──────┘
         │
    ┌────▼──────┐
    │  Response │
    │ + Memory  │
    │  Update   │
    └───────────┘
```

---

## 📦 Tech Stack

- **Backend:** Python + FastAPI
- **Memory:** [Hindsight](https://hindsight.vectorize.io/) by Vectorize
- **LLM:** Groq (fast, free tier) — swappable with any provider
- **Frontend:** Vanilla HTML/CSS/JS (zero dependencies)

---

## ⚡ Quick Start

### 1. Clone & Install

```bash
git clone <your-repo-url>
cd hindsight-support-agent
pip install -r requirements.txt
```

### 2. Set Environment Variables

```bash
cp .env.example .env
# Fill in your keys:
# HINDSIGHT_API_KEY=your_key_here
# GROQ_API_KEY=your_key_here        (or OPENAI_API_KEY)
# HINDSIGHT_ORG_ID=your_org_id
```

Get Hindsight credentials at [ui.hindsight.vectorize.io](https://ui.hindsight.vectorize.io) — use promo code **MEMHACK6** for $50 free credits.

### 3. Run

```bash
uvicorn backend.main:app --reload
# Open http://localhost:8000
```

---

## 🎯 Demo Scenarios

### Scenario 1: Returning Customer (Memory in Action)
1. Customer "Alice" reports login issue → agent helps, stores solution
2. Alice returns next day with billing question
3. **Agent greets her by name, references her previous issue, tailors its tone**

### Scenario 2: Frustrated Customer
1. Customer has 3 failed resolution attempts in memory
2. Agent detects frustration pattern → **escalates proactively**, skips generic scripts

### Scenario 3: Known Bug Pattern
1. Multiple customers report same error
2. Agent **recalls** it's a known issue → gives instant correct answer instead of generic troubleshooting

---

## 🧠 How Hindsight Is Used

### Storing a memory (retain)
```python
await hindsight.retain(
    agent_id="support-agent",
    user_id=customer_id,
    content={
        "ticket_id": ticket_id,
        "issue": issue_summary,
        "resolution": resolution,
        "worked": True,
        "sentiment": "frustrated"
    }
)
```

### Recalling memory (recall)
```python
memories = await hindsight.recall(
    agent_id="support-agent",
    user_id=customer_id,
    query=current_issue,
    top_k=5
)
```

The recalled memories are injected into the LLM prompt so the agent has full context of the customer's history.

---

## 📁 Project Structure

```
hindsight-support-agent/
├── backend/
│   ├── main.py          # FastAPI app + routes
│   ├── agent.py         # Core agent logic with Hindsight
│   ├── memory.py        # Hindsight retain/recall helpers
│   └── models.py        # Pydantic data models
├── frontend/
│   └── index.html       # Chat UI
├── data/
│   └── seed_customers.py # Generate realistic demo data
├── .env.example
├── requirements.txt
└── README.md
```

---

## 📊 Judging Criteria Coverage

| Criteria | How We Address It |
|----------|-------------------|
| Innovation (30%) | Memory-aware support that learns frustration patterns |
| Hindsight Memory (25%) | **Central** — every response uses recall + retain |
| Technical Implementation (20%) | Clean FastAPI + async Hindsight SDK usage |
| User Experience (15%) | Real-time chat UI, memory indicators shown |
| Real-world Impact (10%) | Solves $B support cost problem |

---

## 🔗 Resources

- [Hindsight GitHub](https://github.com/vectorize-io/hindsight)
- [Hindsight Docs](https://hindsight.vectorize.io/)
- [What is Agent Memory?](https://vectorize.io/what-is-agent-memory)
