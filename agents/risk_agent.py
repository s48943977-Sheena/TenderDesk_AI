
from agents.gemini_client import ask_gemini
import json
import re


def analyze_tender_risks(tender_text):

    prompt = f"""
You are a Tender Risk Analysis Agent for electrical suppliers.

Analyze this tender document and identify possible risks.

TENDER DOCUMENT:
{tender_text[:25000]}

Return valid JSON with these fields:

{{
    "financial_risks": [],
    "eligibility_risks": [],
    "technical_risks": [],
    "document_risks": [],
    "deadline_risks": [],
    "unclear_conditions": [],
    "overall_risk": "Low, Medium, or High",
    "recommendation": ""
}}

Rules:
- Do not invent information.
- Identify missing information as requiring verification.
- Pay special attention to EMD, tender fees, penalties,
  payment terms, delivery conditions and technical standards.
- Do not declare the tender safe or guarantee eligibility.
- Return JSON only.

IMPORTANT FICTIONAL TENDER DETECTION:
- Check whether the document says it is fictional,
  a sample, for testing, a demo, or not an official tender.
- If any such statement is explicitly present,
  classify overall_risk as High.
- Add the reason to document_risks.
- Clearly recommend not preparing or submitting
  a real bid using a fictional or test document.
- Do not classify a tender as fictional without
  evidence in the document.
"""

    response = ask_gemini(prompt).strip()

    response = re.sub(
        r"^```(?:json)?\s*|\s*```$",
        "",
        response
    )

    try:
        result = json.loads(response)

        # Additional safety check in Python
        fictional_terms = [
            "fictional",
            "for software testing",
            "test document",
            "sample tender",
            "demo tender",
            "not an actual tender"
        ]

        text_lower = tender_text.lower()

        if any(term in text_lower for term in fictional_terms):
            result["overall_risk"] = "High"

            warning = (
                "This document is identified as fictional or "
                "for testing. It must not be used for a real bid."
            )

            if warning not in result.get("document_risks", []):
                result.setdefault("document_risks", []).append(warning)

            result["recommendation"] = (
                "Do not prepare or submit a real bid using this "
                "document. Obtain and verify the official tender "
                "document first."
            )

        return result

    except json.JSONDecodeError:
        return {
            "error": "Invalid JSON response from Gemini",
            "analysis": response
        }
