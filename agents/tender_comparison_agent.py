
from agents.gemini_client import ask_gemini
import json
import re


def compare_tenders(business_profile, tender_list, risk_results=None):

    risk_results = risk_results or {}

    prompt = f"""
You are a Tender Comparison Agent for electrical suppliers
and contractors.

BUSINESS PROFILE:
{json.dumps(business_profile, indent=2)}

AVAILABLE TENDERS:
{json.dumps(tender_list, indent=2)}

RISK ASSESSMENTS:
{json.dumps(risk_results, indent=2)}

Compare all tenders and rank them from best match to weakest match.

Consider:
1. Product and service match
2. Annual turnover requirement
3. Relevant work experience
4. Document readiness
5. Missing or unclear requirements
6. Tender authenticity and risk level

Return valid JSON in this format:

{{
    "ranked_tenders": [
        {{
            "tender_id": "",
            "tender_name": "",
            "match_score": 0,
            "eligibility_status": "",
            "strengths": [],
            "concerns": [],
            "recommendation": ""
        }}
    ],
    "overall_recommendation": ""
}}

Rules:
- Match score must be between 0 and 100.
- Do not invent tender requirements.
- Do not guarantee eligibility.
- Mark missing information as requiring verification.
- Clearly distinguish basic profile matching from
  complete legal and technical eligibility.
- A fictional, sample, demo, or test tender must never
  receive a recommendation to bid.
- A High or Medium Risk tender must not receive
  an unrestricted recommendation to bid.
- Missing risk assessments must be identified as
  Not Assessed, not Low Risk.
- Recommend official-document verification and
  human review before proceeding.
- Return JSON only.
"""

    response = ask_gemini(prompt).strip()

    response = re.sub(
        r"^```(?:json)?\s*|\s*```$",
        "",
        response
    )

    try:
        result = json.loads(response)

        if not isinstance(result, dict):
            raise ValueError("Gemini response must be a JSON object.")

        ranked_tenders = result.get("ranked_tenders", [])

        if not isinstance(ranked_tenders, list):
            raise ValueError("ranked_tenders must be a list.")

        # Enforce risk rules using Python.
        for tender in ranked_tenders:

            tender_id = str(tender.get("tender_id", ""))

            risk = risk_results.get(tender_id)

            if not isinstance(risk, dict) or not risk:

                tender["risk_assessment_status"] = "Not Assessed"

                tender["bid_readiness_status"] = (
                    "Not Ready - Risk Assessment Required"
                )

                tender["eligibility_status"] = (
                    "Not Assessed - Verification Required"
                )

                tender.setdefault("concerns", []).append(
                    "No saved risk assessment is available. "
                    "Complete risk analysis using the official "
                    "tender document before proceeding."
                )

                tender["recommendation"] = (
                    "Do not proceed with bid preparation until "
                    "the official tender document has been "
                    "analysed and its risks verified."
                )

                continue

            risk_level = str(
                risk.get("overall_risk", "")
            ).strip().lower()

            is_fictional = risk.get("is_fictional", False)

            if isinstance(is_fictional, str):
                is_fictional = (
                    is_fictional.strip().lower() == "true"
                )

            if is_fictional:

                tender["risk_assessment_status"] = "High - Fictional"

                tender["bid_readiness_status"] = (
                    "Blocked - Fictional Tender"
                )

                tender["eligibility_status"] = (
                    "Blocked - Authenticity Verification Required"
                )

                tender.setdefault("concerns", []).append(
                    "This tender is fictional or a sample document. "
                    "It must not be used for a real bid."
                )

                tender["recommendation"] = (
                    "Do not prepare or submit a real bid using "
                    "this document. Obtain and verify the official "
                    "tender document first."
                )

            elif risk_level == "high":

                tender["risk_assessment_status"] = "High"

                tender["bid_readiness_status"] = (
                    "Blocked - High Risk"
                )

                tender["eligibility_status"] = (
                    "Blocked - High Risk / Verification Required"
                )

                tender.setdefault("concerns", []).append(
                    "The tender has a High Risk assessment. "
                    "Further verification is required."
                )

                tender["recommendation"] = (
                    "Do not proceed with bid preparation until "
                    "the identified risks have been resolved "
                    "and the official tender is verified."
                )

            elif risk_level == "medium":

                tender["risk_assessment_status"] = "Medium"

                tender["bid_readiness_status"] = (
                    "Blocked - Further Verification Required"
                )

                tender["eligibility_status"] = (
                    "Review Required - Medium Risk"
                )

                tender.setdefault("concerns", []).append(
                    "The tender has a Medium Risk assessment. "
                    "Resolve the identified concerns before proceeding."
                )

                tender["recommendation"] = (
                    "Further verification and human review are "
                    "required before bid preparation."
                )

            elif risk_level == "low":

                tender["risk_assessment_status"] = "Low"

                tender["bid_readiness_status"] = (
                    "Human Review Required"
                )

                tender.setdefault("concerns", []).append(
                    "A Low Risk assessment does not guarantee "
                    "complete eligibility or tender authenticity."
                )

                tender["recommendation"] = (
                    "Proceed to human review. Verify all official "
                    "tender conditions and eligibility requirements "
                    "before making a final bid decision."
                )

            else:

                tender["risk_assessment_status"] = "Not Assessed"

                tender["bid_readiness_status"] = (
                    "Not Ready - Valid Risk Assessment Required"
                )

                tender["eligibility_status"] = (
                    "Not Assessed - Verification Required"
                )

                tender.setdefault("concerns", []).append(
                    "Risk assessment is missing a valid Low, "
                    "Medium, or High risk level."
                )

                tender["recommendation"] = (
                    "Complete and verify the tender risk assessment "
                    "before proceeding."
                )

        return result

    except (json.JSONDecodeError, ValueError) as error:

        return {
            "error": "Invalid comparison response from Gemini",
            "analysis": response,
            "details": str(error)
        }
