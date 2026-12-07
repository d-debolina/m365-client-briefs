# MIRROR – RTL and UAT checklist

## Language set-up (do this at site creation)
- [ ] Home site and department sites created with **Arabic** as the site language (can't be changed later).
- [ ] Site settings › Language settings › **Enable pages and news to be translated** = On, English added, translators assigned.
- [ ] Site title, description and navigation labels translated (check with an English-profile test user).
- [ ] Every page and news post has an English translation, and the Arabic page was **republished** after translation.

## RTL rendering (test with an Arabic-profile user AND an English-profile user)
- [ ] Navigation, mega menu and footer flip correctly.
- [ ] Quick links icons and arrows point the right way.
- [ ] MIRROR web part: `dir` set from `isRightToLeft`, text aligned to the start, dates in the user's locale.
- [ ] Mixed text (Arabic sentence with an English product name or a number) reads correctly.
- [ ] Search results and the People web part show Arabic names correctly.

## MIRROR web part (read-only Oracle tasks)
- [ ] Manager A sees only A's tasks; Manager B sees only B's tasks (compare with Oracle side by side).
- [ ] A user with no Oracle account sees "Nothing waiting for you", not an error.
- [ ] Oracle down → friendly message within 8 seconds, page still loads.
- [ ] No approve/reject buttons anywhere – every action opens Oracle.
- [ ] API called without a token returns 401 (test with curl).

## Performance and launch
- [ ] Page diagnostics for SharePoint run on the home page; no red items.
- [ ] Portal launch scheduler used for a phased launch (≈300 users).
- [ ] Knowledge transfer session recorded; admin guide handed over.
