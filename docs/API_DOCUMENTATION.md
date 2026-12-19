# REST API Documentation — AI-Based Tamil Nadu Rural Government Scheme Recommender

Interactive OpenAPI 3.1 / Swagger UI is automatically served at:
- **Swagger UI**: `http://127.0.0.1:8000/docs`
- **ReDoc**: `http://127.0.0.1:8000/redoc`

All protected endpoints use standard JWT Bearer authentication:
```http
Authorization: Bearer <access_token>
```

---

## 1. System & Health

### `GET /api/health`
Returns service readiness and the mandatory non-government informational prototype disclaimer.

---

## 2. Authentication (`/api/auth`)

| Method | Endpoint | Auth | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/auth/register` | Public | Register a citizen account (rejects 12-digit Aadhaar numbers; encrypts optional phone via Fernet). |
| `POST` | `/api/auth/login` | Public | Authenticate Citizen, Verifier, or Admin and receive JWT access token. |
| `GET` | `/api/auth/me` | Bearer | Retrieve current authenticated user metadata and role (`citizen`, `verifier`, `admin`). |

---

## 3. Citizen Profile, 38-District Geography & Household Members (`/api/profile`)

| Method | Endpoint | Auth | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/profile/geography` | Public | Returns all **38 Tamil Nadu districts** with Tamil names, region flags, Taluks, Blocks, and sample Villages. |
| `GET` | `/api/profile/sample-profiles` | Public | Lists 6 pre-configured Tamil Nadu rural & urban multi-member citizen personas for demonstration. |
| `GET` | `/api/profile/me` | Bearer | Fetch current citizen socio-economic profile and household members. |
| `PUT` | `/api/profile/me` | Bearer | Update citizen profile (supports optional/voluntary fields). |
| `POST` | `/api/profile/family-members` | Bearer | Add a household family member (spouse, child, student, senior citizen, etc.). |
| `DELETE` | `/api/profile/family-members/{id}` | Bearer | Remove a household member. |
| `POST` | `/api/profile/apply-sample/{profile_key}` | Bearer | Load a sample Tamil Nadu household persona in one click. |

---

## 4. Verified Government Schemes Directory (`/api/schemes`)

| Method | Endpoint | Auth | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/schemes` | Public | Search & filter schemes by `q` (English/Tamil), `category`, `level` (`State`/`Central`/`Joint`), `district`, `residence_type`, and `verification_status`. |
| `GET` | `/api/schemes/{scheme_id}` | Optional Bearer | Full bilingual scheme details, G.O. reference, personal rule check, smart document checklist, and verification audit history. |
| `POST` | `/api/schemes/{scheme_id}/save` | Bearer | Toggle bookmarking a scheme for the citizen. |
| `GET` | `/api/schemes/user/saved-and-recent` | Bearer | List bookmarked schemes and recently viewed schemes. |

---

## 5. Hybrid AI Recommendations, Explainable AI & Family Intelligence (`/api/recommendations`)

| Method | Endpoint | Auth | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/recommendations/me` | Bearer | Executes Mandatory Deterministic Rule Gate + TF-IDF Cosine Similarity + Random Forest/Decision Tree Ranker + Bilingual XAI proofs. |
| `POST` | `/api/recommendations/preview` | Public | Stateless instant eligibility & XAI evaluation without account registration or PII storage. |
| `GET` | `/api/recommendations/family-intelligence` | Bearer | Runs **Family Welfare Intelligence** across all household members and returns consolidated household benefits & life-stage matrix. |
| `GET` | `/api/recommendations/document-checklist` | Bearer | Returns deduplicated master document checklist (`scope=eligible` or `scope=saved`) with Tamil Nadu issuing authorities. |

---

## 6. Grounded Multilingual RAG Chatbot (`/api/chatbot`)

### `POST /api/chatbot/ask`
- **Payload**:
  ```json
  {
    "message": "விவசாயிகளுக்கு என்னென்ன அரசுத் திட்டங்கள் உள்ளன?",
    "language": "auto",
    "use_profile_context": true
  }
  ```
- **Response**: Grounded answer strictly citing verified DB records (never fabricating rules or amounts), detected language (`ta`/`en`/`hi`), intent (`discovery`/`documents`/`eligibility`/`benefits`/`procedure`), referenced scheme cards, and suggested follow-up questions.

---

## 7. Governance Admin, Source Monitoring & Verification Workflow (`/api/admin`)

*(Requires `admin` or `verifier` JWT role)*

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/admin/analytics` | Governance KPIs, 38-district recommendation metrics, verification distribution, ML evaluation telemetry, and unread alerts. |
| `GET` | `/api/admin/schemes` | List all schemes including `Pending Verification`, `Conflicting Information`, `Outdated`, and `Archived`. |
| `POST` | `/api/admin/schemes` | Create new verified scheme + v1 `SchemeVersion` snapshot + `VerificationLog`. |
| `PUT` | `/api/admin/schemes/{id}` | Edit scheme / eligibility rules, incrementing `version_number` and archiving snapshot. |
| `GET` | `/api/admin/schemes/{id}/versions` | Inspect historical version snapshots for a scheme. |
| `GET` | `/api/admin/staged-updates` | List queued updates detected by monitor or uploaded datasets awaiting human diff review. |
| `POST` | `/api/admin/staged-updates/{id}/review` | Approve & publish (or reject) a staged diff update with reviewer audit notes. |
| `GET` | `/api/admin/sources` | View health & robots.txt compliance status of the 8 authentic government sources. |
| `POST` | `/api/admin/sources/run-monitor` | Trigger an immediate compliant source monitoring & verification freshness cycle. |
| `POST` | `/api/admin/upload-document` | Upload `.json`, `.csv`, `.pdf` (G.O. extractor), or `.png`/`.jpg` (OCR extractor). |
| `GET` | `/api/admin/users` | View registered accounts and roles. |
