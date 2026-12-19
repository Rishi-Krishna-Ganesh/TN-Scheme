# AI-Based Tamil Nadu Rural Government Scheme Recommender System
## Complete System Architecture, Database Schema, Data Flow, AI/ML Design & Verification Blueprint

> **Disclaimer:** This system is an independent informational and academic engineering prototype, **not** an official Tamil Nadu or Government of India portal. Final eligibility determination, document verification, and benefit disbursement rest solely with the respective government departments.

---

## 1. High-Level System Architecture

The application follows a modular **4-Tier Digital Governance & Hybrid AI Architecture** engineered for transparency, zero-hallucination regulatory safety, bilingual accessibility (Tamil Unicode + English, with optional Hindi chatbot support), and human-in-the-loop data governance across all **38 districts of Tamil Nadu**.

```mermaid
flowchart TD
    subgraph ClientTier["1. Presentation Layer (React.js + Tailwind CSS + Recharts)"]
        UI_Public["Landing, Scheme Explorer & Bilingual UI (EN / தமிழ்)"]
        UI_Citizen["Citizen Portal: Profile, Family Members, Recommendations, XAI Cards, Smart Document Checklist"]
        UI_Chat["Multilingual RAG Chatbot (Tamil Unicode, English, Hindi + Web Speech Voice Input)"]
        UI_Admin["Admin Governance Portal: Source Monitor, Diff Review, Scheme CRUD, District Analytics"]
    end

    subgraph APITier["2. Application & Security Layer (Python FastAPI)"]
        Auth["JWT Auth + RBAC (Citizen / Verifier / Admin) + Field Encryption & Data Minimisation"]
        CitizenAPI["Profile, Household & Saved/Recent Scheme Controllers"]
        RecAPI["Hybrid Recommendation, Family Welfare Intelligence & Checklist Controllers"]
        ChatAPI["Grounded RAG Chatbot Controller"]
        AdminAPI["Verification Workflow, Version Diff Approval & Analytics Controllers"]
    end

    subgraph IntelligenceTier["3. Hybrid AI/ML & Data Governance Layer"]
        RuleEngine["Mandatory Deterministic Rule Engine (Hard Eligibility Gate)"]
        MLEngine["ML Ranking Engine: TF-IDF + Cosine Similarity + Random Forest / Decision Tree + Optional Sentence-Transformers"]
        XAIEngine["Explainable AI (XAI) Generator: Satisfied, Failed & Missing Conditions"]
        FamilyEngine["Family Welfare Intelligence (Multi-Member Household Matrix)"]
        RAG["Grounded Multilingual RAG Engine (Zero-Fabrication Guardrails)"]
        Collector["Permitted Scraper (Requests/BS4 + robots.txt), data.gov.in API, PDF & OCR Extractor"]
        Verifier["Verification Engine (Link Health, Conflict Detector, Outdated Check, Staging Diff)"]
        Scheduler["APScheduler Background Monitor (Detects Changes -> Alerts Admin; No Auto-Publish)"]
    end

    subgraph DataTier["4. Persistence Layer (PostgreSQL Primary / Local SQLite Fallback)"]
        PG[("PostgreSQL Relational DB\nUsers, Profiles, Family, Schemes,\nEligibility Rules, Versions,\nVerification Logs, Analytics")]
        Artifacts[("Serialized ML Models (.joblib)\nTF-IDF Vectorizer, Random Forest,\nDecision Tree & Evaluation Metrics")]
    end

    ClientTier <-->|"HTTPS / REST JSON + Bearer JWT"| APITier
    Auth --> PG
    CitizenAPI --> PG
    RecAPI --> RuleEngine
    RuleEngine --> MLEngine
    MLEngine --> XAIEngine
    RecAPI --> FamilyEngine
    MLEngine <--> Artifacts
    ChatAPI --> RAG
    RAG --> PG
    AdminAPI --> Verifier
    Scheduler --> Collector
    Collector --> Verifier
    Verifier --> PG
```

---

## 2. Relational Database Schema Design (PostgreSQL)

The database is normalized to 3NF with structured JSONB columns for expressive multi-clause government eligibility rules and version diffs, ensuring full traceability back to Government Orders (G.O. Ms. No.), Gazette publications, and official portals.

