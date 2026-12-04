from agents.tender_comparison_agent import compare_tenders
import pymupdf
import re
import uuid
import streamlit as st
from agents.tender_analyst import analyze_tender
from agents.risk_agent import analyze_tender_risks
from agents.eligibility_agent import analyze_eligibility
from agents.bid_preparation_agent import prepare_bid_draft
from mcp_client.agent_client import (
    search_tenders as mcp_search_tenders,
    get_business_information as mcp_get_business_information,
    get_tender_details as mcp_get_tender_details,
    check_tender_status as mcp_check_tender_status,
    change_tender_status as mcp_change_tender_status,
    get_tender_risk as mcp_get_tender_risk
)
from agents.tender_coordinator_agent import coordinate_tenders
from database.db import (
    init_db,
    save_business_profile,
    get_business_profile,
    init_tender_db,
    init_tender_status_table,
    init_tender_history_table,
    get_tender_history,
    update_tender_status,
    get_tender_status,
    get_tenders,
    find_duplicate_tender,
    save_uploaded_tender,
    delete_duplicate_tender,
    init_document_db,
    save_document,
    get_documents,
    init_approval_db,
    save_bid_approval,
    get_bid_approval,
    init_checklist_db,
    save_checklist_item,
    init_risk_db,
    save_risk_assessment,
    get_risk_assessment,
    get_checklist_item
)
# CONVERT EXTRACTED TENDER VALUES

def parse_amount(value):
    if value is None:
        return None

    cleaned = re.sub(r"[^\d.]", "", str(value))

    if not cleaned:
        return None

    try:
        return float(cleaned)
    except ValueError:
        return None


def parse_years(value):
    if value is None:
        return None

    match = re.search(r"\d+", str(value))

    if match:
        return int(match.group())

    return None
st.set_page_config(
    page_title="TenderDesk AI",
    page_icon="📑",
    layout="wide"
)

# Initialize databases
init_db()
init_tender_status_table()
init_tender_history_table()
init_tender_db()
init_document_db()
init_approval_db()
init_checklist_db()
init_risk_db()
st.title("📑 TenderDesk AI")
st.subheader("Your AI-powered tender management team")

st.write(
    "Helping electrical suppliers and contractors "
    "discover tenders, check eligibility and prepare bids."
)

# MCP INTEGRATION DASHBOARD
st.divider()
st.header("🔌 MCP Integration Dashboard")

if st.button("Test MCP Connection"):
    try:
        mcp_tenders = mcp_search_tenders()
        mcp_profile = mcp_get_business_information()

        st.success("MCP server connected successfully!")

        col1, col2 = st.columns(2)

        with col1:
            st.metric("MCP Tenders", len(mcp_tenders))

        with col2:
            st.metric(
                "Business Profile",
                "Connected" if mcp_profile else "Not Found"
            )

    except Exception as error:
        st.error(f"MCP connection failed: {error}")

# Load saved information
saved_profile = get_business_profile()
tenders = get_tenders()


# TENDER COORDINATOR AGENT
st.divider()
st.header("🤖 AI Tender Coordinator")

st.write(
    "Analyze all available tenders using MCP tools "
    "and Gemini AI."
)

if st.button("🚀 Run Tender Coordinator"):
    try:
        with st.spinner("Coordinator is analyzing tenders..."):
            coordinator_result = coordinate_tenders()

        if "error" in coordinator_result:
            st.error(coordinator_result["error"])

        else:
            st.success("Tender coordination completed!")

            st.metric(
                "Tenders Evaluated",
                coordinator_result["total_tenders"]
            )

            # COORDINATOR SUMMARY
            st.subheader("📊 Coordinator Summary")

            report = coordinator_result["recommendations"].upper()

            blocked_count = report.count("BLOCKED")
            missing_risk_count = report.count("MISSING RISK")

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric(
                    "Tenders Evaluated",
                    coordinator_result["total_tenders"]
                )

            with col2:
                st.metric("Blocked Warnings", blocked_count)

            with col3:
                st.metric("Missing Risk Warnings", missing_risk_count)

            st.subheader("AI Recommendations")
            st.markdown(coordinator_result["recommendations"])

    except Exception as error:
        st.error(f"Coordinator failed: {error}")

