"""Create the fictional sample data for Day 65 STAGE (Contoso Renewables).

Everything here is invented: company, people, numbers, URLs.
Run: python scripts/make_data.py
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA = ROOT / "data"

SP = "https://contoso.sharepoint.com/sites"
CF = "https://contoso-renewables.atlassian.net/wiki/spaces"

knowledge = {
    "q3-operations-review.md": f"""# Q3 operations review (Contoso Renewables)
Source: {SP}/Operations/Shared Documents/q3-operations-review.docx
Audience: all staff. Sensitivity: General.

- Installed capacity grew from 410 MW to 446 MW in Q3.
- Average site availability was 97.2 percent, up from 96.1 percent in Q2.
- Two new maintenance hubs opened, in Northfield and Lakeside.
- The biggest cause of downtime was inverter faults, 41 percent of unplanned outages.
- Field teams closed 1,284 work orders; median time to close fell from 3.4 to 2.6 days.
""",
    "product-roadmap-2027.md": f"""# Product roadmap 2027 (Contoso Renewables)
Source: {SP}/Strategy/Shared Documents/product-roadmap-2027.docx
Audience: leadership only. Sensitivity: Confidential.

- H1: launch SolarCare Plus, a predictive maintenance service for commercial rooftops.
- H1: pilot battery storage at three sites (Northfield, Lakeside, Westbrook).
- H2: self-service portal for commercial customers with live yield data.
- Investment ask for 2027: kept in the finance model, not in this document.
""",
    "case-study-fabrikam-foods.md": f"""# Case study: Fabrikam Foods rooftop programme
Source: {SP}/Sales/Shared Documents/case-study-fabrikam-foods.docx
Audience: customer-facing. Sensitivity: Public.

- 12 distribution centres, 9.8 MW of rooftop solar installed over 14 months.
- Fabrikam Foods cut grid electricity use by 31 percent in the first year.
- Contoso handled permits, installation and monitoring end to end.
- Quote from the (fictional) facilities lead: "We stopped thinking about energy and went back to thinking about food."
""",
    "brand-guidelines.md": f"""# Brand guidelines (Contoso Renewables)
Source: {SP}/Marketing/Shared Documents/brand-guidelines.docx
Audience: all staff. Sensitivity: General.

- Fonts: Segoe UI Semibold for titles, Segoe UI for body text.
- Colours: Deep Teal #0F766E (primary), Sun Amber #F59E0B (accent), Slate #1F2937 (text), White background.
- Maximum six bullets per slide, maximum 12 words per bullet.
- Every deck ends with a Sources slide. External sources are marked "External".
- Never use stock photos of people without a licence record in the Image Library.
""",
}

confluence = {
    "inverter-fault-playbook.md": f"""# Inverter fault playbook (Confluence, space OPS)
Source: {CF}/OPS/pages/40101/Inverter+fault+playbook
Space permissions: Operations, Field Engineering.

- Step 1: check the remote monitoring alert and the last 24 hours of yield.
- Step 2: reset remotely once. If the fault returns within 4 hours, dispatch a technician.
- Step 3: replace the inverter if it has failed three times in 90 days.
- Spare inverters are held at both new maintenance hubs.
""",
    "customer-onboarding.md": f"""# Commercial customer onboarding (Confluence, space SALES)
Source: {CF}/SALES/pages/40210/Commercial+customer+onboarding
Space permissions: Sales, Customer Success.

- Kick-off within 5 working days of signature.
- Site survey, then permit pack, then installation plan.
- Customer gets a monitoring login on handover day.
""",
}

for name, text in knowledge.items():
    (DATA / "knowledge" / name).write_text(text)
for name, text in confluence.items():
    (DATA / "confluence" / name).write_text(text)

brand = {
    "company": "Contoso Renewables",
    "fonts": {"title": "Segoe UI Semibold", "body": "Segoe UI"},
    "colours": {"primary": "0F766E", "accent": "F59E0B", "text": "1F2937", "background": "FFFFFF"},
    "max_bullets": 6,
    "max_words_per_bullet": 12,
    "allowed_internal_domains": ["contoso.sharepoint.com", "contoso-renewables.atlassian.net"],
    "blocked_external_domains": ["example-content-farm.test"],
    "templates": {
        "standard": {"title_band": "primary", "accent_bar": "accent", "use": "General updates"},
        "board": {"title_band": "text", "accent_bar": "primary", "use": "Leadership and board packs"},
        "sales": {"title_band": "accent", "accent_bar": "primary", "use": "Customer-facing pitches"},
        "training": {"title_band": "primary", "accent_bar": "text", "use": "Training and onboarding"},
    },
}
(DATA / "brand_rules.json").write_text(json.dumps(brand, indent=2))

# What the agent produces after the user approves the outline (the contract with the deck builder).
plan = {
    "title": "Operations update: Q3 and what comes next",
    "subtitle": "Prepared with STAGE for the all-hands meeting",
    "template": "standard",
    "requested_by": "megan.bowen@contoso.example",
    "slides": [
        {
            "title": "Q3 at a glance",
            "bullets": [
                "Installed capacity grew from 410 to 446 MW",
                "Site availability up to 97.2 percent",
                "Two new maintenance hubs: Northfield and Lakeside",
            ],
            "image_prompt": "Simple flat illustration of solar panels and a wind turbine, teal and amber",
            "sources": [{"title": "Q3 operations review", "url": f"{SP}/Operations/Shared Documents/q3-operations-review.docx"}],
        },
        {
            "title": "Where downtime comes from",
            "bullets": [
                "Inverter faults caused 41 percent of unplanned outages",
                "Reset remotely once, then dispatch if it returns",
                "Replace after three failures in 90 days",
            ],
            "sources": [
                {"title": "Q3 operations review", "url": f"{SP}/Operations/Shared Documents/q3-operations-review.docx"},
                {"title": "Inverter fault playbook", "url": f"{CF}/OPS/pages/40101/Inverter+fault+playbook"},
            ],
        },
        {
            "title": "Faster field work",
            "bullets": [
                "1,284 work orders closed in the quarter",
                "Median time to close fell from 3.4 to 2.6 days",
                "Spare inverters now held at both new hubs",
            ],
            "sources": [
                {"title": "Q3 operations review", "url": f"{SP}/Operations/Shared Documents/q3-operations-review.docx"},
                {"title": "Inverter fault playbook", "url": f"{CF}/OPS/pages/40101/Inverter+fault+playbook"},
            ],
        },
        {
            "title": "Industry context",
            "bullets": [
                "Commercial rooftop solar keeps growing across our regions",
                "Predictive maintenance is becoming a buying criterion",
            ],
            "sources": [{"title": "Public industry outlook (web)", "url": "https://www.example-energy-news.test/outlook"}],
        },
        {
            "title": "What we said to Fabrikam Foods",
            "bullets": [
                "We stopped thinking about energy and went back to thinking about food",
                "Grid electricity use down 31 percent in year one",
            ],
            "sources": [{"title": "Case study: Fabrikam Foods", "url": f"{SP}/Sales/Shared Documents/case-study-fabrikam-foods.docx"}],
        },
    ],
}
(DATA / "slide_plan_sample.json").write_text(json.dumps(plan, indent=2))
print("sample data written to", DATA)
