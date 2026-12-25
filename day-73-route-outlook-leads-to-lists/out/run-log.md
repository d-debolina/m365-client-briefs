# ROUTE run log (fictional data)

| Email | Intent / result | Action |
|---|---|---|
| M01 | new_enquiry | created L-001 |
| M02 | new_enquiry | created L-002 |
| M03 | proposal_sent | L-001 → Offerte verstuurd |
| M04 | booking_confirmed | L-001 → Bevestigd |
| M04-again | skipped | already processed (same Internet Message ID) |
| M06 | change_request | updated L-002 (matched by email+date) |
| M07 | ignored | not an enquiry |