# Calculate pending business documents
required_documents = [
    "GST Certificate",
    "PAN Card",
    "Business Registration",
    "Turnover Certificate",
    "Past Work Experience",
    "Technical Certificates"
]

uploaded_names = [
    document["document_name"]
    for document in get_documents()
]

pending_count = sum(
    1 for name in required_documents
    if name not in uploaded_names
)

# ELIGIBILITY CHECKER
def check_eligibility(profile, tender):

    if not profile:
        return "Needs Review", "Business profile not available."

    products = profile.get("products") or ""

    if not products.strip():
        return "Needs Review", "Business products are missing."

    if (
        tender.get("required_turnover") is None
        or tender.get("required_experience") is None
        or not tender.get("category")
    ):
        return "Needs Review", "Tender requirements are incomplete."

    # Check product match
    product_list = [
        item.strip().lower()
        for item in products.replace("\n", ",").split(",")
        if item.strip()
    ]

    tender_text = (
        str(tender.get("title", "")) + " " +
        str(tender.get("category", "")) + " " +
        str(tender.get("description", ""))
    ).lower()

    product_match = any(
        product in tender_text
        for product in product_list
    )

    # Check turnover
    turnover_ok = (
        float(profile.get("turnover") or 0)
        >= float(tender["required_turnover"])
    )

    # Check experience
    experience_ok = (
        int(profile.get("experience") or 0)
        >= int(tender["required_experience"])
    )

    reasons = []

    if not product_match:
        reasons.append("Required product does not match your business.")

    if not turnover_ok:
        reasons.append("Your turnover is below the requirement.")

    if not experience_ok:
        reasons.append("Your experience is below the requirement.")

    if reasons:
        return "Not Eligible", " ".join(reasons)

    return "Eligible", "Product, turnover and experience requirements met."


# BUSINESS DASHBOARD
st.divider()
st.header("Business Dashboard")

eligibility_results = []

for tender in tenders:
    status, reason = check_eligibility(saved_profile, tender)

    eligibility_results.append({
        "Tender ID": tender["tender_id"],
        "Tender Name": tender["title"],
        "Eligibility": status,
        "Reason": reason
    })

eligible_count = sum(
    1 for result in eligibility_results
    if result["Eligibility"] == "Eligible"
)

col1, col2, col3 = st.columns(3)

col1.metric("Available Tenders", len(tenders))
col2.metric("Basic Profile Matches", eligible_count)
col3.metric("Pending Documents", pending_count)


# BUSINESS PROFILE
st.divider()
st.header("Business Profile")

with st.form("business_profile_form"):

    business_name = st.text_input(
        "Business Name",
        value=saved_profile["business_name"] if saved_profile else ""
    )

    owner_name = st.text_input(
        "Owner Name",
        value=saved_profile["owner_name"] if saved_profile else ""
    )

    business_types = [
        "Electrical Supplier",
        "Electrical Contractor",
        "Manufacturer",
        "Other"
    ]

    current_type = (
        saved_profile.get("business_type")
        if saved_profile else "Electrical Supplier"
    )

    type_index = (
        business_types.index(current_type)
        if current_type in business_types else 0
    )

    business_type = st.selectbox(
        "Business Type",
        business_types,
        index=type_index
    )

    products = st.text_area(
        "Products / Services",
        value=saved_profile["products"] if saved_profile else "",
        placeholder="Example: Transformers, cables, electrical panels"
    )

    turnover = st.number_input(
        "Annual Turnover (₹)",
        min_value=0,
        step=10000,
        value=int(saved_profile["turnover"]) if saved_profile else 0
    )

    experience = st.number_input(
        "Years of Experience",
        min_value=0,
        step=1,
        value=int(saved_profile["experience"]) if saved_profile else 0
    )

    submitted = st.form_submit_button("Save Business Profile")

    if submitted:
        if business_name.strip() and owner_name.strip():

            profile = {
                "business_name": business_name,
                "owner_name": owner_name,
                "business_type": business_type,
                "products": products,
                "turnover": turnover,
                "experience": experience
            }

            save_business_profile(profile)

            st.success("Business profile saved permanently!")
            st.rerun()

        else:
            st.error("Please enter the business name and owner name.")


# DISPLAY SAVED PROFILE
saved_profile = get_business_profile()

if saved_profile:
    st.subheader("Saved Business Information")
    st.json(saved_profile)




# TENDER DISCOVERY

