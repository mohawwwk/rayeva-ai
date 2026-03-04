# 🌱 Rayeva AI Systems
### Full Stack AI Intern Assignment — Applied AI for Sustainable Commerce

A production-ready AI backend built with **Python, Flask, Groq (LLaMA 3.3 70B), SQLite, and Twilio**.
All 4 modules fully implemented and tested.

---

## 🚀 Quick Start

### 1. Clone the repository
```bash
git clone https://github.com/mohawwwk/rayeva-ai.git
cd rayeva-ai
```

### 2. Create virtual environment
```bash
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Mac/Linux
```

### 3. Install dependencies
```bash
pip install flask groq python-dotenv twilio
```

### 4. Set up environment variables
Create a `.env` file in the root directory:
```
GROQ_API_KEY=your_groq_api_key_here
TWILIO_ACCOUNT_SID=your_twilio_account_sid_here
TWILIO_AUTH_TOKEN=your_twilio_auth_token_here
TWILIO_WHATSAPP_NUMBER=whatsapp:+14155238886
```

### 5. Initialize database and run server
```bash
python app.py
```

Server runs at `http://127.0.0.1:5000`

---

## 📁 Project Structure
```
rayeva-ai/
├── app.py                    # Flask app + Groq AI client + all API routes
├── database.py               # SQLite setup and connection
├── .env                      # API keys (never commit this)
├── .env.example              # Template for environment variables
├── modules/
│   ├── __init__.py
│   ├── category_tagger.py    # Module 1 — AI category & tag generation
│   ├── proposal_generator.py # Module 2 — AI B2B proposal generation
│   ├── impact_reporter.py    # Module 3 — AI impact report generation
│   └── whatsapp_bot.py       # Module 4 — AI WhatsApp support bot
├── prompts/
│   ├── category_prompt.txt   # Module 1 prompt template
│   ├── proposal_prompt.txt   # Module 2 prompt template
│   └── impact_prompt.txt     # Module 3 prompt template
├── logs/                     # AI prompt & response logs (auto-generated)
└── README.md
```

---

## ✅ Module 1: AI Auto-Category & Tag Generator

Automatically assigns categories, sub-categories, SEO tags, and sustainability filters to products.

**Endpoint:** `POST /api/categorize`

**Input:**
```json
{
  "product_name": "Bamboo Toothbrush",
  "product_description": "Biodegradable toothbrush made from organic bamboo with BPA-free bristles"
}
```

**Output:**
```json
{
  "success": true,
  "data": {
    "primary_category": "Personal Care",
    "sub_category": "Oral Care",
    "seo_tags": [
      "bamboo-toothbrush",
      "eco-friendly-oral-care",
      "biodegradable-toothbrush",
      "plastic-free",
      "sustainable-dental"
    ],
    "sustainability_filters": [
      "biodegradable",
      "plastic-free",
      "organic",
      "natural"
    ]
  }
}
```

**How it works:**
1. Product name and description are injected into a carefully engineered prompt
2. Groq LLaMA 3.3 70B returns structured JSON
3. Response is validated and parsed with fallback regex extraction
4. Result is saved to `product_categories` table in SQLite
5. Full prompt and response logged to `/logs` folder and `ai_logs` table

**Prompt Design:**
- Predefined category list prevents AI hallucination
- Strict JSON-only output rules enforced in prompt
- Sustainability filters constrained to fixed approved list
- Example output included to guide model formatting

---

## ✅ Module 2: AI B2B Proposal Generator

Generates complete B2B proposals with product mix, budget allocation, cost breakdown, and sustainability impact.

**Endpoint:** `POST /api/proposal`

**Input:**
```json
{
  "company_name": "GreenTech Solutions",
  "budget": 5000,
  "industry": "Technology",
  "requirements": "Sustainable office supplies and eco-friendly employee gift kits"
}
```

**Output:**
```json
{
  "success": true,
  "data": {
    "company_name": "GreenTech Solutions",
    "product_mix": [
      {
        "product_name": "Recycled Notebook Set",
        "category": "Office & Stationery",
        "unit_price": 12.99,
        "recommended_quantity": 50,
        "sustainability_highlights": ["recycled-paper", "plastic-free", "biodegradable"]
      }
    ],
    "budget_allocation": {
      "products_cost": 3910.0,
      "shipping_cost": 391.0,
      "contingency": 195.5,
      "total": 4496.5
    },
    "cost_breakdown": [...],
    "impact_positioning": {
      "plastic_saved_kg": 12.5,
      "carbon_avoided_kg": 8.3,
      "summary": "This order will prevent 12.5kg of plastic waste..."
    },
    "proposal_summary": "A comprehensive sustainable product proposal..."
  }
}
```

