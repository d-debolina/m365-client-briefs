# ANCHOR setup runbook (order matters)

Fictional client: Fabrikam Outdoor Play. Checked against Microsoft Learn on 5 Dec 2026.

## 0. Review first (read-only)
1. Export environments, data policies and Copilot Studio settings from the Power Platform admin center (PPAC).
2. In Azure, list the subscription, resource groups, VNets, Key Vaults and Application Insights resources the agents will use.
3. Fill in `data/fabrikam_current_state.json` and run `python scripts/anchor_gap_check.py`.

## 1. Align: identity and environments
1. Create Entra security groups: `sg-copilot-authors`, `sg-pp-agents-dev`, `sg-pp-agents-test`, `sg-pp-agents-prod`.
2. PPAC > Settings > Copilot Studio authors → `sg-copilot-authors`.
3. Create Dev and Test as **Sandbox**, Prod as **Production**, each with Dataverse, each restricted to its group.
4. Turn on **Managed Environments** for all three (needed for VNet support, environment groups and customer-managed keys).
5. Create environment group `eg-fab-agents` and add the rules listed in `data/environment_plan.json`.

## 2. Network: VNet support (subnet delegation)
1. Check the environment region with `Get-EnvironmentRegion` (subnet diagnostics module). Australia → **australiaeast + australiasoutheast**.
2. Register resource providers `Microsoft.Network` and `Microsoft.PowerPlatform` in the subscription.
3. One VNet per paired region, one delegated subnet each (same size), delegated to `Microsoft.PowerPlatform/enterprisePolicies`.
   Size with `python scripts/subnet_size.py 1 2`. You can't resize after delegation without Microsoft Support.
4. `Install-Module Microsoft.PowerPlatform.EnterprisePolicies` → `New-SubnetInjectionEnterprisePolicy` (two VNets) → `Enable-SubnetInjection` per environment.
   Expect up to 30 minutes of instability when you enable it: do it in a change window.
5. Private endpoints for Key Vault, Azure SQL and an Azure Monitor Private Link Scope (AMPLS) for Application Insights.
6. NAT Gateway or firewall route on the delegated subnet to control outbound internet. NSGs as needed.

## 3. Control: data policies, billing, generative AI
1. Data policy `dp-agents-prod` (Test + Prod): see `data/data_policy.json`. Dev gets a slightly looser copy, never the default environment's.
2. Billing policies: `bp-fab-nonprod` and `bp-fab-prod`, each linked to its own Azure subscription / resource group, so Cost Management splits the bill.
3. Generative AI cross-geo data movement: decide, document, set it the same in Test and Prod.

## 4. Harden: agents
1. Authentication: **Authenticate with Microsoft** for Teams/M365 agents, or manual Entra ID for custom websites.
2. Web channel security on; secrets rotate; never paste the secret into a public page.
3. Environment variables of type **secret** that point to Key Vault. Connection references, not personal connections.
4. Block sharing agents with embedded maker credentials (preview setting in PPAC > Security > Threat detection).

## 5. Observe
1. Application Insights connection string per environment (Settings > Advanced). Prod: logging on, **sensitive activity properties off**.
2. Use the private-endpoint connection string when AMPLS is in place. Queries: `docs/agent-health.kql`.
3. Budget alerts in Azure Cost Management on the billing-policy resource groups.

## 6. Record
1. Custom publisher `fabrikam` (prefix `fab`), one solution `ANCHOR Agents`.
2. Pipelines Dev → Test → Prod with managed solutions; approval gate before Prod.
3. Hand over `docs/handover-template.md` filled in, plus the final gap report showing 0 High gaps.