tenders = get_tenders()

st.divider()
st.header("🔍 Tender Discovery")

st.write(
    "Explore available electrical tender opportunities "
    "and check their source verification status."
)

if tenders:

    st.info(
        "Built-in sample tenders are provided for demonstration. "
        "Uploaded tenders are extracted from user-provided PDFs. "
        "Neither source is independently verified as an official tender."
    )

    st.subheader("📋 Available Tender Opportunities")

    for tender in tenders:

        with st.expander(
            f'{tender.get("tender_id", "Unknown ID")} - '
            f'{tender.get("title", "Unknown Tender")}'
        ):

            st.write(
                "**Tender ID:**",
                tender.get("tender_id", "Not available")
            )

            st.write(
                "**Tender Title:**",
                tender.get("title", "Not available")
            )

            st.write(
                "**Category:**",
                tender.get("category", "Not specified")
            )

            if tender["tender_id"].startswith("UPL-"):

                st.info(
                    "Source Status: Uploaded PDF – Not Independently Verified"
                )

            else:

                st.warning(
                    "Source Status: Sample – Not Officially Verified"
                )

            st.caption(
                "Verify the original government tender notice "
                "before using this information for bidding."
            )

else:

    st.warning("No tenders available.")

# TENDER STATUS TRACKING

st.divider()
st.header("📌 Tender Status Tracking")

st.write(
    "Track the progress of each tender throughout "
    "the bidding process."
)

if tenders:

    selected_status_tender = st.selectbox(
        "Select Tender",
        tenders,
        format_func=lambda t: (
            f'{t["tender_id"]} - {t["title"]}'
        ),
        key="status_tracking_tender"
    )

    status_tender_id = selected_status_tender["tender_id"]

    status_options = [
        "New",
        "Under Review",
        "Eligible",
        "Bid Preparation",
        "Approved",
        "Submitted"
    ]

    current_status = get_tender_status(status_tender_id)

    selected_status = st.selectbox(
        "Update Tender Status",
        status_options,
        index=(
            status_options.index(current_status)
            if current_status in status_options else 0
        ),
        key=f"status_{status_tender_id}"
    )

    if st.button("Save Tender Status"):
        update_tender_status(
            status_tender_id,
            selected_status
        )

        st.success(
            f"Tender status updated to: {selected_status}"
        )

else:
    st.info("No tenders available for status tracking.")


# TENDER ACTIVITY HISTORY

if tenders:
    st.divider()
    st.subheader("📜 Tender Activity History")

    history = get_tender_history(status_tender_id)

    if history:
        for item in history:
            st.write(
                f"📌 **{item['status']}** — "
                f"{item['changed_at']}"
            )
    else:
        st.info("No activity history available for this tender.")


# TENDER STATUS DASHBOARD

st.divider()
st.header("📊 Tender Status Dashboard")

dashboard_statuses = [
    "New",
    "Under Review",
    "Eligible",
    "Bid Preparation",
    "Approved",
    "Submitted"
]

status_counts = {
    status: sum(
        1 for tender in tenders
        if get_tender_status(tender["tender_id"]) == status
    )
    for status in dashboard_statuses
}

for start in range(0, len(dashboard_statuses), 3):
    columns = st.columns(3)

    for index, status in enumerate(
        dashboard_statuses[start:start + 3]
    ):
        with columns[index]:
            st.metric(
                label=status,
                value=status_counts[status]
            )

# ELIGIBILITY RESULTS

st.divider()

st.header("🤖 AI Tender Eligibility Checker")

st.write(
    "Our Eligibility & Compliance Agent checks your "
    "business against tender requirements and identifies missing documents."
)

if not saved_profile:
    st.warning("Please save your business profile first.")

