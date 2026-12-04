
import json

from agents.gemini_client import ask_gemini

from mcp_client.agent_client import (
    search_tenders,
    get_business_information,
    check_tender_status,
    get_tender_risk
)


def coordinate_tenders():

    # 1. Retrieve information through MCP
    tenders = search_tenders()
    profile = get_business_information()

    if not isinstance(tenders, list):
        return {"error": "Could not retrieve tenders."}

    if not isinstance(profile, dict) or "error" in profile:
        return {"error": "Business profile not available."}

    # 2. Collect status and risk information
    tender_information = []

    for tender in tenders:
        tender_id = tender.get("tender_id")

        status = check_tender_status(tender_id)
        risk = get_tender_risk(tender_id)

        tender_information.append({
            "tender": tender,
            "status": status,
            "risk": risk
        })

    # 3. Prepare information for Gemini
    prompt = f"""
You are the Tender Coordinator Agent for TenderDesk AI.

Analyze the business profile and available tenders.

BUSINESS PROFILE:
{json.dumps(profile, indent=2)}

TENDER INFORMATION:
{json.dumps(tender_information, indent=2)}

Your responsibilities:
1. Identify tenders matching the business products.
2. Compare business turnover and experience with requirements.
3. Consider tender status and risk assessments.
4. Flag fictional or test tenders as blocked.
5. Identify missing risk assessments.
6. Recommend which tenders deserve further human review.
7. Explain the reasons clearly.

IMPORTANT RULES:
- Never guarantee eligibility or successful bidding.
- Never recommend bidding on fictional tenders.
- Missing risk information must be reported.
- Do not invent tender requirements.
- Human verification is mandatory.

Return a clear, structured recommendation.
"""

    # 4. Ask Gemini to coordinate the results
    try:
        response = ask_gemini(prompt)

        return {
            "status": "Success",
            "business": profile.get("business_name"),
            "total_tenders": len(tenders),
            "recommendations": response
        }

    except Exception as error:
        return {
            "error": f"Gemini analysis failed: {error}"
        }
