# TRUSS security model (design before build)

**Business units:** root (Northwind Restoration) → one child BU per region (TX, FL, GA) → a separate
**Commission** BU owned by Finance. Use Entra security groups → Dataverse group teams per BU.
Jobs are owned by the regional owner team, so access follows the region, not the person.

| Role (workspace) | Job / WIP | PO & work orders | AP inbox & payables | Billing & collections | Commission | Margin columns |
|---|---|---|---|---|---|---|
| Project manager | Read/Write BU | Create/Write BU | Read BU | Read BU | – | No |
| Field (phone) | Read BU, Write own work orders | Create own | – | – | – | No |
| Estimating | Read/Write BU | Read BU | – | – | – | Read |
| Sales | Read BU | – | – | Read BU | Read **own** only | No |
| Accounting | Read Org | Read Org | Read/Write Org | Read/Write Org | – | Read |
| Executive | Read Org | Read Org | Read Org | Read Org | Read Org | Read |
| Commission admin (Finance) | Read Org | – | – | Read Org | Read/Write Org | Read |

- **Margin and cost columns** use a column security profile ("Margin readers"). Column security doesn't
  grant record access; the role must already allow the row.
- **Commission** table: user-owned, Sales role = User-level Read. Executives and Finance get Org-level
  through their own roles. Never share commission rows; give access through roles only.
- **Filter-based security** (Dataverse, preview at time of writing) could express "region = TX" without
  BUs. Keep BUs for production until it's generally available.
- **Integration identity:** one application user per external system (CRM, PM, ACCT), each with a
  role that can write only the staging table and External Reference table. A flow, not the connector
  identity, promotes staged rows into Job.
