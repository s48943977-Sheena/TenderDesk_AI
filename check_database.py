from database.db import get_business_profile, get_tenders

print("BUSINESS PROFILE:")
print(get_business_profile())

print("\nTENDER DETAILS:")
for tender in get_tenders():
    print(
        tender["tender_id"],
        "Required turnover:",
        tender["required_turnover"]
    )