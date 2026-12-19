# AI-Based Tamil Nadu Rural Government Scheme Recommender System

> **Disclaimer:** This application is an **independent informational and final-year engineering prototype** and is **not** an official Tamil Nadu State Government or Government of India portal. Final eligibility verification and benefit disbursement are determined solely by the concerned government department.

An end-to-end, bilingual (**English & தமிழ்**, plus optional **हिन्दी** chatbot support) full-stack AI digital governance platform that helps rural and urban citizens across **all 38 districts of Tamil Nadu** discover verified State and Central welfare schemes with **100% deterministic statutory rule compliance** and **Explainable AI (XAI)** transparency.

---

## Key Capabilities

- **70 Verified State & Central Schemes Across 18 Sectors**: Agriculture, Farmers Welfare, Rural Development, Women Empowerment, Education, Scholarships, SC/ST Welfare (TAHDCO & TNADW), BC/MBC & Minority Welfare (TABCEDCO & TAMCO), Senior Citizens, Disability Welfare, Housing (*Kalaignarin Kanavu Illam*, *PMAY*), Employment, Skill Development (*Naan Mudhalvan*), Entrepreneurship (*NEEDS*, *AABCS*, *PMEGP*), Healthcare (*CMCHIS*), Fisheries, Animal Husbandry, and Social Security.
- **All 38 Tamil Nadu Districts**: Cascading **District → Taluk → Panchayat Block → Village** filtering plus regional eligibility logic (Cauvery Delta paddy packages, 14 Coastal Fisheries districts, Nilgiris/Hill Area HADP schemes).
- **Hybrid AI/ML Recommendation Engine + Explainable AI**:
  - **Stage 1**: Mandatory Deterministic Statutory Rule Engine classifying schemes into `Eligible`, `Potentially Eligible`, `Requires Additional Information`, and `Ineligible`. ML scores **never** override failed statutory rules.
  - **Stage 2**: Indic-Unicode-aware **TF-IDF Cosine Similarity** + **Random Forest** (`ROC-AUC = 0.9761`) & **Decision Tree** priority rankers.
  - **Stage 3**: Bilingual **Explainable AI** cards detailing exact *Satisfied Conditions*, *Failed Conditions*, *Missing Information*, benefits, G.O. references, and verification timestamps.
- **Family Welfare Intelligence**: Evaluates all household members (Farmers, Women, Children, Students, Unemployed Youth, Senior Citizens, Persons with Disabilities) in one consolidated report.
- **Smart Deduplicated Document Checklist**: Displays only genuinely required certificates with Tamil names and Tamil Nadu e-Sevai / VAO / Tahsildar issuing guidance.
- **Grounded Multilingual RAG Chatbot**: Answers natural-language queries in **Tamil Unicode**, **English**, and **Hindi** (with Web Speech API voice input) strictly from verified database records without fabricating schemes or subsidy amounts.
- **Human-in-the-Loop Data Collection, Verification & Scheduled Monitoring**: Compliant `requests` + `BeautifulSoup4` scraper (`robots.txt` aware, zero CAPTCHA bypass), `data.gov.in` OGD adapter, PDF G.O. parser (`pypdf`), OCR adapter (`pytesseract`), `APScheduler` background monitor, and Admin side-by-side Diff Approval Queue.

---

## Quick Start on Windows (Local Execution)

### Prerequisites
- **Python 3.12+** (or `uv`)
- **Node.js 18+ / 22+** and `npm`
- **Database**: Supports **PostgreSQL 16** (`database/schema.sql` / `docker-compose.yml`) as primary production target **and** works out-of-the-box on Windows using a zero-configuration local SQLite file (`backend/tn_schemes.db`) when `DATABASE_URL` is not overridden!

### Option A: 1-Click Windows Launch (Already Configured in This Workspace)
Double-click **`start_app.bat`** (or run `.\start_app.ps1` in PowerShell):
- **React Digital Governance Frontend**: http://localhost:5173
- **FastAPI Backend & Swagger API Docs**: http://127.0.0.1:8000/docs

### Option B: Manual Step-by-Step Terminal Setup on Windows

#### 1. Backend & AI/ML Setup
```powershell
cd "d:\Projects\Scheme TN\backend"
# Create & activate virtual environment (if not already created)
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt

# (Optional) Rebuild JSON datasets & retrain/evaluate ML models
python scripts\build_datasets.py
python scripts\train_and_evaluate.py

# Start FastAPI server (auto-seeds 70 schemes, 38 districts & demo accounts)
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

#### 2. Connecting to PostgreSQL 16 (Production / Docker Mode)
To run against PostgreSQL instead of the default local SQLite database:
1. Create a PostgreSQL database `tn_schemes_db` (or run `docker compose up -d postgres`) and optionally apply [database/schema.sql](file:///d:/Projects/Scheme%20TN/database/schema.sql).
2. Copy `backend/.env.example` to `backend/.env` and set:
   ```env
   DATABASE_URL=postgresql+psycopg://tn_admin:tn_secure_password_2026@localhost:5432/tn_schemes_db
   ```
3. Restart `uvicorn`; the startup lifespan hook automatically creates tables and seeds all 70 verified schemes.

#### 3. Frontend Setup
```powershell
cd "d:\Projects\Scheme TN\frontend"
npm install
npm run dev
```
Open **http://localhost:5173** in your browser.

---

## Pre-Seeded Demonstration Accounts

| Role | Email | Password | Highlights |
| :--- | :--- | :--- | :--- |
| **Rural Citizen & 5-Member Family** | `murugan@citizen.demo.in` | `Citizen@123` | Thanjavur small paddy farmer household with spouse, college daughter, school son, and senior widowed mother |
| **Governance Administrator** | `admin@tnschemes.demo.in` | `Admin@123` | Full analytics, Recharts district metrics, scheme editor, G.O. upload, and staged diff approval queue |
| **Department Scheme Verifier** | `verifier@tnschemes.demo.in` | `Verifier@123` | Source verification, conflict resolution, and staged update review |

*(You can also load 6 different Tamil Nadu citizen personas in 1 click inside the **My Profile** page!)*

---

## Running Automated Tests & Security Checks

```powershell
cd "d:\Projects\Scheme TN\backend"
$env:PYTHONPATH="d:\Projects\Scheme TN\backend"
.\.venv\Scripts\pytest.exe -v tests
```

---

## Complete Documentation Index
- [System Architecture, Schema, DFD & AI/ML Blueprint](file:///d:/Projects/Scheme%20TN/docs/ARCHITECTURE_BLUEPRINT.md)
- [PostgreSQL 16 Production DDL Schema](file:///d:/Projects/Scheme%20TN/database/schema.sql)
- [REST API Documentation](file:///d:/Projects/Scheme%20TN/docs/API_DOCUMENTATION.md)
- [ML Model Evaluation Results (Decision Tree vs. Random Forest)](file:///d:/Projects/Scheme%20TN/docs/MODEL_EVALUATION_RESULTS.md)
- [Final-Year Engineering Project Report & UML Diagrams](file:///d:/Projects/Scheme%20TN/docs/PROJECT_REPORT.md)
