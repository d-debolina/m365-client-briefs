# PILOT gate report (as of 2027-01-25)

## PASS – Test tenant first
- nothing to fix

## FAIL – -WhatIf before every live run
- prod/07-Folders: live run without a -WhatIf preview

## PASS – Written go-ahead for prod
- nothing to fix

## FAIL – Sites.Selected only on approved sites
- func-recordfolders has write on /sites/cpg-hr, which is not approved – remove the grant

## FAIL – Migration reconcile
- /Contracts/LN-1017/doc-017.pdf: missing in SharePoint
- /Contracts/LN-1042/doc-042.pdf: version history differs (5 → 1)
- /Draws/LN-1063/doc-063.pdf: author differs (avery.lee@contoso.example → svc-migration@contoso.example)
- /Contracts/LN-1090/doc-090.pdf: retention label differs (Executed record → -)

## FAIL – Agent access from dated clearances
- LoanDeskAgent on /sites/cpg-contracts: no approved clearance – do not grant
- FAQAgent on /sites/cpg-intranet: clearance expired 2026-12-31 – revoke
