"""Create the fictional sample data for Day 44 ANCHOR.

Fictional client: Fabrikam Outdoor Play (a playground design and build firm, ~120 staff).
Everything here is invented. No real tenant IDs, subscriptions or people.
"""
import csv, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)

# id, level, area, control, target, how_to_check, severity
CHECKS = [
    ("T01", "Tenant", "Align", "Copilot Studio authors limited to a security group", "group:sg-copilot-authors", "PPAC > Settings > Copilot Studio authors", "High"),
    ("T02", "Tenant", "Control", "Tenant-wide data policy covers all environments", "true", "PPAC > Security > Data and privacy > Data policy", "High"),
    ("T03", "Tenant", "Control", "Publishing agents with generative AI allowed only where needed", "restricted", "PPAC > Copilot > Settings", "Medium"),
    ("T04", "Tenant", "Align", "Self-service trials for Copilot Studio", "blocked", "Entra ID / M365 admin: self-service sign-up", "Medium"),
    ("E01", "Environment", "Align", "Separate Dev, Test and Prod environments exist", "3", "PPAC > Manage > Environments", "High"),
    ("E02", "Environment", "Align", "Prod is Production type, Dev/Test are Sandbox", "true", "PPAC > Environments > Type", "Medium"),
    ("E03", "Environment", "Control", "Test and Prod are Managed Environments", "true", "PPAC > Environment > Managed Environments", "High"),
    ("E04", "Environment", "Control", "Each environment restricted to an Entra security group", "true", "PPAC > Environment > Edit > Security group", "High"),
    ("E05", "Environment", "Control", "Environments grouped with rules (environment group)", "true", "PPAC > Manage > Environment groups", "Medium"),
    ("E06", "Environment", "Network", "Prod linked to a subnet-injection enterprise policy (VNet)", "true", "PPAC > Environment > Policies or Get-EnvironmentEnterprisePolicy", "High"),
    ("E07", "Environment", "Network", "Delegated subnets in the paired regions of the environment geography", "australiaeast+australiasoutheast", "Azure portal > VNet > Subnets > Delegated to", "High"),
    ("E08", "Environment", "Network", "Delegated subnet size per Learn guidance", ">=/27 prod", "scripts/subnet_size.py", "Medium"),
    ("E09", "Environment", "Network", "Outbound internet from delegated subnet goes through NAT Gateway / firewall", "true", "Azure portal > Subnet > NAT gateway / route table", "Medium"),
    ("E10", "Environment", "Control", "Prod billing policy linked to the right Azure subscription", "sub-fab-platform-prod", "PPAC > Licensing > Billing policies", "Medium"),
    ("E11", "Environment", "Control", "Cross-geo data movement for generative AI matches policy", "allowed-documented", "PPAC > Environment > Generative AI features", "Medium"),
    ("E12", "Environment", "Control", "Knowledge sources limited (no public websites in Prod)", "sharepoint,dataverse,files", "Data policy > Copilot Studio knowledge connectors", "Medium"),
    ("A01", "Agent", "Harden", "Agent authentication = Authenticate with Microsoft (or manual Entra)", "entra", "Copilot Studio > Settings > Security > Authentication", "High"),
    ("A02", "Agent", "Harden", "Web channel secure access on (secret / token)", "true", "Copilot Studio > Settings > Security > Web channel security", "High"),
    ("A03", "Agent", "Harden", "Secrets come from Key Vault via environment variables", "true", "Solution > Environment variables (secret type)", "High"),
    ("A04", "Agent", "Observe", "Application Insights connection string set per environment", "true", "Copilot Studio > Settings > Advanced > Application Insights", "Medium"),
    ("A05", "Agent", "Observe", "Log sensitive activity properties OFF in Prod", "false", "Copilot Studio > Settings > Advanced > Application Insights", "Medium"),
    ("A06", "Agent", "Harden", "Sharing agents with embedded maker credentials blocked (preview setting)", "blocked", "PPAC > Security > Threat detection", "Medium"),
    ("A07", "Agent", "Record", "Agents live in a custom solution with a custom publisher", "true", "Copilot Studio > Solutions", "Medium"),
    ("A08", "Agent", "Record", "Deployment through pipelines, managed solutions only in Test/Prod", "true", "Power Platform Pipelines / Azure DevOps", "Medium"),
]

