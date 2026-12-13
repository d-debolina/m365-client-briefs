# TARMAC run report

- Emails read: 6
- Rows ready for the ERP: 3
- Exceptions for a person: 3

| File | MAWB | Why it was held back |
|---|---|---|
| 04-freightgrid-wrong-checkdigit.eml.txt | 784-55501238 | MAWB '784-55501238' fails the mod-7 check digit |
| 05-aerobook-unknown-airport.eml.txt | 157-77120050 | DESTINATION 'XYZ' not in the IATA->LOCODE table (never guess: add it, then re-run) |
| 06-aerobook-duplicate-of-01.eml.txt | 176-40215534 | duplicate MAWB: already in the upload queue, skipped |
