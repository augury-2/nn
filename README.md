# SupportNex

**AI Support Agents for B2B SaaS Companies**

> Deployed in 14 days. Resolves routine tickets. Escalates the rest.

---

## What Is This

This repository contains the complete operational infrastructure for SupportNex — a business that builds and deploys AI support agents for B2B SaaS companies. It includes:

- 🌐 **Landing page** — Production-ready HTML, responsive, self-hosted
- 🤖 **AI agent demo** — Working support agent (runs without API key)
- 📊 **Prospect tracker** — CRM for managing sales pipeline
- 💰 **ROI calculator** — Client-specific savings analysis
- 📄 **Proposal generator** — Auto-generates professional proposals from call data
- 📨 **Outreach generator** — Personalized LinkedIn/email messages per prospect
- 📈 **Founder dashboard** — Daily/weekly metrics and activity tracking
- 📖 **Operations manual** — Complete playbook for running the business

## Quick Start

```bash
# Install dependencies
pip install openai chromadb python-dotenv rich

# Run the AI agent demo (no API key needed)
python3 run_demo.py

# View the landing page
open website/index.html

# Check your dashboard
python3 tools/dashboard.py

# Add a prospect
python3 tools/prospects.py add-quick "TaskFlow" "Sarah Chen" "VP CS" "linkedin.com/in/sarah"

# Generate outreach messages
python3 tools/outreach_generator.py all "TaskFlow" "Sarah Chen" "VP Customer Success" "hiring support"

# Calculate ROI for a prospect
python3 tools/roi_calculator.py --example

# Generate a proposal
python3 tools/proposal_generator.py --example
```

## Project Structure

```
supportnex/
├── README.md                   # This file
├── requirements.txt            # Python dependencies
├── .env.example                # API key template
├── .gitignore                  # Git ignore rules
│
├── website/
│   └── index.html              # Complete landing page (host anywhere)
│
├── tools/
│   ├── prospects.py            # Prospect CRM (add/list/update/search/metrics)
│   ├── roi_calculator.py       # ROI analysis tool
│   ├── proposal_generator.py   # Proposal document generator
│   ├── outreach_generator.py   # Personalized message generator
│   └── dashboard.py            # Founder metrics dashboard
│
├── docs/
│   └── OPERATIONS_MANUAL.md    # Complete business playbook (459 lines)
│
├── knowledge_base/
│   └── docs.json               # Sample knowledge base (12 articles)
│
├── tests/
│   ├── test_cases.json         # 15 test tickets with expected outcomes
│   └── evaluate.py             # Evaluation runner
│
├── data/                       # Generated data (gitignored)
│   ├── prospects.csv
│   ├── daily_activity.json
│   └── revenue.json
│
├── logs/                       # Demo run logs (gitignored)
│
├── config.py                   # Agent configuration (prompts, thresholds)
├── mock_agent.py               # Demo agent (no API key needed)
├── agent.py                    # Production agent (requires OpenAI key)
├── knowledge_store.py          # ChromaDB vector store wrapper
├── run_demo.py                 # Main demo (rich terminal output)
├── demo.py                     # Full demo with real LLM
└── demo_simple.py              # Lightweight single-file demo
```

## Tools Reference

| Tool | Command | Purpose |
|------|---------|---------|
| Dashboard | `python3 tools/dashboard.py` | View business metrics |
| Dashboard | `python3 tools/dashboard.py log` | Log daily activity |
| Dashboard | `python3 tools/dashboard.py week` | Weekly review |
| Prospects | `python3 tools/prospects.py add` | Add prospect (interactive) |
| Prospects | `python3 tools/prospects.py list` | List all prospects |
| Prospects | `python3 tools/prospects.py follow-up` | Show due follow-ups |
| Prospects | `python3 tools/prospects.py status` | Pipeline summary |
| Prospects | `python3 tools/prospects.py metrics` | Conversion funnel |
| Outreach | `python3 tools/outreach_generator.py --example` | Show all message types |
| ROI | `python3 tools/roi_calculator.py --example` | Example ROI report |
| Proposal | `python3 tools/proposal_generator.py --example` | Example proposal |
| Demo | `python3 run_demo.py` | Run AI agent demo |

## The Business

**Service:** Deploy AI support agents that classify, resolve, and escalate tickets  
**Customer:** B2B SaaS companies, 20–200 employees, 100+ tickets/week  
**Price:** $2,500–$5,000 setup + $750–$2,000/month  
**Delivery:** 14 days from kickoff to live  
**Competitive advantage:** Purpose-built (not generic chatbot), 14-day speed, 72% cheaper than hiring

## For Production Use

1. Copy `.env.example` to `.env`
2. Add your OpenAI API key
3. Use `agent.py` + `demo.py` instead of mock versions
4. The mock demo (`run_demo.py`) works without any API key for sales demos and Loom recordings

## License

Private. Not for redistribution.
