import json
import sqlite3
from pathlib import Path

# Permanent database location
DB_PATH = Path(__file__).resolve().parent.parent / "tenderdesk.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# =====================================
# BUSINESS PROFILE DATABASE
# =====================================

def init_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS business_profile (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                business_name TEXT NOT NULL,
                owner_name TEXT NOT NULL,
                business_type TEXT,
                products TEXT,
                turnover REAL,
                experience INTEGER
            )
        """)


def save_business_profile(profile):
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO business_profile (
                id,
                business_name,
                owner_name,
                business_type,
                products,
                turnover,
                experience
            )
            VALUES (1, ?, ?, ?, ?, ?, ?)

            ON CONFLICT(id) DO UPDATE SET
                business_name = excluded.business_name,
                owner_name = excluded.owner_name,
                business_type = excluded.business_type,
                products = excluded.products,
                turnover = excluded.turnover,
                experience = excluded.experience
        """, (
            profile["business_name"],
            profile["owner_name"],
            profile["business_type"],
            profile["products"],
            profile["turnover"],
            profile["experience"]
        ))


def get_business_profile():
    with get_connection() as conn:
        result = conn.execute("""
            SELECT * FROM business_profile
            WHERE id = 1
        """).fetchone()

        return dict(result) if result else None


# =====================================
# TENDER DATABASE
# =====================================

def init_tender_db():
    with get_connection() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS tenders (
                tender_id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                category TEXT,
                department TEXT,
                location TEXT,
                estimated_value REAL,
                deadline TEXT,
                required_turnover REAL,
                required_experience INTEGER,
                description TEXT
            )
        """)

        sample_tenders = [
            (
                "TND001",
                "100 kVA Transformer Supply",
                "Transformer",
                "State Electricity Department",
                "Ballari, Karnataka",
                850000,
                "2026-12-15",
                2000000,
                3,
                "Supply of 100 kVA, 11 kV/433 V, three-phase distribution transformers."
            ),
            (
                "TND002",
                "Electrical Cable Supply",
                "Cables",
                "Public Works Department",
                "Bengaluru, Karnataka",
                450000,
                "2026-12-18",
                1000000,
                2,
                "Supply of insulated electrical cables."
            ),
            (
                "TND003",
                "Distribution Panel Installation",
                "Electrical Panels",
                "Municipal Corporation",
                "Ballari, Karnataka",
                650000,
                "2026-12-20",
                1500000,
                3,
                "Installation and testing of low-voltage distribution panels."
            ),
            (
                "TND004",
                "Substation Maintenance",
                "Maintenance",
                "State Electricity Department",
                "Hospet, Karnataka",
                1200000,
                "2026-12-22",
                3000000,
                5,
                "Annual maintenance of electrical substations."
            ),
            (
                "TND005",
                "LED Streetlight Installation",
                "Lighting",
                "Municipal Corporation",
                "Ballari, Karnataka",
                350000,
                "2026-12-25",
                800000,
                1,
                "Supply and installation of LED streetlights."
            )
        ]

        conn.executemany("""
            INSERT OR IGNORE INTO tenders
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, sample_tenders)


def get_tenders():
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT * FROM tenders
            ORDER BY deadline
        """).fetchall()

        return [dict(row) for row in rows]


def find_duplicate_tender(tender):
    with get_connection() as conn:
        result = conn.execute("""
            SELECT tender_id, title
            FROM tenders
            WHERE LOWER(TRIM(title)) = LOWER(TRIM(?))
              AND LOWER(TRIM(COALESCE(department, ''))) =
                  LOWER(TRIM(COALESCE(?, '')))
              AND LOWER(TRIM(COALESCE(deadline, ''))) =
                  LOWER(TRIM(COALESCE(?, '')))
            LIMIT 1
        """, (
            tender.get("title", ""),
            tender.get("department", ""),
            tender.get("deadline", "")
        )).fetchone()

        return dict(result) if result else None

def save_uploaded_tender(tender):
    with get_connection() as conn:

        conn.execute("""
            INSERT INTO tenders (
                tender_id,
                title,
                category,
                department,
                location,
                estimated_value,
                deadline,
                required_turnover,
                required_experience,
                description
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            tender["tender_id"],
            tender["title"],
            tender.get("category", "Not specified"),
            tender.get("department", "Not specified"),
            tender.get("location", "Not specified"),
            tender.get("estimated_value"),
            tender.get("deadline", "Not specified"),
            tender.get("required_turnover"),
            tender.get("required_experience"),
            tender.get("description", "")
        ))


def delete_duplicate_tender(tender_id):
    with get_connection() as conn:
        conn.execute("""
            DELETE FROM tenders
            WHERE tender_id = ?
        """, (tender_id,))