with open(DATA / "readiness_checks.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["id", "level", "area", "control", "target", "how_to_check", "severity"])
    w.writerows(CHECKS)

# Current state found during the (fictional) review of Fabrikam's tenant.
CURRENT = {
    "T01": "everyone", "T02": "true", "T03": "allowed", "T04": "allowed",
    "E01": "2", "E02": "false", "E03": "false", "E04": "false", "E05": "false",
    "E06": "false", "E07": "australiaeast", "E08": "none", "E09": "false",
    "E10": "sub-fab-sandbox", "E11": "allowed-documented", "E12": "sharepoint,dataverse,files,public-websites",
    "A01": "none", "A02": "false", "A03": "false", "A04": "false", "A05": "false",
    "A06": "allowed", "A07": "false", "A08": "false",
}
(DATA / "fabrikam_current_state.json").write_text(json.dumps(CURRENT, indent=2))

PLAN = {
    "client": "Fabrikam Outdoor Play (fictional)",
    "geography": "Australia",
    "azure_regions": ["australiaeast", "australiasoutheast"],
    "environments": [
        {"name": "FAB-Agents-Dev", "type": "Sandbox", "managed": True, "security_group": "sg-pp-agents-dev",
         "enterprise_policy": "ep-fab-nonprod", "billing_policy": "bp-fab-nonprod", "data_policy": "dp-agents-dev"},
        {"name": "FAB-Agents-Test", "type": "Sandbox", "managed": True, "security_group": "sg-pp-agents-test",
         "enterprise_policy": "ep-fab-nonprod", "billing_policy": "bp-fab-nonprod", "data_policy": "dp-agents-prod"},
        {"name": "FAB-Agents-Prod", "type": "Production", "managed": True, "security_group": "sg-pp-agents-prod",
         "enterprise_policy": "ep-fab-prod", "billing_policy": "bp-fab-prod", "data_policy": "dp-agents-prod"},
    ],
    "environment_group": {"name": "eg-fab-agents", "rules": [
        "Generative AI settings", "Cost controls - Draw from tenant credit pool",
        "Accessing transcripts from conversations in Copilot Studio agents", "Back-up retention"]},
    "azure": {
        "resource_group": "rg-fab-powerplatform",
        "vnets": [
            {"name": "vnet-fab-pp-aue", "region": "australiaeast", "subnet": "snet-pp-delegated", "cidr": "10.40.8.0/26"},
            {"name": "vnet-fab-pp-ause", "region": "australiasoutheast", "subnet": "snet-pp-delegated", "cidr": "10.41.8.0/26"},
        ],
        "key_vault": "kv-fab-agents-prod",
        "app_insights": ["appi-fab-agents-nonprod", "appi-fab-agents-prod"],
        "private_endpoints": ["Key Vault", "Azure SQL (job costing)", "Azure Monitor private link scope"],
    },
}
(DATA / "environment_plan.json").write_text(json.dumps(PLAN, indent=2))

POLICY = {
    "name": "dp-agents-prod",
    "scope": "FAB-Agents-Test, FAB-Agents-Prod",
    "business": ["Microsoft Dataverse", "SharePoint", "Office 365 Outlook", "Microsoft Teams",
                 "Azure Key Vault", "SQL Server", "Knowledge source with SharePoint and OneDrive",
                 "Knowledge source with documents", "Application Insights in Copilot Studio"],
    "blocked": ["Chat without Microsoft Entra ID authentication in Copilot Studio",
                "Knowledge source with public websites and data", "Skills with Copilot Studio",
                "HTTP (unscoped)", "Facebook channel", "Direct Line channels (unless secured)"],
    "non_business": ["everything else, by default"],
    "note": "Connector names follow the Copilot Studio entries shown in the data policy editor; check exact names in your tenant.",
}
(DATA / "data_policy.json").write_text(json.dumps(POLICY, indent=2))
print("sample data written to", DATA)