else:
    documents = get_documents()

    for tender in tenders:

        # Convert numeric experience into the format
        # expected by the Eligibility Agent.
        tender_for_agent = dict(tender)
        tender_for_agent["required_experience"] = (
            f'{tender.get("required_experience", 0)} years'
        )

        result = analyze_eligibility(
            tender_for_agent,
            saved_profile,
            documents
        )

        with st.expander(
            f'{tender["tender_id"]} - {tender["title"]} '
            f'| {result["status"]}'
        ):

            st.markdown("### 📊 Business Requirement Analysis")

            for check in result["checks"]:

                st.write(f'**{check["requirement"]}**')

                st.write(
                    f'Required: {check["required"]}'
                )

                st.write(
                    f'Your Business: {check["business"]}'
                )

                if check["status"] in [
                    "Meets requirement",
                    "Matching product found"
                ]:
                    st.success(check["status"])
                else:
                    st.warning(check["status"])

            st.markdown("### 📂 Document Compliance")

            if result["documents_complete"]:
                st.success("All required business documents are uploaded.")

            else:
                st.warning(
                    f'{len(result["missing_documents"])} '
                    'documents are still pending.'
                )

                for document in result["missing_documents"]:
                    st.write(f"❌ {document}")

            st.markdown("### 💡 Agent Recommendation")

            if result["status"] == "Eligible":

                st.success(
                    "Your business meets the basic financial, "
                    "experience and product requirements."
                )

                if result["missing_documents"]:
                    st.info(
                        "Upload the missing documents before "
                        "preparing the final bid."
                    )
                else:
                    st.success(
                        "Document checklist is complete. "
                        "Review the tender conditions before bidding."
                    )

            else:
                st.warning(
                    "One or more business requirements are not met "
                    "or could not be verified. Review the results "
                    "before proceeding."
                )

            st.info(
                "Human approval is required before any final bid decision."
            )


            # HUMAN-APPROVED STATUS UPDATE

            if result["status"] == "Eligible":

                st.write("### 📌 Update Tender Status")

                if st.button(
                    "Approve and Mark as Eligible",
                    key=f'approve_eligible_{tender["tender_id"]}'
                ):
                    update_tender_status(
                        tender["tender_id"],
                        "Eligible"
                    )

                    st.success(
                        "Tender status updated to Eligible!"
                    )

                    st.rerun()

st.divider()



# TENDER COMPARISON AGENT

st.divider()
st.header("🏆 AI Tender Comparison & Recommendations")

st.write(
    "Compare available tenders and discover which opportunities "
    "best match your business profile."
)

if saved_profile and tenders:

    if st.button("🔍 Compare All Tenders"):

        try:
            with st.spinner("AI is comparing available tenders..."):

                risk_results = {
                    tender["tender_id"]: (
                        get_risk_assessment(
                            tender["tender_id"]
                        ) or {}
                    )
                    for tender in tenders
                }

                comparison = compare_tenders(
                    saved_profile,
                    tenders,
                    risk_results
                )

            if "error" in comparison:

                st.error(comparison["error"])
                st.write(comparison.get("analysis", ""))

            else:

                st.subheader("📊 Ranked Tender Opportunities")

                for index, tender in enumerate(
                    comparison.get("ranked_tenders", []),
                    start=1
                ):

                    with st.expander(
                        f'#{index} - {tender.get("tender_name", "Unknown Tender")} '
                        f'| Match: {tender.get("match_score", 0)}/100',
                        expanded=(index == 1)
                    ):

                        st.metric(
                            "AI Match Score",
                            f'{tender.get("match_score", 0)}/100'
                        )

                        st.write(
                            "**Eligibility Status:**",
                            tender.get(
                                "eligibility_status",
                                "Not assessed"
                            )
                        )

                        st.divider()

                        st.markdown("#### 🛡️ Risk Assessment Status")

                        risk_status = tender.get(
                            "risk_assessment_status",
                            "Not Assessed"
                        )

                        if risk_status.startswith("High"):
                            st.error(f"Risk Level: {risk_status}")

                        elif risk_status == "Medium":
                            st.warning(f"Risk Level: {risk_status}")

                        elif risk_status == "Low":
                            st.success(f"Risk Level: {risk_status}")

                        else:
                            st.warning(
                                "Risk Assessment: Not Assessed"
                            )

                        st.markdown("#### 📋 Bid Readiness")

                        readiness = tender.get(
                            "bid_readiness_status",
                            "Not Available"
                        )

                        st.info(readiness)

                        if risk_status == "Not Assessed":
                            st.caption(
                                "Action required: Upload and analyse "
                                "the official tender PDF in the Tender "
                                "PDF Analyzer section."
                            )

                        st.divider()

                        st.markdown("#### ✅ Strengths")

                        for item in tender.get("strengths", []):
                            st.success(item)

                        st.markdown("#### ⚠️ Concerns")

                        for item in tender.get("concerns", []):
                            st.warning(item)

                        st.markdown("#### 💡 Recommendation")

                        st.info(
                            tender.get("recommendation", "")
                        )

                st.subheader("🎯 Overall AI Recommendation")

                st.success(
                    comparison.get(
                        "overall_recommendation",
                        "Manual review required."
                    )
                )

                st.caption(
                    "AI-generated comparison. Match scores do not "
                    "guarantee eligibility or technical compliance. "
                    "Verify all tender requirements before bidding."
                )

        except Exception as error:

            st.error("Tender Comparison Agent failed.")
            st.write(str(error))