# =====================================
# DOCUMENT DATABASE
# =====================================

def init_document_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS business_documents (
                document_name TEXT PRIMARY KEY,
                file_name TEXT NOT NULL,
                file_data BLOB NOT NULL,
                uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)


def save_document(document_name, file_name, file_data):
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO business_documents (
                document_name,
                file_name,
                file_data
            )
            VALUES (?, ?, ?)

            ON CONFLICT(document_name) DO UPDATE SET
                file_name = excluded.file_name,
                file_data = excluded.file_data,
                uploaded_at = CURRENT_TIMESTAMP
        """, (
            document_name,
            file_name,
            file_data
        ))


def get_documents():
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT
                document_name,
                file_name,
                uploaded_at
            FROM business_documents
        """).fetchall()

        return [dict(row) for row in rows]
def init_approval_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS bid_approvals (
                tender_id TEXT PRIMARY KEY,
                approved INTEGER DEFAULT 0,
                approved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)


def save_bid_approval(tender_id, approved):
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO bid_approvals (tender_id, approved)
            VALUES (?, ?)
            ON CONFLICT(tender_id) DO UPDATE SET
                approved = excluded.approved,
                approved_at = CURRENT_TIMESTAMP
        """, (tender_id, int(approved)))


def get_bid_approval(tender_id):
    with get_connection() as conn:
        result = conn.execute("""
            SELECT approved FROM bid_approvals
            WHERE tender_id = ?
        """, (tender_id,)).fetchone()

        return bool(result["approved"]) if result else False

# =====================================
# COMMERCIAL BID CHECKLIST DATABASE
# =====================================

def init_checklist_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS commercial_checklist (
                tender_id TEXT NOT NULL,
                item_index INTEGER NOT NULL,
                item_name TEXT NOT NULL,
                is_checked INTEGER DEFAULT 0,
                PRIMARY KEY (tender_id, item_index)
            )
        """)


def save_checklist_item(tender_id, item_index, item_name, is_checked):
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO commercial_checklist (
                tender_id, item_index, item_name, is_checked
            )
            VALUES (?, ?, ?, ?)
            ON CONFLICT(tender_id, item_index) DO UPDATE SET
                item_name = excluded.item_name,
                is_checked = excluded.is_checked
        """, (
            tender_id,
            item_index,
            item_name,
            int(is_checked)
        ))


def get_checklist_item(tender_id, item_index):
    with get_connection() as conn:
        result = conn.execute("""
            SELECT is_checked
            FROM commercial_checklist
            WHERE tender_id = ? AND item_index = ?
        """, (tender_id, item_index)).fetchone()

        return bool(result["is_checked"]) if result else False
# =====================================
# TENDER RISK ASSESSMENT DATABASE
# =====================================

def init_risk_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS tender_risk_assessments (
                tender_id TEXT PRIMARY KEY,
                risk_data TEXT NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)


def save_risk_assessment(tender_id, risk_data):
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO tender_risk_assessments (
                tender_id,
                risk_data
            )
            VALUES (?, ?)

            ON CONFLICT(tender_id) DO UPDATE SET
                risk_data = excluded.risk_data,
                updated_at = CURRENT_TIMESTAMP
        """, (
            tender_id,
            json.dumps(risk_data)
        ))


def get_risk_assessment(tender_id):
    with get_connection() as conn:
        result = conn.execute("""
            SELECT risk_data
            FROM tender_risk_assessments
            WHERE tender_id = ?
        """, (tender_id,)).fetchone()

        if result:
            return json.loads(result["risk_data"])

        return None    
def init_tender_status_table():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS tender_status (
                tender_id TEXT PRIMARY KEY,
                status TEXT NOT NULL DEFAULT 'New',
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

def update_tender_status(tender_id, status):
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO tender_status (tender_id, status, updated_at)
            VALUES (?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(tender_id)
            DO UPDATE SET
                status = excluded.status,
                updated_at = CURRENT_TIMESTAMP
        """, (tender_id, status))

    # Save every status change in activity history
    save_tender_history(tender_id, status)

def get_tender_status(tender_id):
    with get_connection() as conn:
        result = conn.execute("""
            SELECT status
            FROM tender_status
            WHERE tender_id = ?
        """, (tender_id,)).fetchone()

        return result["status"] if result else "New"                

def init_tender_history_table():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS tender_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tender_id TEXT NOT NULL,
                status TEXT NOT NULL,
                changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

def save_tender_history(tender_id, status):
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO tender_history (tender_id, status)
            VALUES (?, ?)
        """, (tender_id, status))

def get_tender_history(tender_id):
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT status, changed_at
            FROM tender_history
            WHERE tender_id = ?
            ORDER BY id DESC
        """, (tender_id,)).fetchall()

        return [dict(row) for row in rows]

