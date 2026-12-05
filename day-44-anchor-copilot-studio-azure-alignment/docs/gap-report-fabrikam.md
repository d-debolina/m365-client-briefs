# ANCHOR gap report

3 of 24 controls in place. 9 High and 12 Medium gaps.

| ID | Sev | Area | Control | Expected | Found | Where to fix |
|---|---|---|---|---|---|---|
| E01 | High | Align | Separate Dev, Test and Prod environments exist | `3` | `2` | PPAC > Manage > Environments |
| T01 | High | Align | Copilot Studio authors limited to a security group | `group:sg-copilot-authors` | `everyone` | PPAC > Settings > Copilot Studio authors |
| E06 | High | Network | Prod linked to a subnet-injection enterprise policy (VNet) | `true` | `false` | PPAC > Environment > Policies or Get-EnvironmentEnterprisePolicy |
| E07 | High | Network | Delegated subnets in the paired regions of the environment geography | `australiaeast+australiasoutheast` | `australiaeast` | Azure portal > VNet > Subnets > Delegated to |
| E03 | High | Control | Test and Prod are Managed Environments | `true` | `false` | PPAC > Environment > Managed Environments |
| E04 | High | Control | Each environment restricted to an Entra security group | `true` | `false` | PPAC > Environment > Edit > Security group |
| A01 | High | Harden | Agent authentication = Authenticate with Microsoft (or manual Entra) | `entra` | `none` | Copilot Studio > Settings > Security > Authentication |
| A02 | High | Harden | Web channel secure access on (secret / token) | `true` | `false` | Copilot Studio > Settings > Security > Web channel security |
| A03 | High | Harden | Secrets come from Key Vault via environment variables | `true` | `false` | Solution > Environment variables (secret type) |
| E02 | Medium | Align | Prod is Production type, Dev/Test are Sandbox | `true` | `false` | PPAC > Environments > Type |
| T04 | Medium | Align | Self-service trials for Copilot Studio | `blocked` | `allowed` | Entra ID / M365 admin: self-service sign-up |
| E08 | Medium | Network | Delegated subnet size per Learn guidance | `>=/27 prod` | `none` | scripts/subnet_size.py |
| E09 | Medium | Network | Outbound internet from delegated subnet goes through NAT Gateway / firewall | `true` | `false` | Azure portal > Subnet > NAT gateway / route table |
| E05 | Medium | Control | Environments grouped with rules (environment group) | `true` | `false` | PPAC > Manage > Environment groups |
| E10 | Medium | Control | Prod billing policy linked to the right Azure subscription | `sub-fab-platform-prod` | `sub-fab-sandbox` | PPAC > Licensing > Billing policies |
| E12 | Medium | Control | Knowledge sources limited (no public websites in Prod) | `sharepoint,dataverse,files` | `sharepoint,dataverse,files,public-websites` | Data policy > Copilot Studio knowledge connectors |
| T03 | Medium | Control | Publishing agents with generative AI allowed only where needed | `restricted` | `allowed` | PPAC > Copilot > Settings |
| A06 | Medium | Harden | Sharing agents with embedded maker credentials blocked (preview setting) | `blocked` | `allowed` | PPAC > Security > Threat detection |
| A04 | Medium | Observe | Application Insights connection string set per environment | `true` | `false` | Copilot Studio > Settings > Advanced > Application Insights |
| A07 | Medium | Record | Agents live in a custom solution with a custom publisher | `true` | `false` | Copilot Studio > Solutions |
| A08 | Medium | Record | Deployment through pipelines, managed solutions only in Test/Prod | `true` | `false` | Power Platform Pipelines / Azure DevOps |
