# Final-Year Engineering Project Report
## AI-Based Tamil Nadu Rural Government Scheme Recommender System

> **Ethical & Legal Disclaimer:** This project is an independent academic and informational engineering prototype, **not** an official Tamil Nadu State or Government of India portal. Final eligibility determination, document scrutiny, and benefit sanctioning rest exclusively with the respective government department.

---

## 1. Executive Summary & Problem Statement

Rural and urban citizens across Tamil Nadu's **38 districts** have access to hundreds of State and Central welfare programmes spanning agriculture, farmers welfare, women empowerment, higher-education scholarships, SC/ST (TAHDCO/TNADW) and BC/MBC/Minority welfare, rural housing, disability support, fisheries, animal husbandry, and social security. However, citizens face four structural barriers:
1. **Fragmented Multi-Portal Information**: Scheme rules are scattered across department portals, Tamil Government Orders (G.O. Ms. Nos.), and Gazette PDFs.
2. **Complex Statutory Intersections**: Eligibility depends simultaneously on age, gender, marital status, annual family income, voluntary social category, benchmark disability percentage, rural/urban residence, notified district (e.g., Cauvery Delta or 14 Coastal districts), ration card type, landholding acreage, crop type, and housing condition.
3. **Black-Box AI Risks**: Pure LLM or pure collaborative/similarity recommenders hallucinate non-existent subsidy figures or recommend schemes whose mandatory statutory rules the citizen fails.
4. **Household Blindness**: Most tools evaluate one individual rather than analyzing the entire household (farmer head + homemaker spouse + college daughter + school son + elderly parent).

### Our Engineering Solution
We architected and implemented a **4-Tier Hybrid Deterministic + Explainable AI (XAI) Digital Governance Web Application** featuring:
- **70 Verified Tamil Nadu State & Central Schemes** across **18 Welfare Categories** in **Tamil Unicode (`தமிழ்`) and English**.
- **All 38 Tamil Nadu Districts** with cascading Taluk, Panchayat Union Block, and Village metadata.
- **Mandatory Statutory Rule Engine + Supervised ML Priority Ensemble** (`TfidfVectorizer` Cosine Similarity + `RandomForestClassifier` + `DecisionTreeClassifier`) where ML scores **never** override statutory eligibility boundaries.
- **Explainable AI (XAI)** showing exact *Satisfied Conditions*, *Failed Conditions*, and *Missing Information* for every scheme.
- **Family Welfare Intelligence** generating consolidated multi-member household reports and a **Smart Deduplicated Document Checklist**.
- **Grounded Multilingual RAG Chatbot** supporting Tamil Unicode, English, and optional Hindi with Web Speech voice input and zero-fabrication guardrails.
- **Human-in-the-Loop Source Collection, Verification & Scheduled Monitoring Engine** (`Requests`, `BeautifulSoup4`, `pypdf`, `pytesseract` OCR, `APScheduler`) that checks `robots.txt`, never bypasses CAPTCHAs, detects source conflicts, and stages material eligibility changes for Administrator diff approval before publication.

---

## 2. System Architecture Diagram

```mermaid
flowchart TD
    subgraph Frontend["Presentation Tier (React 18 + Tailwind CSS + Recharts)"]
        P_Public["Landing Page, Stateless Simulator & 38-District Scheme Directory"]
        P_Citizen["Citizen Portal: Profile, Family Builder, XAI Dashboard, Smart Checklist, Saved"]
        P_Chat["Multilingual RAG Chatbot (தமிழ் / English / हिन्दी + Voice Input)"]
        P_Admin["Admin Console: Analytics, Scheme CRUD, Source Monitor & Diff Approval"]
    end

    subgraph Backend["Application & Security Tier (Python FastAPI)"]
        Sec["JWT Auth + RBAC (citizen / verifier / admin) + PBKDF2 + Fernet PII Encryption + Aadhaar Guard"]
        Routers["REST Controllers: /auth, /profile, /schemes, /recommendations, /chatbot, /admin"]
    end

    subgraph AILayer["Hybrid AI/ML & Data Governance Tier"]
        Rules["Mandatory Deterministic Statutory Rule Gate\n(Eligible | Potentially Eligible | Requires Info | Ineligible)"]
        ML["Indic TF-IDF Cosine Similarity + Random Forest & Decision Tree Priority Rankers"]
        XAI["Bilingual Explainable AI Proof & Smart Document Checklist Generator"]
        Fam["Family Welfare Intelligence (Household Life-Stage Matrix)"]
        RAG["Grounded Multilingual RAG Engine (Zero-Hallucination Retrieval)"]
        Scraper["Compliant Collector: robots.txt HTML Scraper, data.gov.in API, PDF & OCR Parser"]
        Verify["Verification & Diff Staging Engine + APScheduler Periodic Monitor"]
    end

    subgraph Storage["Persistence Tier (PostgreSQL 16 Primary / Windows SQLite Local)"]
        DB[("Relational Database\n11 Normalized Tables + Version Snapshots + Audit Logs")]
        Models[("Serialized Scikit-Learn Artifacts (.joblib)")]
    end

    Frontend <-->|"REST JSON + Bearer JWT"| Backend
    Backend --> Sec
    Routers --> Rules --> ML --> XAI
    Routers --> Fam
    Routers --> RAG
    Routers --> Verify
    Scraper --> Verify --> DB
    ML <--> Models
    Routers <--> DB
```