else:

    st.warning(
        "Save your business profile and ensure tenders are available "
        "before comparing."
    )



# TENDER PDF ANALYZER

st.divider()
st.header("📄 Tender PDF Analyzer")

st.write(
    "Upload a tender PDF to extract and analyze "
    "important tender requirements."
)

uploaded_tender = st.file_uploader(
    "Upload Tender PDF",
    type=["pdf"],
    key="tender_pdf_upload"
)

if st.button("🔍 Analyze Tender PDF"):

    if uploaded_tender is not None:

        try:
            pdf_document = pymupdf.open(
                stream=uploaded_tender.getvalue(),
                filetype="pdf"
            )

            extracted_text = ""

            for page_number, page in enumerate(pdf_document):
                extracted_text += (
                    f"\n--- Page {page_number + 1} ---\n"
                )
                extracted_text += page.get_text()

            total_pages = len(pdf_document)
            pdf_document.close()

            st.success("Tender PDF processed successfully!")
            st.write("Total Pages:", total_pages)

            if extracted_text.strip():

                st.subheader("📄 Extracted PDF Text")

                st.text_area(
                    "Tender Content",
                    value=extracted_text,
                    height=300
                )

                # TENDER ANALYST AGENT

                st.divider()
                st.subheader("🤖 Tender Analyst Agent")

                with st.spinner(
                    "Python is extracting details and Gemini is analysing the tender..."
                ):
                    tender_analysis = analyze_tender(extracted_text)

                # SAVE EXTRACTED TENDER TO SQLITE

                uploaded_tender_id = (
                    "UPL-" + uuid.uuid4().hex[:8].upper()
                )

                extracted_title = tender_analysis.get(
                    "title", "Not found"
                )

                if (
                    extracted_title == "Not found"
                    or not extracted_title.strip()
                ):
                    extracted_title = uploaded_tender.name.rsplit(".", 1)[0]

                new_tender = {
                    "tender_id": uploaded_tender_id,
                    "title": extracted_title,
                    "category": ", ".join(
                        tender_analysis.get("technical_keywords", [])
                    ) or "Not specified",
                    "department": tender_analysis.get("department"),
                    "location": tender_analysis.get("location"),
                    "estimated_value": parse_amount(
                        tender_analysis.get("estimated_value")
                    ),
                    "deadline": tender_analysis.get("deadline"),
                    "required_turnover": parse_amount(
                        tender_analysis.get("required_turnover")
                    ),
                    "required_experience": parse_years(
                        tender_analysis.get("required_experience")
                    ),
                    "description": extracted_text[:2000]
                }

                current_tender_id = None

                try:
                    duplicate = find_duplicate_tender(new_tender)

                    if duplicate:
                        current_tender_id = duplicate["tender_id"]
                        st.session_state["uploaded_tender_id"] = current_tender_id

                        st.warning(
                            f"This tender already exists! "
                            f"Existing Tender ID: {current_tender_id}"
                        )

                    else:
                        save_uploaded_tender(new_tender)
                        current_tender_id = uploaded_tender_id
                        st.session_state["uploaded_tender_id"] = current_tender_id

                        st.success(
                            f"Tender saved successfully! ID: {current_tender_id}"
                        )

                except Exception as error:
                    st.error(f"Could not save tender: {error}")

                # PYTHON EXTRACTION RESULTS

                st.markdown("### 📋 Extracted Tender Requirements")

                col1, col2 = st.columns(2)

                with col1:
                    st.write("**Tender Title:**", tender_analysis["title"])
                    st.write("**Department:**", tender_analysis["department"])
                    st.write("**Location:**", tender_analysis["location"])
                    st.write("**Submission Deadline:**", tender_analysis["deadline"])

                with col2:
                    st.write("**Estimated Value:**", tender_analysis["estimated_value"])
                    st.write("**Required Turnover:**", tender_analysis["required_turnover"])
                    st.write("**Required Experience:**", tender_analysis["required_experience"])

                st.markdown("### ⚡ Technical Keywords")

                keywords = tender_analysis["technical_keywords"]

                if keywords:
                    st.write(", ".join(keywords))
                else:
                    st.info("No technical keywords found.")

                # GEMINI AI ANALYSIS

                st.divider()
                st.markdown("### 🧠 Gemini AI Tender Analysis")

                if tender_analysis.get("ai_status") == "Success":

                    st.success("Gemini AI analysis completed successfully!")

                    ai = tender_analysis.get("ai_analysis") or {}

                    st.markdown("#### 📝 Tender Summary")
                    st.write(
                        ai.get("tender_summary", "Not available")
                    )

                    sections = [
                        ("Eligibility Requirements", "eligibility_requirements"),
                        ("Technical Specifications", "technical_specifications"),
                        ("Required Documents", "required_documents"),
                        ("Important Conditions", "important_conditions"),
                        ("Potential Risks", "risks")
                    ]

                    for heading, key in sections:
                        st.markdown(f"#### {heading}")

                        items = ai.get(key, [])

                        if isinstance(items, list) and items:
                            for item in items:
                                st.write("•", item)
                        else:
                            st.info("No information identified.")

                    st.markdown("#### 💡 AI Recommendation")
                    st.info(
                        ai.get("recommendation", "No recommendation available.")
                    )

                    if ai.get("note"):
                        st.warning(ai["note"])

                    if ai.get("analysis_text"):
                        st.text(ai["analysis_text"])

                else:
                    st.warning(
                        "Gemini AI analysis is temporarily unavailable."
                    )

                    st.write(
                        tender_analysis.get(
                            "ai_error",
                            "Unknown error"
                        )
                    )

                    st.info(
                        "Python-based tender extraction is still available."
                    )

                st.success(
                    "Tender Analyst Agent completed its analysis!"
                )

                # TENDER RISK ANALYSIS AGENT

                st.divider()
                st.subheader("⚠️ Tender Risk Analysis Agent")

                try:
                    with st.spinner(
                        "Gemini is analysing tender risks..."
                    ):
                        risk_analysis = analyze_tender_risks(
                            extracted_text
                        )

                    if "error" in risk_analysis:
                        st.error(risk_analysis["error"])
                        st.write(
                            risk_analysis.get("analysis", "")
                        )

                    else:
                        risk_level = str(
                            risk_analysis.get(
                                "overall_risk", "Not assessed"
                            )
                        )

                        # SAVE RISK RESULT PERMANENTLY

                        if (
    current_tender_id
    and current_tender_id in [
        tender["tender_id"]
        for tender in get_tenders()
    ]
):
                            text_lower = extracted_text.lower()

                            fictional_terms = [
                                "fictional",
                                "sample tender",
                                "demo tender",
                                "for testing purposes",
                                "not an official tender",
                                "not an actual tender"
                            ]

                            is_fictional = any(
                                term in text_lower
                                for term in fictional_terms
                            )

                            risk_data = {
                                **risk_analysis,
                                "is_fictional": is_fictional
                            }

                            save_risk_assessment(
                                current_tender_id,
                                risk_data
                            )

                            risk_results = st.session_state.get(
                                "tender_risk_results", {}
                            )

                            risk_results[current_tender_id] = risk_data

                            st.session_state[
                                "tender_risk_results"
                            ] = risk_results

                            st.success(
                                f"Risk assessment saved permanently "
                                f"for {current_tender_id}."
                            )

                        # DISPLAY RISK RESULTS

                        st.markdown("### Overall Risk Level")

                        if risk_level.lower() == "high":
                            st.error(f"🔴 {risk_level} Risk")
                        elif risk_level.lower() == "medium":
                            st.warning(f"🟠 {risk_level} Risk")
                        elif risk_level.lower() == "low":
                            st.success(f"🟢 {risk_level} Risk")
                        else:
                            st.info(f"Risk status: {risk_level}")

                        risk_sections = [
                            ("Financial Risks", "financial_risks"),
                            ("Eligibility Risks", "eligibility_risks"),
                            ("Technical Risks", "technical_risks"),
                            ("Document Risks", "document_risks"),
                            ("Deadline Risks", "deadline_risks"),
                            ("Unclear Conditions", "unclear_conditions")
                        ]

                        for heading, key in risk_sections:
                            st.markdown(f"#### {heading}")

                            items = risk_analysis.get(key, [])

                            if items:
                                for item in items:
                                    st.warning(item)
                            else:
                                st.info("No specific items identified.")

                        st.markdown("### 💡 Risk Agent Recommendation")

                        st.info(
                            risk_analysis.get(
                                "recommendation",
                                "Manual verification required."
                            )
                        )

                        st.caption(
                            "AI-generated risk assessment. Verify "
                            "all findings against the official tender."
                        )

                except Exception as error:
                    st.error("Risk Analysis Agent failed.")
                    st.write(str(error))

            else:
                st.warning(
                    "No readable text found in this PDF. "
                    "It may be a scanned document."
                )

        except Exception as error:
            st.error("Unable to analyze this PDF.")
            st.write(str(error))

    else:
        st.warning("Please upload a tender PDF first.")



