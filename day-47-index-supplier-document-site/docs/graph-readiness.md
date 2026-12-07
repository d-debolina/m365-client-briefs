# INDEX – getting the site ready for an external database and an AI assistant

The brief says the site will later be connected to an external database and an AI assistant. Things to decide **now**,
because they're painful to change later:

1. **Stable internal names.** Every column has an `Idx…` internal name that never changes, even if the display name does.
   Integrations read internal names through Microsoft Graph (`/sites/{id}/lists/{id}/items?expand=fields`).
2. **A key for the other system.** `IdxExternalId` (hidden in forms, indexed) stores the database's ID so both sides can
   match records without guessing from file names.
3. **Least-privilege app access.** Give the integration app `Sites.Selected` (or `Lists.SelectedOperations.Selected` for one
   library) and grant it a role on just this site or library via `POST /sites/{site-id}/permissions`
   (or `/lists/{list-id}/permissions`). Consent alone gives **no** access – all three steps (scope, grant, token) are needed.
   Note: list-level grants break inheritance on that list.
4. **Respect the pricing boundary.** If the AI assistant answers staff questions, it must use the *user's* identity
   (delegated) or be granted only the libraries everyone may see. An app-only grant on Supplier Pricing would let the
   assistant show pricing to people who can't open the library.
5. **Indexed columns and views under 5,000 items.** Filter views on indexed columns (supplier, stock number, status) so they
   keep working when the archive phase adds thousands of documents.
6. **Lookup limit.** Keep views to a few lookup and person columns – SharePoint has a list view lookup threshold of 12.
