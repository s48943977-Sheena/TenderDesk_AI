
def prepare_bid_draft(tender, profile, documents):

    if not profile:
        return {
            "status": "Profile Required",
            "message": "Please save your business profile first."
        }

    # Required business documents
    required_documents = [
        "GST Certificate",
        "PAN Card",
        "Business Registration",
        "Turnover Certificate",
        "Past Work Experience",
        "Technical Certificates"
    ]

    uploaded_documents = [
        doc["document_name"] for doc in documents
    ]

    missing_documents = [
        doc for doc in required_documents
        if doc not in uploaded_documents
    ]

    # Prepare technical proposal draft
    technical_proposal = f"""
TECHNICAL BID - DRAFT

Tender Title:
{tender.get("title", "Not specified")}

Tender Reference:
{tender.get("tender_id", "Not specified")}

Department:
{tender.get("department", "Not specified")}

Business Name:
{profile.get("business_name", "Not specified")}

Business Type:
{profile.get("business_type", "Not specified")}

Products / Services:
{profile.get("products", "Not specified")}

Tender Description:
{tender.get("description", "Not specified")}

IMPORTANT:
Technical specifications, compliance statements and
manufacturer details must be verified before submission.
"""

    # Prepare commercial bid checklist
    commercial_checklist = [
        "Confirm product and material prices",
        "Calculate transportation and delivery costs",
        "Calculate applicable taxes",
        "Check EMD and tender fee requirements",
        "Verify payment and delivery conditions",
        "Obtain authorised business approval"
    ]

    return {
        "status": "Draft Prepared",
        "technical_proposal": technical_proposal,
        "missing_documents": missing_documents,
        "commercial_checklist": commercial_checklist,
        "approval_required": True
    }