# DOCUMENT INTELLIGENCE

st.divider()
st.header("📂 Document Intelligence")

st.write(
    "Upload and manage your business documents for tender applications."
)

required_documents = [
    "GST Certificate",
    "PAN Card",
    "Business Registration",
    "Turnover Certificate",
    "Past Work Experience",
    "Technical Certificates"
]

uploaded_documents = get_documents()

uploaded_names = [
    document["document_name"]
    for document in uploaded_documents
]

pending_count = sum(
    1 for name in required_documents
    if name not in uploaded_names
)

st.metric("Pending Documents", pending_count)

st.subheader("Upload Business Document")

selected_document = st.selectbox(
    "Select Document Type",
    required_documents
)

uploaded_file = st.file_uploader(
    "Upload PDF document",
    type=["pdf"],
    key="business_document_upload"
)


if st.button("Save Document"):

    if uploaded_file is not None:

        try:
            pdf_document = pymupdf.open(
                stream=uploaded_file.getvalue(),
                filetype="pdf"
            )

            page_count = len(pdf_document)
            extracted_text = ""

            for page in pdf_document:
                extracted_text += page.get_text()

            pdf_document.close()

            if page_count == 0:
                st.error("This PDF has no pages.")

            else:
                save_document(
                    selected_document,
                    uploaded_file.name,
                    uploaded_file.getvalue()
                )

                st.success(
                    selected_document + " uploaded successfully!"
                )

                st.write("PDF pages:", page_count)

                if extracted_text.strip():
                    st.success(
                        "Readable text detected in the PDF."
                    )
                else:
                    st.warning(
                        "No readable text detected. "
                        "This may be a scanned document. "
                        "Manual review is required."
                    )

        except Exception as error:
            st.error("Invalid or unreadable PDF.")
            st.write(str(error))

    else:
        st.error("Please select a PDF file first.")

    
