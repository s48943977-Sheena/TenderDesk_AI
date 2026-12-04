# 📑 TenderDesk AI
### Your AI-Powered Tender Management Team

TenderDesk AI is an AI-powered tender management platform designed for electrical suppliers and contractors. It helps businesses discover, analyze, compare, and evaluate tenders while assisting with eligibility checking, risk assessment, and bid preparation.

The platform combines specialized AI agents, Model Context Protocol (MCP), Gemini AI, Python, and SQLite to simplify the tender management process.

## 🚀 Features

- **Tender Discovery:** Browse available tender opportunities.
- **AI Tender Analyst:** Extract and analyze important tender information from PDF documents.
- **Eligibility Checker:** Evaluate tenders based on business turnover, experience, and product requirements.
- **Risk Analysis Agent:** Identify potential tender risks and warnings.
- **Tender Comparison Agent:** Compare and prioritize tender opportunities.
- **AI Tender Coordinator:** Coordinate tender analysis using MCP tools and Gemini AI.
- **Bid Preparation Assistant:** Generate technical bid drafts and commercial checklists.
- **Business Profile Management:** Store and manage business information.
- **Document Intelligence:** Track required business documents.
- **Tender Status Tracking:** Monitor tender progress from New to Submitted.
- **Human Approval Workflow:** Keep important tender decisions under human control.
- **MCP Integration:** Access tender data through MCP server tools.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend logic |
| Streamlit | User interface |
| Google Gemini AI | AI-based tender analysis |
| MCP | Tool integration |
| SQLite | Database |
| PyMuPDF | PDF text extraction |
| python-dotenv | Environment variable management |

## 🏗️ Project Structure

```text
TenderDesk_AI/
├── agents/
│   ├── bid_preparation_agent.py
│   ├── eligibility_agent.py
│   ├── gemini_client.py
│   ├── risk_agent.py
│   ├── tender_analyst.py
│   ├── tender_comparison_agent.py
│   └── tender_coordinator_agent.py
├── database/
│   └── db.py
├── mcp_client/
│   └── agent_client.py
├── app.py
├── mcp_server.py
├── check_database.py
├── test_mcp.py
├── .gitignore
├── README.md
└── requirements.txt
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/s48943977-Sheena/TenderDesk_AI.git
cd TenderDesk_AI
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Gemini API Key

Create a `.env` file in the project root directory.

Add:

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

Replace the placeholder with your own Gemini API key.

**Important:** Never upload your `.env` file or API key to GitHub.

### 4. Run the application

```bash
python -m streamlit run app.py
```

Open the local URL provided by Streamlit in your browser.

## 🤖 AI Agents

TenderDesk AI includes specialized agents:

- Tender Scout
- Tender Analyst
- Eligibility and Compliance Agent
- Risk Analysis Agent
- Tender Comparison Agent
- Bid Preparation Agent
- AI Tender Coordinator

The agents assist users in evaluating tender opportunities and preparing bid-related information.

## 🔌 MCP Integration

The MCP server exposes the following tools:

- `search_tenders`
- `get_tender_details`
- `get_business_information`
- `check_tender_status`
- `change_tender_status`
- `get_tender_risk`

These tools allow the AI coordinator to retrieve tender information, business profile details, status updates, and risk assessments.

## 🎯 Problem Statement

Electrical suppliers and contractors often face difficulties in identifying suitable tenders, understanding eligibility conditions, reviewing lengthy tender documents, assessing risks, and preparing bid documents.

TenderDesk AI aims to simplify these tasks through an AI-assisted tender management platform.

## 💡 Proposed Solution

TenderDesk AI provides a centralized platform that assists businesses with tender discovery, document analysis, eligibility evaluation, risk identification, tender comparison, and bid preparation.

It improves efficiency while keeping important decisions under human supervision.

## ⚠️ Limitations

- The current prototype uses sample and uploaded tender data.
- It does not provide guaranteed live government tender listings.
- AI-generated analysis may require manual verification.
- The platform does not automatically submit bids to government portals.
- Human approval is required for important decisions.

## 🔮 Future Scope

- Integration with official live tender portals.
- Automated tender notifications.
- Advanced document compliance verification.
- Improved multi-agent collaboration.
- Secure cloud deployment.
- Tender deadline reminders.

## 👩‍💻 Hackathon Project

**Project Name:** TenderDesk AI  
**Track:** Agents  
**Hackathon:** Homingo Hack Days – Edition 01  
**Category:** AI-Powered Tender Management

## 📜 License

No license has been added yet.
