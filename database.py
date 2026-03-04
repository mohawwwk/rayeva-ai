import sqlite3
import os

DB_PATH = "rayeva.db"

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn
def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    # -------------------------------
    # Module 3 - Impact Reports
    # -------------------------------
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS impact_reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_idivier TEXT NOT NULL,
            company_name TEXT,
            products TEXT,
            plastic_saved_kg REAL,
            carbon_avoided_kg REAL,
            local_sourcing_percent REAL,
            impact_statement TEXT,
            raw_ai_response TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # -------------------------------
    # Module 1 - Product Categories & Tags
    # -------------------------------
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS product_categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT NOT NULL,
            product_description TEXT,
            primary_category TEXT,
            sub_category TEXT,
            seo_tags TEXT,
            sustainability_filters TEXT,
            raw_ai_response TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # -------------------------------
    # Module 2 - B2B Proposals
    # -------------------------------
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS b2b_proposals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company_name TEXT NOT NULL,
            budget REAL,
            product_mix TEXT,
            budget_allocation TEXT,
            cost_breakdown TEXT,
            impact_summary TEXT,
            raw_ai_response TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # -------------------------------
    # AI Logs (Assignment Requirement)
    # -------------------------------
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS ai_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            module TEXT NOT NULL,
            prompt TEXT NOT NULL,
            response TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # -------------------------------
    # Module 4 - WhatsApp Logs
    # -------------------------------
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS whatsapp_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            phone_number TEXT NOT NULL,
            user_message TEXT NOT NULL,
            ai_response TEXT NOT NULL,
            intent TEXT,
            escalated INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # -------------------------------
    # Escalations Table
    # -------------------------------
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS escalations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            phone_number TEXT,
            reason TEXT,
            original_message TEXT,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    conn.commit()
    conn.close()
    print("✅ Database initialized successfully!")


if __name__ == "__main__":
    init_db()