st.subheader("Document Checklist")

uploaded_documents = get_documents()
uploaded_names = [
    document["document_name"]
    for document in uploaded_documents
]

for document_name in required_documents:

    if document_name in uploaded_names:
        st.success(document_name + " - Uploaded")
    else:
        st.warning(document_name + " - Pending")







# BID PREPARATION AGENT

# BID PREPARATION AGENT

st.divider()
st.header("📝 AI Bid Preparation Agent")

st.write(
    "Prepare technical bid drafts and commercial bid checklists "
    "using your saved business information."
)

if not saved_profile:
    st.warning("Please save your business profile first.")

elif not tenders:
    st.warning("No tenders available.")

else:
    selected_tender = st.selectbox(
        "Select a tender for bid preparation",
        tenders,
        format_func=lambda t: (
            f'{t["tender_id"]} - {t["title"]}'
        ),
        key="selected_bid_tender"
    )

    tender_id = selected_tender["tender_id"]

    # CHECK TENDER RISK BEFORE BID PREPARATION

    selected_risk = get_risk_assessment(tender_id) or {}

    risk_level = str(
        selected_risk.get("overall_risk", "")
    ).lower()

    is_fictional = selected_risk.get(
        "is_fictional", False
    )

    # Block if risk assessment is missing,
    # fictional, High Risk or Medium Risk.

    bid_blocked = (
        not selected_risk
        or is_fictional
        or risk_level in ["high", "medium"]
    )

    if bid_blocked:

        st.error("🚫 BID PREPARATION BLOCKED")

        if not selected_risk:
            st.warning(
                "Risk assessment is missing. Analyze and verify "
                "the official tender PDF before preparing a bid."
            )

        elif is_fictional:
            st.warning(
                "This is a fictional or test tender. "
                "Real bid preparation is not permitted."
            )

        else:
            st.warning(
                f"This tender has {risk_level.upper()} risk. "
                "Further verification is required before proceeding."
            )

        st.info(
            selected_risk.get(
                "recommendation",
                "Complete and verify the tender risk assessment first."
            )
        )

        if st.session_state.get("bid_tender_id") == tender_id:
            st.session_state.pop("bid_result", None)
            st.session_state.pop("bid_tender_id", None)

        save_bid_approval(tender_id, False)
        st.session_state.pop(f"approval_{tender_id}", None)

    else:

        if st.button("Generate Bid Draft", type="primary"):

            documents = get_documents()

            eligibility_result = analyze_eligibility(
                selected_tender,
                saved_profile,
                documents
            )

            bid_result = prepare_bid_draft(
                selected_tender,
                saved_profile,
                documents
            )

            bid_result["eligibility"] = eligibility_result

            st.session_state["bid_result"] = bid_result
            st.session_state["bid_tender_id"] = tender_id

        # DISPLAY GENERATED BID

        if (
            "bid_result" in st.session_state
            and st.session_state.get("bid_tender_id")
            == tender_id
        ):

            bid_result = st.session_state["bid_result"]

            st.success("Bid draft prepared successfully!")

            st.subheader("🔍 Tender Eligibility Assessment")

            eligibility = bid_result["eligibility"]

            if eligibility["status"] == "Eligible":
                st.success(
                    "Business meets the basic tender requirements."
                )
            else:
                st.warning(
                    "Business eligibility needs review."
                )

            for check in eligibility["checks"]:
                st.write(
                    f'**{check["requirement"]}:** {check["status"]}'
                )

            if eligibility["missing_documents"]:
                st.warning(
                    "Missing documents: "
                    + ", ".join(eligibility["missing_documents"])
                )
            else:
                st.success("All required documents uploaded.")

            st.divider()
            st.subheader("📄 Technical Proposal Draft")

            st.text_area(
                "Technical Bid",
                value=bid_result.get("technical_proposal", ""),
                height=250
            )

            st.subheader("📂 Missing Documents")

            if bid_result.get("missing_documents"):
                for document in bid_result["missing_documents"]:
                    st.warning(document)
            else:
                st.success("All required documents uploaded.")

            st.subheader("💰 Commercial Bid Checklist")

            checklist_items = bid_result.get(
                "commercial_checklist", []
            )

            completed_items = 0

            for index, item in enumerate(checklist_items):

                saved_status = get_checklist_item(
                    tender_id, index
                )

                checked = st.checkbox(
                    item,
                    value=saved_status,
                    key=f"commercial_{tender_id}_{index}"
                )

                save_checklist_item(
                    tender_id,
                    index,
                    item,
                    checked
                )

                if checked:
                    completed_items += 1

            total_items = len(checklist_items)

            if total_items > 0:

                completion = completed_items / total_items

                st.progress(completion)

                st.write(
                    f"Completed: {completed_items}/{total_items} "
                    f"tasks ({completion * 100:.0f}%)"
                )

                if completed_items == total_items:
                    st.success("Commercial checklist completed!")
                else:
                    st.info(
                        "Complete the remaining tasks before final bid review."
                    )

            st.divider()
            st.subheader("👤 Human Approval")

            approval = st.checkbox(
                "I have reviewed this draft and approve it "
                "for the next preparation stage.",
                value=get_bid_approval(tender_id),
                key=f"approval_{tender_id}"
            )

            save_bid_approval(tender_id, approval)

            if approval:
                st.success("Human approval recorded.")
            else:
                st.info("Human approval is pending.")

            if approval:
                if st.button(
                    "Move Tender to Bid Preparation",
                    key=f"move_to_bid_prep_{tender_id}"
                ):
                    update_tender_status(
                        tender_id,
                        "Bid Preparation"
                    )

                    st.success(
                        "Tender status updated to Bid Preparation!"
                    )

                    st.rerun()
