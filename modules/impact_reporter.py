import json
import os
import sys
from datetime import datetime

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import generate_response
from database import get_connection

def load_prompt():
    prompt_path = os.path.join(os.path.dirname(os.path.dirname(__file__)),
                               "prompts", "impact_prompt.txt")
    with open(prompt_path, "r") as f:
        return f.read()

def log_to_file(order_id, prompt, response):
    log_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "logs")
    os.makedirs(log_dir, exist_ok=True)

    log_file = os.path.join(log_dir, f"impact_log_{datetime.now().strftime('%Y-%m-%d')}.json")

    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "order_id": order_id,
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

def calculate_metrics(products: list) -> dict:
    """
    Calculate sustainability metrics from product list.
    This is pure business logic - no AI involved.
    Each product should have: name, quantity, is_local, plastic_weight_kg, carbon_factor_kg
    """
    total_plastic_saved = 0
    total_carbon_avoided = 0
    local_products = 0
    total_products = len(products)

    for product in products:
        quantity = product.get("quantity", 1)
        plastic_weight = product.get("plastic_weight_kg", 0.1)
        carbon_factor = product.get("carbon_factor_kg", 0.05)
        is_local = product.get("is_local", False)

        total_plastic_saved += plastic_weight * quantity
        total_carbon_avoided += carbon_factor * quantity

        if is_local:
            local_products += 1

    local_sourcing_percent = (local_products / total_products * 100) if total_products > 0 else 0

    return {
        "plastic_saved_kg": round(total_plastic_saved, 2),
        "carbon_avoided_kg": round(total_carbon_avoided, 2),
        "local_sourcing_percent": round(local_sourcing_percent, 1),
        "local_products_count": local_products,
        "total_products_count": total_products
    }

def save_to_db(order_id, company_name, products, metrics, ai_result, raw_response):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO impact_reports
        (order_id, company_name, products, plastic_saved_kg, carbon_avoided_kg, local_sourcing_percent, impact_statement, raw_ai_response)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        order_id,
        company_name,
        json.dumps(products),
        metrics["plastic_saved_kg"],
        metrics["carbon_avoided_kg"],
        metrics["local_sourcing_percent"],
        ai_result.get("impact_statement", ""),
        raw_response
    ))
    conn.commit()
    conn.close()

def generate_impact_report(order_id: str, company_name: str, products: list) -> dict:
    # Step 1: Calculate metrics with business logic (no AI)
    print(f"📊 Calculating metrics for order: {order_id}")
    metrics = calculate_metrics(products)

    # Step 2: Build prompt with real calculated numbers
    base_prompt = load_prompt()

    full_prompt = f"""{base_prompt}

Generate an impact report for:
Order ID: {order_id}
Company: {company_name}
Plastic Saved: {metrics['plastic_saved_kg']} kg
Carbon Avoided: {metrics['carbon_avoided_kg']} kg
Local Sourcing: {metrics['local_sourcing_percent']}% ({metrics['local_products_count']} out of {metrics['total_products_count']} products sourced locally)
"""

    print(f"🤖 Generating impact narrative for: {company_name}")
    raw_response = generate_response(full_prompt)

    # Log to file and DB
    log_to_file(order_id, full_prompt, raw_response)
    log_to_db("impact_reporter", full_prompt, raw_response)

    # Parse JSON response
    try:
        ai_result = json.loads(raw_response.strip())
    except json.JSONDecodeError:
        import re
        json_match = re.search(r'\{.*\}', raw_response, re.DOTALL)
        if json_match:
            ai_result = json.loads(json_match.group())
        else:
            raise ValueError(f"❌ Could not parse AI response as JSON: {raw_response}")

    # Step 3: Combine metrics + AI narrative into final report
    final_report = {
        "order_id": order_id,
        "company_name": company_name,
        "metrics": metrics,
        "narrative": ai_result
    }

    # Save to database
    save_to_db(order_id, company_name, products, metrics, ai_result, raw_response)

    print("✅ Impact report generated and saved!")
    return final_report


if __name__ == "__main__":
    # Test with sample order
    test_products = [
        {"name": "Bamboo Toothbrush", "quantity": 50, "is_local": True, "plastic_weight_kg": 0.05, "carbon_factor_kg": 0.02},
        {"name": "Recycled Notebook", "quantity": 30, "is_local": True, "plastic_weight_kg": 0.02, "carbon_factor_kg": 0.01},
        {"name": "Organic Cotton Bag", "quantity": 20, "is_local": False, "plastic_weight_kg": 0.1, "carbon_factor_kg": 0.05},
        {"name": "Compostable Cutlery Set", "quantity": 100, "is_local": True, "plastic_weight_kg": 0.08, "carbon_factor_kg": 0.03},
    ]

    result = generate_impact_report(
        order_id="ORD-2024-001",
        company_name="GreenTech Solutions",
        products=test_products
    )

    print("\n📦 Result:")
    print(json.dumps(result, indent=2))