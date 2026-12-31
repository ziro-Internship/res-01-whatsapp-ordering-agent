# RA - Restaurant AI Ordering Agent

An AI-powered restaurant ordering assistant built with Python, FastAPI, LangGraph and LangChain. It helps customers explore restaurant menus, check availability, calculate order totals and interact with a restaurant through a web chat interface.

Built as part of the **Ziro.digital 20-Day Agent Internship**.

# RA - Restaurant AI Ordering Agent

**Try the chatbot:**
https://res-01-whatsapp-ordering-agent.onrender.com/

**GitHub Repository:**
https://github.com/ziro-Internship/res-01-whatsapp-ordering-agent

# RA - Restaurant AI Ordering Agent

- AI-powered restaurant conversation.
- Web-based chat interface.
- English, Telugu and Hindi language options.
- Automatic language detection for voice interaction.
- Microphone input using browser speech recognition.
- Voice responses, including Telugu male voice using Edge TTS.
- Restaurant menu search.
- Menu item availability checking.
- Order total calculation.
- Delivery PIN code checking.
- Simulated payment-link creation.
- Human approval workflow for actions requiring approval.
- Restaurant knowledge retrieval.
- Optional Langfuse tracing.
- Docker-based deployment.

# RA - Restaurant AI Ordering Agent

| Technology | Purpose |
|---|---|
| Python | Backend development |
| FastAPI | REST API |
| LangGraph | Agent workflow |
| LangChain | LLM and tool integration |
| Groq | Language model provider |
| ChromaDB | Knowledge retrieval |
| Edge TTS | Telugu voice generation |
| HTML, CSS, JavaScript | Chatbot interface |
| Docker | Containerization |
| Langfuse | Agent tracing |
| Pytest | Testing |

# RA - Restaurant AI Ordering Agent

See [DESIGN.md](DESIGN.md) for the architecture diagram, agent workflow, tools and approval process.

# RA - Restaurant AI Ordering Agent

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Opens the chatbot interface |
| GET | `/health` | Checks application health |
| POST | `/chat` | Sends a message to the agent |
| POST | `/approve` | Approves or rejects a pending action |
| POST | `/tts` | Generates Telugu speech audio |

# RA - Restaurant AI Ordering Agent

```text
res-01-whatsapp-ordering-agent/
â”œâ”€â”€ app/
â”‚   â”œâ”€â”€ api.py
â”‚   â”œâ”€â”€ graph.py
â”‚   â”œâ”€â”€ llm.py
â”‚   â”œâ”€â”€ state.py
â”‚   â”œâ”€â”€ tools/
â”‚   â”œâ”€â”€ prompts/
â”‚   â”œâ”€â”€ static/
â”‚   â”œâ”€â”€ retriever.py
â”‚   â””â”€â”€ tracing.py
â”œâ”€â”€ config/
â”‚   â””â”€â”€ client.yaml
â”œâ”€â”€ data/
â”œâ”€â”€ evals/
â”œâ”€â”€ scripts/
â”œâ”€â”€ tests/
â”œâ”€â”€ ADOPTION.md
â”œâ”€â”€ DESIGN.md
â”œâ”€â”€ Dockerfile
â”œâ”€â”€ docker-compose.yml
â”œâ”€â”€ requirements.txt
â””â”€â”€ README.md
```

# RA - Restaurant AI Ordering Agent

# RA - Restaurant AI Ordering Agent

```powershell
git clone https://github.com/ziro-Internship/res-01-whatsapp-ordering-agent.git
cd res-01-whatsapp-ordering-agent
```

# RA - Restaurant AI Ordering Agent

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

# RA - Restaurant AI Ordering Agent

```powershell
pip install -r requirements.txt
```

# RA - Restaurant AI Ordering Agent

```powershell
Copy-Item .env.example .env
```

Add your required model and API credentials to `.env`.

Never commit `.env` or expose API keys.

# RA - Restaurant AI Ordering Agent

```powershell
uvicorn app.api:app --reload
```

Open:

http://127.0.0.1:8000/

# RA - Restaurant AI Ordering Agent

Build and start:

```powershell
docker compose up --build -d
```

Open:

http://127.0.0.1:8000/

Stop the containers:

```powershell
docker compose down
```

# RA - Restaurant AI Ordering Agent

Run the automated test suite:

```powershell
pytest -q
```

Run the evaluation suite:

```powershell
python evals/run_evals.py
```

The project previously passed **50 automated tests** and achieved **100% on 21 scripted offline evaluation conversations**.

# RA - Restaurant AI Ordering Agent

The project includes a client configuration and adoption guide.

See [ADOPTION.md](ADOPTION.md) for client setup, configuration and swap-test instructions.

# RA - Restaurant AI Ordering Agent

- Actions requiring approval must wait for human approval.
- Demo payment links do not process real transactions.
- Delivery PIN codes are demonstration settings and must be verified by each restaurant.
- The application uses in-memory conversation checkpointing.
- Real payment gateway integration is not included.
- Browser speech recognition and English/Hindi voice availability depend on browser and device support.

# RA - Restaurant AI Ordering Agent

**5-minute project demonstration:** Coming soon.

# RA - Restaurant AI Ordering Agent

Completed Day 17 of the Ziro.digital 20-Day Agent Internship.

Currently working on Day 18: Demo and Documentation.

---

Developed as part of the **Ziro.digital 20-Day Agent Internship**.