```mermaid
erDiagram
    USERS ||--o| CITIZEN_PROFILES : "owns"
    USERS ||--o{ SAVED_SCHEMES : "bookmarks"
    USERS ||--o{ VIEWED_SCHEMES : "views"
    USERS ||--o{ RECOMMENDATION_LOGS : "receives"
    CITIZEN_PROFILES ||--o{ FAMILY_MEMBERS : "includes"
    SCHEMES ||--o{ SCHEME_VERSIONS : "tracks history"
    SCHEMES ||--o{ VERIFICATION_RECORDS : "audited by"
    SCHEMES ||--o{ STAGED_UPDATES : "queues changes"
    GOVERNMENT_SOURCES ||--o{ STAGED_UPDATES : "scraped from"
    USERS ||--o{ ADMIN_NOTIFICATIONS : "reviews"

    USERS {
        int id PK
        string email UK
        string phone_encrypted
        string password_hash
        string full_name
        string role "citizen | admin | verifier"
        string preferred_language "en | ta | hi"
        boolean is_active
        timestamp created_at
    }

    CITIZEN_PROFILES {
        int id PK
        int user_id FK
        int age
        string gender
        string marital_status
        float annual_family_income
        string social_category "Optional: General/BC/BCM/MBC/SC/SCA/ST"
        boolean is_differently_abled
        int disability_percentage
        string district "All 38 TN Districts"
        string taluk
        string block
        string village
        string residence_type "Rural | Urban"
        string occupation
        string employment_status
        string education_level
        int family_size
        string ration_card_type "PHH/AAY/NPHH/NPHH-S/None"
        boolean is_farmer
        string land_ownership "Landowner | Tenant | Landless"
        float land_area_acres
        string crop_type
        string housing_status "Kutcha | Pucca | Rented | Homeless"
        boolean is_pregnant_or_lactating
        boolean is_widow_or_destitute
        boolean is_first_generation_graduate
        boolean has_girl_child
        boolean has_bank_account
    }

    FAMILY_MEMBERS {
        int id PK
        int profile_id FK
        string member_name
        string relationship
        int age
        string gender
        string marital_status
        string occupation
        string education_level
        boolean is_differently_abled
        boolean is_student
        boolean is_farmer
    }

    SCHEMES {
        int id PK
        string scheme_code UK
        string name_en
        string name_ta
        text description_en
        text description_ta
        string department
        string category
        string level "State | Central | Joint"
        text target_beneficiaries
        jsonb eligibility_rules "Deterministic rule schema"
        text benefits_en
        text benefits_ta
        float max_subsidy_inr
        jsonb required_documents
        text application_procedure_en
        text application_procedure_ta
        string official_url
        string source_url
        string go_reference "G.O. / Gazette Reference"
        date source_published_date
        timestamp last_verified_at
        string application_status "Open | Seasonal | Application Closed"
        string verification_status "Verified | Pending Verification | Conflicting Information | Outdated | Application Closed | Archived"
    }
```

---

## 3. End-to-End Data Flow Architecture (DFD Level 1)

```mermaid
flowchart LR
    Citizen(["Citizen (Rural / Urban)"])
    Admin(["Department Verifier / Admin"])
    GovPortals(["Official Portals:\ntn.gov.in, myscheme.gov.in,\ntnagrisnet, tahdco, tnsocialwelfare,\ntnadw, data.gov.in, stationeryprinting"])

    Citizen -->|"1. Optional/Minimal Profile + District/Taluk/Block"| P1["1.0 Profile & Privacy Validator"]
    P1 -->|"Sanitized Profile (No Aadhaar Stored)"| DB_Profiles[("Citizen & Household Store")]

    DB_Profiles --> P2["2.0 Deterministic Rule Engine"]
    DB_Schemes[("Verified Scheme Store")] --> P2
    P2 -->|"Status: Eligible / Potentially Eligible /\nRequires Info / Ineligible"| P3["3.0 ML Content & RF Ranker + XAI"]
    P3 -->|"Ranked Schemes + Proofs + Smart Doc Checklist"| Citizen

    Citizen -->|"Natural Language Query (தமிழ் / EN / HI)"| P4["4.0 Grounded Multilingual RAG Chatbot"]
    DB_Schemes --> P4
    P4 -->|"Verified Answer + Official Citations"| Citizen

    GovPortals -->|"Permitted HTTP / API / PDF / OCR"| P5["5.0 Data Collection & Verification Engine"]
    P5 -->|"Diff & Conflict Detection"| DB_Staging[("Staging & Version History")]
    DB_Staging -->|"Review Alert"| Admin
    Admin -->|"Approve / Edit / Reject"| DB_Schemes
```

