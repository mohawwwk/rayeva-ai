import json
import os
import sys
from datetime import datetime

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import generate_response
from database import get_connection

def load_prompt():
    prompt_path = os.path.join(os.path.dirname(os.path.dirname(__file__)),
                               "prompts", "proposal_prompt.txt")
    with open(prompt_path, "r") as f:
        return f.read()

def log_to_file(company_name, prompt, response):
    log_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "logs")
    os.makedirs(log_dir, exist_ok=True)

    log_file = os.path.join(log_dir, f"proposal_log_{datetime.now().strftime('%Y-%m-%d')}.json")

    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "company_name": company_name,
        "prompt": prompt,
        "response": response
    }

    logs = []
    if os.path.exists(log_file):
        with open(log_file, "r") as f:
            logs = json.load(f)

    logs.append(log_entry)

    with open(log_file, "w") as f:
        json.dump(logs, f, indent=2)

def log_to_db(module, prompt, response):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO ai_logs (module, prompt, response) VALUES (?, ?, ?)",
        (module, prompt, response)
    )
    conn.commit()
    conn.close()

def save_to_db(company_name, budget, result, raw_response):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO b2b_proposals
        (company_name, budget, product_mix, budget_allocation, cost_breakdown, impact_summary, raw_ai_response)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (
        company_name,
        budget,
        json.dumps(result["product_mix"]),
        json.dumps(result["budget_allocation"]),
        json.dumps(result["cost_breakdown"]),
        json.dumps(result["impact_positioning"]),
        raw_response
    ))
    conn.commit()
    conn.close()

def generate_proposal(company_name: str, budget: float, industry: str, requirements: str) -> dict:
    base_prompt = load_prompt()

    full_prompt = f"""{base_prompt}

Now generate a proposal for:
Company Name: {company_name}
Industry: {industry}
Budget: ${budget} USD
Requirements: {requirements}
"""

    print(f"🤖 Generating proposal for: {company_name}")

    raw_response = generate_response(full_prompt)

    # Log to file and DB
    log_to_file(company_name, full_prompt, raw_response)
    log_to_db("proposal_generator", full_prompt, raw_response)

    # Parse JSON response
    try:
        result = json.loads(raw_response.strip())
    except json.JSONDecodeError:
        import re
        json_match = re.search(r'\{.*\}', raw_response, re.DOTALL)
        if json_match:
            result = json.loads(json_match.group())
        else:
            raise ValueError(f"❌ Could not parse AI response as JSON: {raw_response}")

    # Save to database
    save_to_db(company_name, budget, result, raw_response)

    print("✅ Proposal generated and saved!")
    return result


if __name__ == "__main__":
    test_result = generate_proposal(
        company_name="GreenTech Solutions",
        budget=5000,
        industry="Technology",
        requirements="Looking for sustainable office supplies and eco-friendly employee gift kits"
    )

    print("\n📦 Result:")
    print(json.dumps(test_result, indent=2))