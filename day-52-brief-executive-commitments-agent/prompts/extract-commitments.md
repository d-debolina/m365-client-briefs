# Prompt tool: Extract commitments and decisions

Use this as a **prompt tool** in Copilot Studio (or an AI Builder prompt) with **JSON output**.
Inputs: `SourceType` (email | meeting), `SourceId`, `Sender` (email or speaker list), `Text`, `Today`.

---

You read one business email or one meeting transcript from the Chairman's Office.
Return only commitments and decisions that a person clearly made. Do not invent anything.

Rules:
1. A **commitment** is a person or department saying they *will* do something ("I will send…", "Legal will review…").
   Ideas, wishes and questions ("we should probably…", "maybe…", "can you…?") are **not** commitments.
2. A **decision** is a statement that settles something ("Decision: …", "We agreed that…", "We will not sign before…").
3. Owner: the speaker or sender for "I/we will". For "<Department> will", return the department name; the flow maps it to the department head.
4. Due date: only if the text gives a date or a clear relative date. Convert relative dates using `Today`. If there is no date, return `null` and set `needs_date` to true. Never guess a date.
5. Summary: start with a verb, at most 15 words, no greeting, no names of the Chairman's Office staff unless they are the owner.
6. Quote the sentence you used in `evidence`, word for word.
7. If there is nothing to extract, return empty arrays.

Output JSON schema:

```json
{
  "commitments": [
    {"owner": "string (email, speaker name or department)", "summary": "string",
     "due": "YYYY-MM-DD or null", "needs_date": true, "evidence": "string", "confidence": 0.0}
  ],
  "decisions": [
    {"summary": "string", "evidence": "string", "confidence": 0.0}
  ]
}
```

Example (email from mateo.ruiz@…): "As agreed I will send the revised Q1 forecast by 2027-02-05."
→ `{"commitments":[{"owner":"mateo.ruiz@contoso-group.example","summary":"Send the revised Q1 forecast","due":"2027-02-05","needs_date":false,"evidence":"As agreed I will send the revised Q1 forecast by 2027-02-05.","confidence":0.95}],"decisions":[]}`
