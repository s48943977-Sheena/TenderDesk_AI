
from mcp.server.fastmcp import FastMCP

from database.db import (
    get_tenders,
    get_business_profile,
    get_tender_status,
    update_tender_status,
    get_risk_assessment
)

mcp = FastMCP("TenderDesk AI")


@mcp.tool()
def search_tenders() -> list:
    """Get all available tenders from the database."""
    return get_tenders()


@mcp.tool()
def get_tender_details(tender_id: str) -> dict:
    """Get details of a specific tender."""
    tenders = get_tenders()

    for tender in tenders:
        if tender["tender_id"] == tender_id:
            return tender

    return {"error": "Tender not found"}


@mcp.tool()
def get_business_information() -> dict:
    """Retrieve the saved business profile."""
    profile = get_business_profile()

    return profile if profile else {
        "error": "Business profile not found"
    }


@mcp.tool()
def check_tender_status(tender_id: str) -> dict:
    """Check the current status of a tender."""
    return {
        "tender_id": tender_id,
        "status": get_tender_status(tender_id)
    }


@mcp.tool()
def change_tender_status(
    tender_id: str,
    status: str
) -> dict:
    """Update a tender's workflow status."""
    allowed_statuses = [
        "New",
        "Under Review",
        "Eligible",
        "Bid Preparation",
        "Approved",
        "Submitted"
    ]

    if status not in allowed_statuses:
        return {"error": "Invalid tender status"}

    if not any(
        t["tender_id"] == tender_id
        for t in get_tenders()
    ):
        return {"error": "Tender not found"}

    update_tender_status(tender_id, status)

    return {
        "message": "Tender status updated",
        "tender_id": tender_id,
        "status": status
    }


@mcp.tool()
def get_tender_risk(tender_id: str) -> dict:
    """Retrieve a saved risk assessment."""
    risk = get_risk_assessment(tender_id)

    return risk if risk else {
        "error": "Risk assessment not available"
    }


if __name__ == "__main__":
    mcp.run()