---

## 4. Hybrid AI/ML & Explainable AI (XAI) Architecture

### Critical Safety Invariant
> **Machine learning similarity or probability scores NEVER override mandatory statutory eligibility rules.** If a citizen fails a hard statutory boundary (e.g., age outside `[18, 35]`, income above statutory ceiling, non-farmer for a crop subsidy, or urban resident for a rural-only housing scheme), the deterministic rule gate classifies the scheme as `Ineligible` regardless of text similarity.

### Four-Stage Hybrid Pipeline
1. **Stage 1 — Deterministic Statutory Rule Evaluation (`rule_engine.py`)**:
   - Evaluates 20+ structured statutory dimensions: `min_age`, `max_age`, `allowed_genders`, `allowed_marital_statuses`, `max_annual_income`, `allowed_categories` (respecting voluntary disclosure!), `requires_disability`, `min_disability_pct`, `allowed_residence` (`Rural`/`Urban`), `allowed_districts` (supporting all 38 districts or region-specific schemes), `allowed_occupations`, `allowed_employment_statuses`, `min_education_level`, `allowed_ration_cards`, `requires_farmer`, `allowed_land_ownership`, `min_land_acres`, `max_land_acres`, `allowed_housing_statuses`, and special vulnerability flags (`widow`, `first_gen_graduate`, `pregnant_lactating`, `girl_child`).
   - Classifies every scheme into one of 4 strict statuses:
     - **`Eligible`**: All mandatory statutory rules are explicitly satisfied.
     - **`Requires Additional Information`**: All known mandatory rules pass, **and** 1–2 optional/unanswered profile fields (such as voluntary `social_category`, `ration_card_type`, or `land_area_acres`) are required to confirm final statutory eligibility.
     - **`Potentially Eligible`**: Mandatory core demographic rules pass, while soft/conditional operational criteria (such as seasonal crop registration, SHG membership, or institutional admission) apply at application time.
     - **`Ineligible`**: One or more mandatory statutory conditions failed (or scheme is `Application Closed` / `Archived`).
2. **Stage 2 — Content-Based NLP Similarity (`ml_recommender.py`)**:
   - Builds a bilingual/semantic feature document from the citizen's socio-economic profile (occupation, rural/urban context, education, farming/crop details, vulnerability tags, life-stage needs) and computes **TF-IDF Cosine Similarity** (plus optional `sentence-transformers` dense embeddings when installed) against verified scheme corpora.
3. **Stage 3 — Supervised Priority & Relevance Models (`DecisionTreeClassifier` & `RandomForestClassifier`)**:
   - Trained on structured `(citizen_feature_vector, scheme_attribute_vector)` pairs to estimate welfare impact & relevance priority among non-ineligible schemes (`RandomForest` probability + `DecisionTree` interpretable path depth), evaluated via Accuracy, Precision, Recall, F1-Score, and ROC-AUC.
