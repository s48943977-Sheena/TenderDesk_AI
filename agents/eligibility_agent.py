

import re

REQUIRED_DOCUMENTS = [
    "GST Certificate",
    "PAN Card",
    "Business Registration",
    "Turnover Certificate",
    "Past Work Experience",
    "Technical Certificates"
]


def extract_number(value):
    """Extract numeric values without changing their magnitude."""

    if value is None:
        return 0

    # Handle database numbers directly
    if isinstance(value, (int, float)):
        return int(value)

    # Handle text such as ₹20,00,000
    digits = re.sub(r"[^0-9]", "", str(value))
    return int(digits) if digits else 0

    
def extract_years(value):
    if isinstance(value, (int, float)):
        return int(value)

    match = re.search(r"(\d+)\s*years?", str(value), re.IGNORECASE)
    return int(match.group(1)) if match else 0

def analyze_eligibility(tender, profile, documents):

    if not profile:
        return {
            "status": "Profile Required",
            "checks": [],
            "missing_documents": REQUIRED_DOCUMENTS
        }

    checks = []

    # 1. Turnover check
    required_turnover = extract_number(
        tender.get("required_turnover", 0)
    )

    business_turnover = extract_number(
        profile.get("turnover", 0)
    )

    turnover_ok = business_turnover >= required_turnover

    checks.append({
        "requirement": "Annual Turnover",
        "required": required_turnover,
        "business": business_turnover,
        "status": "Meets requirement" if turnover_ok else "Does not meet requirement"
    })

    # 2. Experience check
    required_experience = extract_years(
        tender.get("required_experience", "")
    )

    business_experience = int(
        profile.get("experience", 0) or 0
    )

    experience_ok = business_experience >= required_experience

    checks.append({
        "requirement": "Work Experience",
        "required": required_experience,
        "business": business_experience,
        "status": "Meets requirement" if experience_ok else "Does not meet requirement"
    })

    # 3. Product matching
    business_products = str(
        profile.get("products", "")
    ).lower()

    tender_text = (
        str(tender.get("title", "")) + " " +
        " ".join(tender.get("technical_keywords", []))
    ).lower()

    product_words = [
        "transformer", "cable", "panel",
        "lighting", "maintenance"
    ]

    matching_products = [
        word for word in product_words
        if word in business_products and word in tender_text
    ]

    product_ok = bool(matching_products)

    checks.append({
        "requirement": "Product / Service Match",
        "required": tender.get("title", "Tender products"),
        "business": profile.get("products", ""),
        "status": "Matching product found" if product_ok else "Match not verified"
    })

    # 4. Document compliance
    uploaded_names = [
        doc["document_name"] for doc in documents
    ]

    missing_documents = [
        name for name in REQUIRED_DOCUMENTS
        if name not in uploaded_names
    ]

    # Overall business eligibility
    business_eligible = (
        turnover_ok and
        experience_ok and
        product_ok
    )

    return {
        "status": "Eligible" if business_eligible else "Not Eligible / Review Required",
        "checks": checks,
        "missing_documents": missing_documents,
        "documents_complete": len(missing_documents) == 0
    }