---

## 3. UML Diagrams

### 3.1 UML Use Case Diagram

```mermaid
flowchart LR
    Guest(["Guest Citizen"])
    Citizen(["Registered Citizen"])
    Admin(["Governance Admin / Verifier"])
    Scheduler(["APScheduler Monitor"])

    Guest --> UC1("Browse & Search 70+ Bilingual Schemes across 38 Districts")
    Guest --> UC2("Run Instant No-Login Eligibility Simulator")
    Guest --> UC3("Ask Tamil / English / Hindi Grounded RAG Chatbot")

    Citizen --> UC1
    Citizen --> UC3
    Citizen --> UC4("Manage Optional Socio-Economic Profile & Family Members")
    Citizen --> UC5("View Hybrid AI Recommendations & Inspect XAI Rule Proofs")
    Citizen --> UC6("Generate Consolidated Family Welfare Intelligence Report")
    Citizen --> UC7("Generate & Print Smart Deduplicated Document Checklist")
    Citizen --> UC8("Bookmark & Track Recently Viewed Schemes")

    Admin --> UC9("Review Side-by-Side Diffs & Approve/Reject Staged Scheme Changes")
    Admin --> UC10("Upload Official PDF G.O.s, OCR Scans, or CSV/JSON Datasets")
    Admin --> UC11("Edit Schemes, Eligibility Rules & Inspect Historical Versions")
    Admin --> UC12("View 38-District Analytics & ML Model Evaluation Telemetry")

    Scheduler --> UC13("Poll Permitted Official Portals (robots.txt compliant) & Alert Admin")
```

### 3.2 UML Class Diagram

```mermaid
classDiagram
    class User {
        +int id
        +string email
        +string phone_encrypted
        +string password_hash
        +string full_name
        +string role
        +string preferred_language
    }

    class CitizenProfile {
        +int id
        +int user_id
        +int age
        +string gender
        +string marital_status
        +float annual_family_income
        +string social_category
        +bool is_differently_abled
        +string district
        +string taluk
        +string block
        +string village
        +string residence_type
        +string occupation
        +string education_level
        +string ration_card_type
        +bool is_farmer
        +float land_area_acres
        +string housing_status
    }

    class FamilyMember {
        +int id
        +int profile_id
        +string member_name
        +string relationship
        +int age
        +string gender
        +string occupation
        +string education_level
    }

    class Scheme {
        +int id
        +string scheme_code
        +string name_en
        +string name_ta
        +string category
        +string level
        +json eligibility_rules
        +float subsidy_amount_inr
        +json required_documents
        +string official_url
        +string go_reference
        +string verification_status
        +int version_number
    }

    class HybridSchemeRecommender {
        +TfidfVectorizer vectorizer
        +RandomForestClassifier rf_model
        +DecisionTreeClassifier dt_model
        +ensure_trained(schemes)
        +recommend(profile, schemes)
    }

    class StagedSchemeUpdate {
        +int id
        +int scheme_id
        +json proposed_data
        +json diff_summary
        +bool has_material_eligibility_change
        +bool conflict_flag
        +string review_status
    }

    User "1" --> "0..1" CitizenProfile : owns
    CitizenProfile "1" --> "0..*" FamilyMember : contains
    Scheme "1" --> "0..*" StagedSchemeUpdate : stages updates
    HybridSchemeRecommender ..> CitizenProfile : evaluates
    HybridSchemeRecommender ..> Scheme : ranks
```

### 3.3 UML Sequence Diagram — Hybrid AI Recommendation & Explainable AI Flow

```mermaid
sequenceDiagram
    actor C as Citizen (Browser)
    participant API as FastAPI /recommendations/me
    participant DB as PostgreSQL / ORM
    participant RE as Mandatory Rule Engine
    participant ML as TF-IDF + Random Forest Ranker
    participant XAI as XAI & Smart Checklist Builder

    C->>API: GET /api/recommendations/me (Bearer JWT)
    API->>DB: Load CitizenProfile + Published Non-Archived Schemes
    DB-->>API: Profile + 70 Verified Schemes
    loop Every Scheme
        API->>RE: evaluate_scheme_eligibility(profile, scheme)
        RE-->>API: Status (Eligible / Potentially / Requires Info / Ineligible) + Condition Proofs
    end
    API->>ML: Vectorize Bilingual Profile (Indic TF-IDF) + Predict RF/DT Priority Probabilities
    ML-->>API: Cosine Similarity + Ensemble Priority Probability
    API->>XAI: generate_xai_explanation() + generate_scheme_document_checklist()
    XAI-->>API: Bilingual Justifications + Verification Warnings + Tailored Checklists
    API->>DB: Insert anonymized RecommendationLog (district, counts)
    API-->>C: Tier-Sorted Recommendations + XAI Proofs + Benefit Summary
```

### 3.4 Verification Status State Machine Diagram