4. **Stage 4 — Explainable AI (`xai_explainer.py`) & Smart Document Checklist (`checklist_service.py`)**:
   - Emits human-readable English & Tamil explanations listing:
     - **Satisfied Conditions** (with citizen's exact matching attribute vs. statutory rule),
     - **Failed Conditions** (exact disqualifying clause),
     - **Missing Information** (exact profile field needed to upgrade `Requires Additional Information` → `Eligible`),
     - **Tailored Smart Document Checklist** filtered dynamically to the citizen's profile and scheme requirements (never requesting irrelevant certificates).

---

## 5. Source Collection, Verification & Human-in-the-Loop Governance Strategy

1. **Authentic Sources Covered**:
   - Tamil Nadu State Portal (`https://www.tn.gov.in/schemes.php`)
   - National Scheme Portal (`https://www.myscheme.gov.in/`)
   - Tamil Nadu Agriculture AGRISNET (`https://www.tnagrisnet.tn.gov.in/home/schemes/`)
   - TAHDCO (`https://tahdco.com/`)
   - Social Welfare & Women Empowerment (`https://tnsocialwelfare.tn.gov.in/`)
   - Adi Dravidar & Tribal Welfare (`https://tnadw.tn.gov.in/`)
   - Open Government Data (`https://data.gov.in/`)
   - Tamil Nadu Stationery & Printing / e-Gazette (`https://www.stationeryprinting.tn.gov.in/`)
2. **Ethical & Compliant Ingestion Rules**:
   - Strictly checks `robots.txt` via `urllib.robotparser` before every HTTP request.
   - Identifies itself transparently via User-Agent, applies polite rate-limiting/timeouts, and **immediately halts and logs `MANUAL_REVIEW_REQUIRED`** if it encounters CAPTCHA, Turnstile, HTTP 401/403 authentication walls, or anti-bot gates—never attempting bypasses.
   - Supports multi-channel ingestion: permitted HTML scraping (`requests` + `BeautifulSoup4`), structured CSV/JSON downloads (`data.gov.in`), PDF guideline text extraction (`pypdf`), scanned G.O. OCR extraction hook (`pytesseract` + `Pillow` with graceful fallback), and manual Admin G.O. uploads.
3. **Verification Status Lifecycle**:
   - `Verified` → Checked against official source/G.O., active link, approved by Admin.
   - `Pending Verification` → Newly ingested or awaiting human review.
   - `Conflicting Information` → Discrepancy detected between two sources (e.g., subsidy amount mismatch between summary page and G.O. PDF); flagged clearly in UI.
   - `Outdated` → Verification timestamp older than threshold or superseded G.O. detected.
   - `Application Closed` → Seasonal window closed.
   - `Archived` → Discontinued scheme retained only for historical lookup.
4. **Scheduled Monitoring Without Unsafe Auto-Publish**:
   - `APScheduler` periodically polls permitted sources, computes field-level JSON diffs against the active `Verified` scheme record, stores a `StagedSchemeUpdate` + `SchemeVersion` snapshot, and dispatches an `AdminNotification`. Material changes to eligibility rules or subsidy amounts remain staged until an authorized Administrator compares side-by-side diffs and clicks **Approve & Publish**.

---

## 6. Complete Project Folder Structure

```text
Scheme TN/
├── docker-compose.yml                     # PostgreSQL 16 + FastAPI + React container orchestration
├── start_app.bat                          # One-click Windows launcher (Backend + Frontend)
├── start_app.ps1                          # PowerShell launcher with health check
├── README.md                              # Complete Windows installation, architecture & demo guide
├── database/
│   └── schema.sql                         # Production PostgreSQL 16 DDL, constraints & indexes
├── docs/
│   ├── ARCHITECTURE_BLUEPRINT.md          # System architecture, schema, DFD, AI/ML & verification design
│   ├── API_DOCUMENTATION.md               # Complete REST API reference & sample payloads
│   ├── PROJECT_REPORT.md                  # Final-year engineering report, UML diagrams & evaluation
│   └── MODEL_EVALUATION_RESULTS.md        # Auto-generated ML evaluation metrics & confusion matrices
├── backend/
│   ├── requirements.txt                   # Python dependencies
│   ├── .env.example                       # Environment variable template (PostgreSQL / JWT / Encryption)
│   ├── app/
│   │   ├── main.py                        # FastAPI entrypoint, CORS, lifespan seeding & scheduler hook
│   │   ├── core/
│   │   │   ├── config.py                  # Settings management (PostgreSQL URL + Windows SQLite fallback)
│   │   │   ├── database.py                # SQLAlchemy engine & session management
│   │   │   └── security.py                # PBKDF2/Bcrypt hashing, JWT tokens, Fernet PII encryption, RBAC
│   │   ├── models/
│   │   │   └── models.py                  # ORM entities: User, CitizenProfile, FamilyMember, Scheme, Versions, etc.
│   │   ├── schemas/
│   │   │   └── schemas.py                 # Pydantic v2 request/response validation schemas
│   │   ├── data/
│   │   │   ├── tn_districts.json          # All 38 TN districts with taluks, blocks & sample villages
│   │   │   ├── verified_schemes.json      # 65+ verified TN State & Central schemes (EN + Tamil Unicode)
│   │   │   └── sample_profiles.json       # Diverse rural/urban citizen & family demonstration profiles
│   │   ├── services/
│   │   │   ├── seed_service.py            # Idempotent DB seeder for schemes, sources, demo accounts & profiles
│   │   │   ├── ai/
│   │   │   │   ├── rule_engine.py         # Deterministic statutory eligibility checker
│   │   │   │   ├── ml_recommender.py      # TF-IDF, Cosine Similarity, Decision Tree, Random Forest & hybrid ranker
│   │   │   │   ├── xai_explainer.py       # Bilingual Explainable AI condition proof builder
│   │   │   │   ├── checklist_service.py   # Smart dynamic document checklist generator
│   │   │   │   └── family_intelligence.py # Consolidated multi-member household welfare analyzer
│   │   │   ├── chatbot/
│   │   │   │   └── rag_chatbot.py         # Multilingual (Tamil/English/Hindi) grounded RAG chatbot
│   │   │   ├── scraper/
│   │   │   │   └── collector.py           # Compliant scraper (robots.txt), data.gov.in client, PDF & OCR parser
│   │   │   ├── verification/
│   │   │   │   └── verifier.py            # Conflict detector, link checker, outdated detector & diff staging
│   │   │   └── scheduler/
│   │   │       └── monitor.py             # APScheduler periodic source monitor & admin alert generator
│   │   └── api/
│   │       ├── deps.py                    # Current user & role guards
│   │       └── routes/
│   │           ├── auth.py                # Registration, login, current user
│   │           ├── profile.py             # Citizen profile, 38-district metadata, family members, demo loader
│   │           ├── schemes.py             # Search, filter, details, saved & recently viewed schemes
│   │           ├── recommendations.py     # Personal recommendations, Family Welfare Intelligence, checklist
│   │           ├── chatbot.py             # Tamil/English/Hindi RAG chat endpoint
│   │           └── admin.py               # Admin analytics, scheme CRUD, verification diff review, scraper trigger
│   ├── scripts/
│   │   └── train_and_evaluate.py          # Trains Decision Tree, Random Forest & TF-IDF; outputs evaluation report
│   └── tests/
│       ├── test_rule_engine.py            # Unit tests for mandatory eligibility rules & edge cases
│       ├── test_hybrid_ml_and_chatbot.py  # AI/ML ranking invariance, XAI, family intelligence & RAG grounding tests
│       └── test_api_and_security.py       # Integration tests for auth, RBAC, PII protection & admin approval flow
└── frontend/
    ├── package.json                       # React 18, Vite, Tailwind CSS, Recharts, Lucide Icons
    ├── vite.config.js                     # Dev server & API proxy configuration
    ├── tailwind.config.js                 # Digital Governance Dark-Blue & White accessible theme + Tamil fonts
    ├── index.html                         # Noto Sans Tamil + Inter typography & accessibility metadata
    └── src/
        ├── main.jsx
        ├── App.jsx                        # Role-aware router & governance layout
        ├── i18n/
        │   └── translations.js            # Complete English & Tamil UI localization dictionary
        ├── context/
        │   ├── AuthContext.jsx            # JWT session & role state
        │   └── LanguageContext.jsx        # Instant EN / தமிழ் switcher
        ├── services/
        │   └── api.js                     # Axios client with JWT interceptor
        ├── components/
        │   ├── Navbar.jsx                 # Governance header, language toggle, role navigation
        │   ├── DisclaimerBanner.jsx       # Mandatory non-government prototype notice
        │   ├── Footer.jsx                 # Authentic source links & data protection statement
        │   └── SchemeRecommendationCard.jsx # XAI badge, match score, satisfied/failed/missing pills, verification tag
        └── pages/
            ├── LandingPage.jsx
            ├── LoginPage.jsx
            ├── RegisterPage.jsx
            ├── ProfileFormPage.jsx        # Progressive citizen + household member profile builder (all 38 districts)
            ├── DashboardPage.jsx          # Citizen recommendation dashboard + status tabs + XAI inspector
            ├── FamilyWelfarePage.jsx      # Consolidated household welfare intelligence report
            ├── SchemeSearchPage.jsx       # 38-district, category, level & verification-aware directory
            ├── SchemeDetailsPage.jsx      # Bilingual details, G.O. reference, source verification & procedure
            ├── ChatbotPage.jsx            # Tamil/English/Hindi AI assistant + Web Speech voice input
            ├── DocumentChecklistPage.jsx  # Smart consolidated & per-scheme document checklist
            ├── SavedSchemesPage.jsx       # Bookmarked & recently viewed schemes
            ├── AdminLoginPage.jsx         # Dedicated administrator governance sign-in
            ├── AdminDashboardPage.jsx     # KPI overview & district-wise Recharts analytics
            ├── AdminSchemesPage.jsx       # Scheme management, G.O./CSV upload & version history
            └── AdminVerificationPage.jsx  # Source monitor, conflict alerts & side-by-side diff approval queue
```
