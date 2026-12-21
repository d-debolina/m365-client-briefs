# Power Fx used in the app

Start a submission. The ID is made on the phone, so it survives a lost connection:

```
// "Start job" button
Set(varSubmissionId, Text(GUID()));
Set(varSubmission, Patch(Submissions, Defaults(Submissions), {
    'Submission ID': varSubmissionId,
    Allocation: galJobs.Selected,
    'Posting Status': 'Posting Status (Submissions)'.Draft
}))
```

Submit. Hours, parts and photos are saved first; the status flips last, because the status starts the flow:

```
// "Submit" button
If(
    IsBlank(penSignature.Image) || Value(inpHours.Value) <= 0,
    Notify("Please add hours and a signature", NotificationType.Error),
    Patch(Submissions, varSubmission, {
        Hours: Value(inpHours.Value),
        Signature: penSignature.Image,
        'Submitted On': Now(),
        'Posting Status': 'Posting Status (Submissions)'.Submitted
    });
    Navigate(scrDone)
)
```

Not available offline (checked on Microsoft Learn, 21 Dec 2026): calling a flow with `Flow.Run()`, `Relate` / `Unrelate`,
non-Dataverse connectors such as SharePoint, virtual tables, many-to-many relationships, and lookups more than one level deep.

The formulas are a sketch: control and column names depend on your app. Test the signature on real iOS and Android phones.