```mermaid
stateDiagram-v2
    [*] --> PendingVerification : Scraped / PDF-OCR / Admin Dataset Upload
    PendingVerification --> Verified : Admin Approves Against Official G.O.
    PendingVerification --> ConflictingInformation : Subsidy or Rule Mismatch Across Sources
    ConflictingInformation --> Verified : Admin Resolves Discrepancy & Publishes Version
    Verified --> Outdated : Last Verified > 180 Days (Freshness Auditor)
    Outdated --> Verified : Re-Verified by Admin / Monitor
    Verified --> ApplicationClosed : Seasonal Window Ends
    ApplicationClosed --> Verified : New Seasonal G.O. Notification
    Verified --> Archived : Scheme Discontinued / Superseded
```

### 3.5 Human-in-the-Loop Data Collection & Approval Workflow Diagram

```mermaid
flowchart TD
    Start(["Scheduled APScheduler Trigger / Admin File Upload"]) --> CheckType{"Ingestion Channel?"}
    CheckType -->|"Web URL"| Robots{"Allowed by robots.txt &\nNo CAPTCHA / 403?"}
    Robots -->|"No"| Halt["Halt Immediately (No Bypass)\nLog: Manual Upload Required"]
    Robots -->|"Yes"| ParseHTML["Extract via Requests + BeautifulSoup"]
    CheckType -->|"PDF / Image"| ParseDoc["Extract G.O. Refs & Amounts via pypdf / pytesseract OCR"]
    CheckType -->|"CSV / JSON / data.gov.in"| ParseStruct["Normalize Structured Scheme Fields"]

    ParseHTML --> DiffEngine["Compute Field-Level Diff vs. Active Verified Record"]
    ParseDoc --> DiffEngine
    ParseStruct --> DiffEngine

    DiffEngine --> MaterialCheck{"Material Eligibility or\nSubsidy Change?"}
    MaterialCheck -->|"Yes"| BlockAuto["Block Auto-Publish\nCreate StagedSchemeUpdate + AdminNotification"]
    MaterialCheck -->|"Conflict Detected"| FlagConflict["Set conflict_flag=true\nAlert Admin Critical"]
    BlockAuto --> AdminReview{"Human Administrator\nSide-by-Side Diff Review"}
    FlagConflict --> AdminReview
    AdminReview -->|"Approve"| Publish["Increment version_number\nSave SchemeVersion Snapshot & VerificationLog"]
    AdminReview -->|"Reject"| ArchiveReject["Mark Staged Update Rejected\nPreserve Active Verified Record"]
```

---

## 4. Hybrid AI/ML Evaluation Results

The supervised ranking models were trained and evaluated on **8,000 citizen–scheme interaction pairs** (`6,000` training / `2,000` held-out stratified test samples) across all **70 verified schemes** and **18 welfare categories**:

| Metric | Decision Tree Classifier | Random Forest Classifier (Ensemble) |
| :--- | :---: | :---: |
| **Accuracy** | 89.45% | **92.70%** |
| **Precision** | 71.38% | **71.63%** |
| **Recall** | 60.84% | **92.77%** |
| **F1-Score** | 65.69% | **80.84%** |
| **ROC-AUC** | 0.9109 | **0.9761** |
| **5-Fold Stratified CV F1** | 0.6948 ± 0.0348 | **0.8065 ± 0.0201** |
| **Statutory Ineligibility Override Rate** | **0.00% (Hard-Gated)** | **0.00% (Hard-Gated)** |

Top predictive features in the Random Forest ensemble:
1. `tfidf_cosine_sim` (`0.2505`) — Indic-aware (`[\w\u0B80-\u0BFF\u0900-\u097F]{2,}`) bilingual socio-economic text alignment
2. `income_ratio` (`0.1938`) — Economic vulnerability headroom relative to statutory income ceiling
3. `rule_specificity_count` (`0.1009`) — Number of targeted statutory clauses matched
4. `subsidy_log_norm` (`0.0984`) — Financial welfare impact magnitude
5. `farmer_alignment` (`0.0967`) & `is_rural_match` (`0.0580`) — Rural agricultural livelihood fit

---

## 5. Security, Privacy & Regulatory Governance Controls

1. **Zero Aadhaar Collection**: Input validators (`AADHAAR_PATTERN`) actively reject 12-digit Aadhaar strings in registration, profile notes, and chat queries (`HTTP 422`), enforcing strict data minimisation.
2. **Encryption & Password Security**: Passwords use **260,000-iteration PBKDF2-HMAC-SHA256** with random 128-bit salts and constant-time comparison; optional mobile numbers are encrypted at rest via **Fernet (AES-128-CBC + HMAC-SHA256)**.
3. **Role-Based Access Control (RBAC)**: Strict FastAPI dependency guards isolate `citizen` sessions from `verifier` and `admin` governance endpoints (`HTTP 403`).
4. **Traceability & Conflict Transparency**: Every recommendation retains `source_url`, `official_url`, `go_reference`, `last_verified_at`, and `verification_status`, displaying explicit amber warnings whenever a record is marked `Conflicting Information` or `Outdated`.
