
import re
import json

from agents.gemini_client import ask_gemini



def find_value(pattern, text):
    match = re.search(
        pattern,
        text,
        re.IGNORECASE | re.MULTILINE
    )

    if not match:
        return "Not found"

    value = match.group(1).strip()

    next_labels = [
        "Tender Notice:",
        "Issuing Department:",
        "Place of Delivery:",
        "Last Date for Bid Submission:",
        "Estimated tender value:",
        "Average annual turnover",
        "Relevant work experience",
        "Technical specification:"
    ]

    for label in next_labels:
        parts = re.split(
            re.escape(label),
            value,
            maxsplit=1,
            flags=re.IGNORECASE
        )
        value = parts[0].strip()

    return value


def clean_currency(value):
    """Correct common PDF extraction errors in currency values."""

    value = value.strip()
    value = re.sub(r'^[Il|]\s*(?=\d)', '₹', value)

    return value


def analyze_with_gemini(text, extracted_details):
    """Use Gemini to analyse tender requirements and risks."""

    prompt = f"""
You are an expert tender analysis assistant for electrical
suppliers and contractors.

Analyse the following tender information carefully.

EXTRACTED DETAILS:
{json.dumps(extracted_details, indent=2)}

TENDER DOCUMENT TEXT:
{text[:25000]}

Return your response as valid JSON with these fields:

{{
    "tender_summary": "Short summary of the tender",
    "eligibility_requirements": [
        "List each eligibility requirement"
    ],
    "technical_specifications": [
        "List important technical specifications"
    ],
    "required_documents": [
        "List documents required for bidding"
    ],
    "important_conditions": [
        "List important tender conditions"
    ],
    "risks": [
        "List possible risks or unclear requirements"
    ],
    "recommendation": "Explain what the business should verify before bidding"
}}

Important:
- Do not invent missing information.
- Use "Not specified in the provided text" when information is missing.
- Do not claim that the business is eligible.
- Clearly distinguish extracted facts from items requiring verification.
- Return JSON only.
"""

    response = ask_gemini(prompt)

    # Remove Markdown code fences if Gemini includes them.
    response = response.strip()
    response = re.sub(r"^```(?:json)?\s*", "", response)
    response = re.sub(r"\s*```$", "", response)

    try:
        return json.loads(response)
    except json.JSONDecodeError:
        return {
            "analysis_text": response,
            "note": "Gemini returned a response that was not valid JSON."
        }


def analyze_tender(text):

    # Stage 1: Existing Python extraction
    tender = {
        "title": find_value(
            r"Tender Notice:\s*(.+)",
            text
        ),

        "department": find_value(
            r"Issuing Department:\s*(.+)",
            text
        ),

        "location": find_value(
            r"Place of Delivery:\s*(.+)",
            text
        ),

        "deadline": find_value(
            r"Last Date for Bid Submission:\s*(.+)",
            text
        ),

        "estimated_value": clean_currency(
            find_value(
                r"Estimated tender value:\s*(.+)",
                text
            )
        ),

        "required_turnover": find_value(
            r"Average annual turnover[\s\S]{0,200}?₹?\s*([\d,]+)",
            text
        ),

        "required_experience": find_value(
            r"Relevant work experience[\s\S]{0,200}?((?:At least|Minimum)\s+\d+\s+years?[^.\n]*)",
            text
        )
    }

    tender["technical_keywords"] = [
        word for word in [
            "transformer",
            "voltage",
            "three phase",
            "frequency",
            "cooling",
            "BIS",
            "IS standard"
        ]
        if word.lower() in text.lower()
    ]

    # Stage 2: Gemini AI analysis
    try:
        tender["ai_analysis"] = analyze_with_gemini(
            text,
            tender
        )
        tender["ai_status"] = "Success"

    except Exception as error:
        tender["ai_analysis"] = None
        tender["ai_status"] = "Unavailable"
        tender["ai_error"] = str(error)

    return tender