**How it works:**
1. Company details and budget injected into proposal prompt
2. Groq LLaMA 3.3 70B generates full structured proposal
3. Budget constraints enforced directly in prompt
4. Result saved to `b2b_proposals` table
5. Full prompt and response logged to `/logs` and `ai_logs` table

**Prompt Design:**
- Budget passed explicitly so AI respects financial constraints
- Fixed allocation formula (10% shipping, 5% contingency) ensures consistency
- Impact metrics grounded in product sustainability data
- Executive summary adds real business value

---

## ✅ Module 3: AI Impact Reporting Generator

Calculates real sustainability metrics from order data and generates compelling human-readable impact reports.

**Endpoint:** `POST /api/impact-report`

**Input:**
```json
{
  "order_id": "ORD-2024-001",
  "company_name": "GreenTech Solutions",
  "products": [
    {
      "name": "Bamboo Toothbrush",
      "quantity": 50,
      "is_local": true,
      "plastic_weight_kg": 0.05,
      "carbon_factor_kg": 0.02
    }
  ]
}
```

**Output:**
```json
{
  "success": true,
  "data": {
    "order_id": "ORD-2024-001",
    "company_name": "GreenTech Solutions",
    "metrics": {
      "plastic_saved_kg": 13.1,
      "carbon_avoided_kg": 5.3,
      "local_sourcing_percent": 75.0,
      "local_products_count": 3,
      "total_products_count": 4
    },
    "narrative": {
      "impact_statement": "GreenTech Solutions prevented 13.1kg of plastic waste...",
      "local_sourcing_summary": "75% of products sourced locally...",
      "key_achievements": [
        "Saved 13.1kg of plastic from entering the environment",
        "Avoided 5.3kg of carbon emissions",
        "Supported local economy with 75% local sourcing"
      ],
      "encouragement": "Keep leading the way in sustainable purchasing!"
    }
  }
}
```

**How it works:**
1. Business logic calculates real metrics from product data (no AI involved)
2. Calculated numbers injected into AI prompt
3. Groq LLaMA 3.3 70B generates inspiring human-readable narrative
4. Combined metrics and narrative saved to `impact_reports` table
5. Logged to `/logs` and `ai_logs` table

**Key Architecture Decision:**
AI only writes the narrative — all numbers come from pure Python business logic.
This ensures accuracy and keeps AI and business logic cleanly separated.

---

## ✅ Module 4: AI WhatsApp Support Bot

AI-powered WhatsApp bot that handles customer support using real database data, with intent classification and escalation.

**Webhook Endpoint:** `POST /api/whatsapp/webhook`

**Supported Intents:**

| Intent | Trigger Keywords | Action |
|---|---|---|
| order_status | order, status, track, delivery | Fetch real order from DB |
| return_policy | return, policy, exchange | Answer from policy document |
| escalate | refund, money back, cancel | Flag + log escalation |
| general | anything else | AI general response |

**How it works:**
1. WhatsApp message received via Twilio webhook
2. Intent classified using keyword matching (pure business logic, no AI)
3. Context fetched from database based on intent
4. Groq LLaMA 3.3 70B generates contextual response
5. Conversation logged to `whatsapp_logs` table
6. Escalations logged to `escalations` table
7. Response sent back via Twilio WhatsApp API

**Key Architecture Decision:**
Intent classification happens BEFORE calling AI. This grounds responses
in real data and prevents AI from making up order information.

**Setup Requirements:**
- Twilio account with WhatsApp sandbox enabled
- ngrok for exposing localhost to Twilio webhook
- Webhook URL format: `https://your-ngrok-url/api/whatsapp/webhook`

---

