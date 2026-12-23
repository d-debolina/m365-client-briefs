# PANEL – form questions and SharePoint lists

## Microsoft Forms: "Interview feedback" (group form owned by the HR team's Microsoft 365 group)
Settings: *Only people in my organisation can respond* · *Record name* on · one response per person off
(an interviewer can sit on several panels).

| # | Question | Type | Required |
|---|---|---|---|
| 1 | Interview ID (pre-filled from the reminder link) | Text | yes |
| 2 | Technical skills for this role | Rating 1–5 | yes |
| 3 | Communication | Rating 1–5 | yes |
| 4 | Culture add (what they bring to the team) | Rating 1–5 | yes |
| 5 | Recommendation | Choice: Strong hire / Hire / Hold / No hire | yes |
| 6 | Evidence for your scores (what they said or did) | Long text | yes |
| 7 | Anything HR should follow up on? | Long text | no |

Pre-filled link: in Forms, use *Get pre-filled URL*, fill Q1 with a placeholder, copy the link, and in the flow
replace the placeholder with the interview ID. Responders still see and can change the value, so the capture
flow checks it against the Interviews list.

## SharePoint site: "HR – Recruitment" (private to the HR team)

### List `Interviews` (one item per interviewer per interview)
| Column | Type | Notes |
|---|---|---|
| Title | Single line | Interview ID, e.g. `INT-1001` |
| Candidate | Single line | Use a candidate reference, not a full CV |
| Role | Choice | |
| Stage | Choice | First interview / Final interview |
| HiringManager | Person | |
| Interviewer | Person | |
| InterviewEnd | Date and time | |
| FeedbackStatus | Choice | Waiting / Received / Escalated |
| RemindersSent | Number | 0, 1, 2 |

### List `InterviewFeedback` (written only by the capture flow)
| Column | Type |
|---|---|
| Title | Interview ID |
| Interviewer | Person |
| Technical / Communication / CultureAdd | Number (1–5) |
| Recommendation | Choice |
| Evidence | Multiple lines (plain text) |
| FormResponseId | Single line (to avoid duplicates) |

Permissions: break inheritance on `InterviewFeedback`. HR team = Edit, hiring managers = no direct access
(they get the summary), the flow's service account = Edit. Interviewers never see each other's feedback
before they submit, which avoids anchoring.
