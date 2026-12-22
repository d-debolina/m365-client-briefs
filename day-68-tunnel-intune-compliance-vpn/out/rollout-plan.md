# Rollout plan

Order: fix profiles -> compliance policies (report status only) -> VPN -> CA101 report-only -> CA101 On, group by group.

## GRP-PILOT (4 devices) - NO-GO until fixed: CFS-IPH-02
- Add the group to CA101 scope (report-only first, at least 3 working days).
- Check the sign-in logs' *Report-only* tab for 'failure' results for this group.
- Switch CA101 to On for this group; keep the rollback step below ready.

## GRP-WAVE1 (8 devices) - NO-GO until fixed: CFS-IPH-04, CFS-MAC-02, CFS-WIN-02
- Add the group to CA101 scope (report-only first, at least 3 working days).
- Check the sign-in logs' *Report-only* tab for 'failure' results for this group.
- Switch CA101 to On for this group; keep the rollback step below ready.

## GRP-WAVE2 (8 devices) - NO-GO until fixed: CFS-IPH-06, CFS-IPAD-03, CFS-MAC-03, CFS-AND-02, CFS-AND-03, CFS-AND-04, CFS-WIN-03
- Add the group to CA101 scope (report-only first, at least 3 working days).
- Check the sign-in logs' *Report-only* tab for 'failure' results for this group.
- Switch CA101 to On for this group; keep the rollback step below ready.

## Rollback
Set CA101 back to report-only (one click, or `deploy.ps1 -ReportOnly CA101`). Break-glass accounts are excluded from every policy and tested before each wave.
