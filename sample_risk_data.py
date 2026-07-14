"""
Sample enterprise risk register — illustrative data modeled on the kinds of
risks a Business Risk Consulting engagement would actually track (process,
compliance, financial controls, vendor/third-party, IT). Not tied to any
real company; built to demonstrate the engine's logic on realistic inputs.

Probability and Impact are rated 1-5 (Very Low to Very High / Critical).
Risk Score = Probability x Impact, scaled to 0-100.
"""

SAMPLE_RISKS = [
    {"id": "R-01", "description": "Vendor invoice reconciliation delays leading to duplicate payments", "category": "Financial", "probability": 4, "impact": 5, "status": "In Progress", "response": "Mitigate", "owner": "Consultant", "impact_category": "Cost"},
    {"id": "R-02", "description": "Segregation-of-duties gap in procurement approval workflow", "category": "Compliance", "probability": 4, "impact": 5, "status": "Not Started", "response": "Mitigate", "owner": "Client", "impact_category": "Quality"},
    {"id": "R-03", "description": "Third-party vendor data access exceeding contractual scope", "category": "Vendor", "probability": 3, "impact": 5, "status": "In Progress", "response": "Transfer", "owner": "Contractor", "impact_category": "Scope"},
    {"id": "R-04", "description": "Manual GST/VAT reconciliation errors in monthly close", "category": "Compliance", "probability": 4, "impact": 4, "status": "In Progress", "response": "Mitigate", "owner": "Consultant", "impact_category": "Cost"},
    {"id": "R-05", "description": "Legacy ERP system lacking automated audit trail", "category": "IT", "probability": 3, "impact": 4, "status": "Not Started", "response": "Mitigate", "owner": "Client", "impact_category": "Quality"},
    {"id": "R-06", "description": "Key-person dependency in financial reporting process", "category": "Operational", "probability": 3, "impact": 4, "status": "Not Started", "response": "Mitigate", "owner": "Client", "impact_category": "Time"},
    {"id": "R-07", "description": "Inconsistent revenue recognition across business units", "category": "Financial", "probability": 3, "impact": 4, "status": "In Progress", "response": "Mitigate", "owner": "Consultant", "impact_category": "Quality"},
    {"id": "R-08", "description": "Expense report approval bypassing delegation-of-authority matrix", "category": "Compliance", "probability": 3, "impact": 3, "status": "Closed", "response": "Mitigate", "owner": "Client", "impact_category": "Cost"},
    {"id": "R-09", "description": "Delayed vendor onboarding due diligence checks", "category": "Vendor", "probability": 3, "impact": 3, "status": "In Progress", "response": "Accept", "owner": "Contractor", "impact_category": "Time"},
    {"id": "R-10", "description": "Data privacy exposure in customer transaction records", "category": "IT", "probability": 2, "impact": 5, "status": "Not Started", "response": "Mitigate", "owner": "Client", "impact_category": "Scope"},
    {"id": "R-11", "description": "Inventory count discrepancies at regional warehouses", "category": "Operational", "probability": 3, "impact": 3, "status": "In Progress", "response": "Mitigate", "owner": "Others", "impact_category": "Cost"},
    {"id": "R-12", "description": "Contractor invoice rate mismatches with signed SOW", "category": "Vendor", "probability": 3, "impact": 3, "status": "Closed", "response": "Mitigate", "owner": "Contractor", "impact_category": "Cost"},
    {"id": "R-13", "description": "Change management process lacking rollback documentation", "category": "IT", "probability": 2, "impact": 4, "status": "Not Started", "response": "Mitigate", "owner": "Client", "impact_category": "Quality"},
    {"id": "R-14", "description": "Regulatory filing deadlines tracked via informal spreadsheet", "category": "Compliance", "probability": 3, "impact": 3, "status": "In Progress", "response": "Mitigate", "owner": "Consultant", "impact_category": "Time"},
    {"id": "R-15", "description": "Cross-department expense allocation methodology inconsistent", "category": "Financial", "probability": 2, "impact": 3, "status": "Closed", "response": "Accept", "owner": "Client", "impact_category": "Quality"},
    {"id": "R-16", "description": "Physical access controls at secondary office not reviewed annually", "category": "Operational", "probability": 2, "impact": 3, "status": "In Progress", "response": "Mitigate", "owner": "Others", "impact_category": "Scope"},
    {"id": "R-17", "description": "Backup vendor not identified for single-source critical supplier", "category": "Vendor", "probability": 2, "impact": 4, "status": "Not Started", "response": "Avoid", "owner": "Contractor", "impact_category": "Time"},
    {"id": "R-18", "description": "Password policy non-compliance flagged in prior IT audit", "category": "IT", "probability": 2, "impact": 2, "status": "Closed", "response": "Mitigate", "owner": "Client", "impact_category": "Quality"},
]

PROB_LABELS = {1: "Very Low", 2: "Low", 3: "Medium", 4: "High", 5: "Very High"}
IMPACT_LABELS = {1: "Very Low", 2: "Minor", 3: "Moderate", 4: "Major", 5: "Critical"}
