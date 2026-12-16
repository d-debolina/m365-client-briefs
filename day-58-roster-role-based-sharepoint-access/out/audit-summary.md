# ROSTER audit summary (fictional tenant)

Permission entries read: 24  
Findings: 45 (High 12, Medium 14, Low 19)

| Rule | What | Count |
|---|---|---|
| F01 | Everyone except external users | 1 |
| F02 | Anyone links | 2 |
| F03 | Org-wide links on sensitive content | 3 |
| F04 | Direct user grants | 11 |
| F05 | Leavers with access | 5 |
| F06 | External guests | 1 |
| F07 | Full Control to individuals | 3 |
| F08 | Broken inheritance | 19 |

Fix order: F02/F01/F05 first (wave 1, no content moves), then move content into role-based sites, then remove direct grants and old links (wave 3).