## 🗄️ Database Schema
```sql
-- Module 1
CREATE TABLE product_categories (
    id, product_name, product_description,
    primary_category, sub_category,
    seo_tags, sustainability_filters,
    raw_ai_response, created_at
);

-- Module 2
CREATE TABLE b2b_proposals (
    id, company_name, budget,
    product_mix, budget_allocation,
    cost_breakdown, impact_summary,
    raw_ai_response, created_at
);

-- Module 3
CREATE TABLE impact_reports (
    id, order_id, company_name, products,
    plastic_saved_kg, carbon_avoided_kg,
    local_sourcing_percent, impact_statement,
    raw_ai_response, created_at
);

-- Module 4
CREATE TABLE whatsapp_logs (
    id, phone_number, user_message,
    ai_response, intent, escalated, created_at
);

CREATE TABLE escalations (
    id, phone_number, reason,
    original_message, status, created_at
);

-- All modules
CREATE TABLE ai_logs (
    id, module, prompt, response, created_at
);
```

---

## 🔧 System Architecture
```
┌─────────────────────────────────────────────────┐
│              Flask REST API (app.py)             │
│                   port 5000                      │
└──────┬──────────┬──────────┬────────────┬────────┘
       │          │          │            │
  /categorize  /proposal  /impact    /whatsapp
       │          │        -report    /webhook
       ▼          ▼          ▼            ▼
  category_  proposal_  impact_     whatsapp_
  tagger.py  generator  reporter    bot.py
       │          │          │            │
       └──────────┴──────────┴────────────┘
                       │
              ┌────────▼────────┐      ┌─────────────┐
              │   Groq API      │◄─────│ Prompt Files│
              │ LLaMA 3.3 70B   │      │  /prompts/  │
              └────────┬────────┘      └─────────────┘
                       │
              ┌────────▼────────┐      ┌─────────────┐
              │ SQLite Database │      │  Log Files  │
              │  (rayeva.db)    │      │   /logs/    │
              └─────────────────┘      └─────────────┘
```

---

## 🔑 Technical Decisions

| Decision | Reason |
|---|---|
| Groq + LLaMA 3.3 70B | Free, fast, excellent JSON output |
| SQLite | Zero-config, perfect for assignment scope |
| Prompts in .txt files | Clean separation of AI and business logic |
| JSON + DB logging | Full audit trail of all AI interactions |
| Intent classification before AI | Grounds responses in real data |
| Business logic for metrics | AI only narrates, never calculates |

---

## 📊 Evaluation Criteria Coverage

| Criteria | Implementation |
|---|---|
| Structured AI Outputs | All 4 modules return validated JSON with error handling |
| Business Logic Grounding | Budget constraints, category lists, intent classification, metric calculations |
| Clean Architecture | Modules, prompts, logs, routes all separated cleanly |
| Practical Usefulness | 4 real endpoints solving real business problems |
| Creativity & Reasoning | Impact metrics, sustainability filters, escalation system, proposal summaries |

---

## 🧪 Testing All Modules

**Module 1:**
```powershell
Invoke-WebRequest -Uri "http://127.0.0.1:5000/api/categorize" -Method POST -ContentType "application/json" -Body '{"product_name": "Bamboo Toothbrush", "product_description": "Biodegradable toothbrush made from organic bamboo"}' -UseBasicParsing
```

**Module 2:**
```powershell
Invoke-WebRequest -Uri "http://127.0.0.1:5000/api/proposal" -Method POST -ContentType "application/json" -Body '{"company_name": "GreenTech Solutions", "budget": 5000, "industry": "Technology", "requirements": "Sustainable office supplies"}' -UseBasicParsing
```

**Module 3:**
```powershell
Invoke-WebRequest -Uri "http://127.0.0.1:5000/api/impact-report" -Method POST -ContentType "application/json" -Body '{"order_id": "ORD-2024-001", "company_name": "GreenTech Solutions", "products": [{"name": "Bamboo Toothbrush", "quantity": 50, "is_local": true, "plastic_weight_kg": 0.05, "carbon_factor_kg": 0.02}]}' -UseBasicParsing
```

**Module 4 (terminal simulation):**
```bash
python -c "from modules.whatsapp_bot import handle_whatsapp_message; print(handle_whatsapp_message('+911234567890', 'What is my order status?'))"
```

---

## 🌿 Built for Rayeva — Sustainable Commerce AI
*Implemented all 4 modules using Python, Flask, Groq LLaMA 3.3 70B, SQLite, and Twilio*