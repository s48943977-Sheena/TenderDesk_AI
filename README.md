# 📑 TenderDesk AI
### Your AI-Powered Tender Management Team

**TenderDesk AI** is an AI-powered tender management platform designed to help electrical suppliers and contractors discover tender opportunities, understand requirements, check business eligibility, assess risks, compare tenders, and prepare bid documents.

## 🌐 Live Demo

**Try TenderDesk AI here:**

https://tenderdesk-ai-hackthon.onrender.com

**Deployment Platform:** Render

## 🎯 Problem Statement

Electrical suppliers and contractors often face difficulties in finding suitable tenders, understanding lengthy tender documents, checking eligibility conditions, identifying risks, and preparing bid documents.

These manual processes consume time and can lead to missed opportunities or application errors.

## 💡 Our Solution

TenderDesk AI brings multiple AI-powered tender management functions into one platform.

It uses specialized AI agents, Gemini AI, and Model Context Protocol (MCP) to assist businesses throughout the tender preparation process.

## ✨ Key Features

### 1. Business Dashboard
- Store business information.
- Manage business profiles.
- View available tenders and profile matches.
- Track pending documents.

### 2. Tender Discovery
- Explore sample electrical tender opportunities.
- View uploaded tender opportunities.
- Identify relevant opportunities for a business.

### 3. AI Tender Eligibility Checker
- Compare business information with tender requirements.
- Check turnover and experience conditions.
- Identify eligibility issues and missing documents.

### 4. Tender PDF Analyzer
- Upload tender PDF documents.
- Extract important tender information.
- Identify deadlines, estimated values, and technical requirements.

### 5. AI Tender Analyst
- Generate tender summaries using Gemini AI.
- Understand important tender conditions.
- Highlight key requirements.

### 6. AI Tender Risk Analysis
- Identify potential tender-related risks.
- Highlight important conditions requiring attention.
- Assist businesses in reviewing tender opportunities.

### 7. AI Tender Comparison
- Compare available tenders.
- Evaluate business suitability.
- Generate recommendations.

### 8. Document Intelligence
- Upload and manage business documents.
- Organize documents by category.
- Track pending document requirements.

### 9. AI Bid Preparation Agent
- Generate technical bid drafts.
- Prepare commercial bid checklists.
- Support human review and approval before proceeding.

### 10. Tender Status Tracking
- Track tender progress.
- Update tender statuses.
- Maintain tender activity history.

### 11. MCP Integration
The MCP server provides tools for:
- Searching tenders.
- Retrieving tender details.
- Accessing business information.
- Checking tender status.
- Updating tender status.
- Retrieving tender risk information.

### 12. AI Tender Coordinator
Coordinates tender-related operations using MCP tools and Gemini AI.

## 🤖 AI Agents

| AI Agent | Responsibility |
|---|---|
| Tender Scout | Helps discover tender opportunities |
| Tender Analyst | Analyzes tender documents |
| Eligibility Agent | Checks business eligibility |
| Risk Analysis Agent | Identifies potential risks |
| Tender Comparison Agent | Compares tender opportunities |
| Bid Preparation Agent | Assists with bid preparation |
| AI Tender Coordinator | Coordinates tender-related operations |

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend development |
| Streamlit | Web application interface |
| Google Gemini AI | AI-powered analysis |
| MCP | AI tool integration |
| SQLite | Database management |
| PyMuPDF | PDF text extraction |
| python-dotenv | Environment variable management |

## 🏗️ Project Architecture

1. User interacts with the Streamlit dashboard.
2. Business and tender information is managed using SQLite.
3. Tender PDF documents are processed using PyMuPDF.
4. Specialized agents perform tender analysis and related tasks.
5. Gemini AI generates AI-powered insights.
6. The MCP server exposes tender and business management tools.
7. The AI Tender Coordinator uses MCP tools to retrieve information and coordinate analysis.
8. Human review and approval remain part of important bidding decisions.

## 📂 Project Structure

```text
TenderDesk_AI/
│
├── agents/
│   ├── tender_analyst.py
│   ├── eligibility_agent.py
│   ├── risk_agent.py
│   ├── tender_comparison_agent.py
│   ├── bid_preparation_agent.py
│   └── gemini_client.py
│
├── database/
│   └── db.py
│
├── mcp_client/
│   └── agent_client.py
│
├── app.py
├── mcp_server.py
├── test_mcp.py
├── check_database.py
├── requirements.txt
├── .gitignore
└── README.md
```

## ⚙️ Installation and Setup

### Prerequisites
- Python 3.10 or later
- Git
- Google Gemini API key

### Step 1: Clone the Repository

```bash
git clone https://github.com/s48943977-Sheena/TenderDesk_AI.git
```

### Step 2: Open the Project

```bash
cd TenderDesk_AI
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Gemini API Key

Create a `.env` file in the project root directory.

Add:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Replace the placeholder with your own Gemini API key.

**Important:** Never upload your `.env` file or API key to GitHub.

For cloud deployment, configure `GEMINI_API_KEY` in the hosting platform's environment variables.

### Step 5: Run the Application

```bash
streamlit run app.py
```

The application will be available at:

```text
http://localhost:8501
```

## 🔌 MCP Integration

TenderDesk AI uses the Model Context Protocol (MCP) to connect the AI workflow with tender and business management tools.

The MCP server exposes six tools:

1. `search_tenders`
2. `get_tender_details`
3. `get_business_information`
4. `check_tender_status`
5. `change_tender_status`
6. `get_tender_risk`

## 🔐 Safety and Limitations

- The built-in tender records are sample/demo data and are not independently verified official tenders.
- Uploaded tender documents must be verified against the official tender source.
- AI-generated analysis may contain errors and requires human verification.
- The platform does not automatically submit bids to government or other tender portals.
- Bid preparation is restricted for fictional or test tenders.
- Business and document information entered into the demonstration application should not be treated as verified credentials.

## 🚀 Future Enhancements

- Integration with verified live tender portals.
- More advanced autonomous multi-agent workflows.
- Improved tender recommendation and matching.
- Enhanced document verification.
- Secure cloud database integration.
- More advanced bid preparation and compliance assistance.

## 👩‍💻 Hackathon Project

**Project Name:** TenderDesk AI  
**Track:** Agents  
**Challenge:** A2 – The Full-Stack AI Firm  
**Hackathon:** Homingo Hack Days – Edition 01

## 📌 Repository

GitHub: https://github.com/s48943977-Sheena/TenderDesk_AI

**Live Application:** https://tenderdesk-ai-hackthon.onrender.com

---

*TenderDesk AI — Making tender management smarter, simpler, and more accessible for electrical businesses.*
