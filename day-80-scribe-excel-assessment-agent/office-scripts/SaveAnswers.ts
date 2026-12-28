// SCRIBE – Office Script called by the agent flow ("Run script from SharePoint library").
// Writes confirmed answers to the mapped cells on "Business Input" and nothing else.
// The flow has already checked the assignment and the dropdown values; the script checks them again,
// because a script that trusts its caller is one bad flow edit away from overwriting a formula.
interface Answer { id: string; value: string; rationale?: string; }
interface Result { ok: boolean; message: string; readiness?: number; riskTier?: string; status?: string; }

function main(workbook: ExcelScript.Workbook, answersJson: string, expectedStatus: string): Result {
  const ws = workbook.getWorksheet("Business Input");
  const lists = workbook.getWorksheet("Lists");
  const summary = workbook.getWorksheet("Summary");
  if (!ws || !lists || !summary) return { ok: false, message: "This isn't an assessment workbook." };

  const status = ws.getRange("B3").getText();
  if (status === "Submitted") return { ok: false, message: "Workbook is submitted; no changes made." };
  if (status !== expectedStatus) return { ok: false, message: `Status changed to ${status}; please retry.` };

  const answers: Answer[] = JSON.parse(answersJson);
  const ids = ws.getRange("A5:A20").getValues().map(r => String(r[0]));
  // Read every target cell first; write only if all answers are valid (all-or-nothing).
  const writes: { row: number; value: string; rationale?: string }[] = [];
  for (const a of answers) {
    const i = ids.indexOf(a.id);
    if (i < 0) return { ok: false, message: `Unknown question ${a.id}; no changes made.` };
    const allowed = lists.getRangeByIndexes(0, 2 * i, 3, 1).getValues().map(r => String(r[0]));
    if (allowed.indexOf(a.value) < 0) return { ok: false, message: `'${a.value}' isn't allowed for ${a.id}; no changes made.` };
    writes.push({ row: 5 + i, value: a.value, rationale: a.rationale });
  }
  for (const w of writes) {
    ws.getRange(`C${w.row}`).setValue(w.value);
    if (w.rationale) ws.getRange(`D${w.row}`).setValue(w.rationale.substring(0, 500));
  }
  return {
    ok: true,
    message: `Saved ${writes.length} answer(s).`,
    readiness: summary.getRange("B2").getValue() as number,
    riskTier: summary.getRange("B4").getText(),
    status: summary.getRange("B5").getText()
  };
}
