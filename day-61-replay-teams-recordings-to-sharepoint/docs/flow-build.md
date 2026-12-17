# REPLAY flow build

Checked on Microsoft Learn on 17 Dec 2026. Re-check before you publish or quote.

## Where recordings really live
- Non-channel meetings: the **organiser's OneDrive** (`Recordings` folder). Channel meetings: the **channel's SharePoint site**.
- Transcripts are stored **with the video**, not as a separate file you can copy.
- Default **expiration is 120 days** (Teams admin center → Meeting policies → Recording & transcription). A recording that is
  moved out of its original location is no longer affected by expiration.
- **Closed captions aren't fully supported once a recording is moved or copied**, so REPLAY saves the transcript as its own file.
- A one-hour recording is about 400 MB. Plan SharePoint storage before you switch this on.

## Option A – no premium licence (one organiser, or a few)
One cloud flow **per organiser** (it runs as that person):
1. Trigger: OneDrive for Business **When a file is created** on `/Recordings`.
2. Get file metadata; read the meeting subject from the file name.
3. **Routing**: Get items from a `Routing Rules` list, filter by prefix (`[CLIENT-`, `[BOARD]` …).
4. **Idempotency**: Get items from `Copy Log` where `FileId` equals the trigger file ID. Stop if found.
5. **Copy file** (SharePoint connector) to the target folder, with the safe name; set Meeting type and the retention label.
6. Add a row to `Copy Log`. No rule? Post to the Teams triage channel.
Limits: no transcript (it isn't a file here), one flow per organiser, and it breaks when that person leaves.

## Option B – recommended: Microsoft Graph + one flow
1. **App registration** with application permissions `OnlineMeetingRecording.Read.All` and `OnlineMeetingTranscript.Read.All`, admin consent.
2. **Application access policy** – app permissions only work for users the policy is granted to (`docs/app-access-policy.ps1`).
   Grant it to a group of organisers, not the whole tenant, unless the client asks.
3. **Change notifications**: subscribe to `users/{id}/onlineMeetings/getAllRecordings` and `.../getAllTranscripts`
   (max 10 per user). Subscriptions longer than one hour need a `lifecycleNotificationUrl`; renew them on a schedule.
   Simpler alternative: a scheduled flow every 30 minutes that lists recent recordings per organiser.
4. Flow (HTTP trigger / HTTP action = **premium**): get the recording `content` (mp4) and transcript `content`
   (`text/vtt`, or `application/vnd.microsoft.graph.transcript+text` if the tenant turned off speaker attribution),
   route with the same rules, write both files, log, label.
5. Tenant switches to check: **Graph API access to transcripts** and **speaker attribution** (Teams admin center /
   `Set-CsTeamsMeetingConfiguration`). If access is off, transcript calls return 403 `GraphAccessToTranscriptsDisabled`.
6. Gaps: private channel meetings aren't covered by the per-user subscription; the meeting must not have expired
   (online meetings expire 60 days after start/end unless updated).

## Retention and protection
- Put a **Purview retention label** on each target library (default label). Auto-apply policies can also find recordings with
  `ProgID:Media AND ProgID:Meeting`, but auto-apply needs the right Purview licence.
- Board and HR libraries: unique permissions at **library** level, never per file.
- Store the app secret / certificate in Azure Key Vault or a Power Platform environment variable of type secret – never in the flow.
