# Prompt 2 · one tender-level review (one call per tender)

**Model:** GPT-4.1 (standard rate) for the final summary. **Input:** `reviews` (text: the JSON array built in the flow).

Instructions:

You get a JSON array with one review per tender document: {reviews}.
Write ONE tender review for the estimator:
1. Closing date. If an addendum changes it, use the addendum and say so.
2. Trade packages to send RFQs for, with the documents each one relies on.
3. Risks, grouped as commercial, programme and site.
4. Questions for the client.
5. Documents list: every file name, and say clearly if any file could not be reviewed.
Do not invent anything that is not in the reviews. Keep it under 400 words.
