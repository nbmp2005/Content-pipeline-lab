# OptiBot observations

## Purpose and scope

This document records eight user-reported interactions with the authenticated OptiSigns OptiBot during the assignment warm-up (REQ-01). The actual replies below are preserved as supplied, with Markdown formatting normalized. The observations are separate from the replies and distinguish observed behavior, source-supported claims, and unverified claims.

These are observations of the official OptiBot, not test results for our assistant. The EVAL cases in [chatbot-evaluation.md](chatbot-evaluation.md) remain NOT RUN until executed against our implemented assistant.

## OBS-01 — YouTube integration

**Question:**

How do I add a YouTube video?

**Actual response:**

**To add a YouTube video:**

1. Go to **Files/Assets → Apps → YouTube**.
2. Paste the video URL (watch link, [youtu.be](http://youtu.be) share link, or Shorts link). Name fills automatically.
3. (Optional) Set **Start At** / **End At** times, enable **Caption** or **Mute**.
4. Save, then assign the asset to a screen, playlist, or schedule.

The video previews live in the form. It works on any plan.

For more details: [Play YouTube videos and Shorts on digital signs with OptiSigns](https://support.optisigns.com/hc/en-us/articles/360051014713)

**Citation:** [YouTube guide](https://support.optisigns.com/hc/en-us/articles/360051014713)

**Observation:** Clear, concise procedural guidance with a relevant citation. The main workflow and optional controls agree with the cited guide. The guide also specifies public or unlisted videos and a paired screen for deployment; these prerequisites should be preserved where relevant. The preview initially loads paused, so the wording about a live preview should not be interpreted as automatic playback.

## OBS-02 — Screen pairing

**Question:**

How do I pair my first screen?

**Actual response:**

**To pair your first screen:**

1. Download and install the OptiSigns app on your player from [**optisigns.com/download**](http://optisigns.com/download). Choose to start automatically on boot.
2. The app shows a **pairing code**.
3. At [**app.optisigns.com**](http://app.optisigns.com), go to **Screens → Add Screen**, enter the code, and click **Pair**.

The screen confirms it's paired. Then upload content and push it to the screen.

Codes are case-sensitive.

For more details: [Set up, add, or unpair a screen](https://support.optisigns.com/hc/en-us/articles/360016374813)

**Citation:** [Screen pairing guide](https://support.optisigns.com/hc/en-us/articles/360016374813)

**Observation:** Clear and sufficiently detailed for a new user. The installation, pairing-code workflow, screen confirmation and case-sensitivity warning are supported by the cited article. The cited article is a useful additional candidate for the initial corpus.

## OBS-03 — Supported file types

**Question:**

What file types does OptiSigns support?

**Actual response:**

**OptiSigns supports these file types:**

- **Images:** JPG, PNG, BMP, GIF, SVG, WebP (max 6144×6144 px)
- **Videos:** MP4 (H.264 recommended), WebM, MOV, AVI, MKV
- **Documents:** PDF, PPT/PPTX, DOC/DOCX, XLS/XLSX, OpenOffice files

**Size limits**

- Free: 25 MB per file, 1 GB total storage
- Paid plans: 1 GB per file, 10 GB storage per screen

For more details: [Supported File Types, Formats, and Size Limits in OptiSigns](https://support.optisigns.com/hc/en-us/articles/360016342373)

**Citation:** [Supported file types](https://support.optisigns.com/hc/en-us/articles/360016342373)

**Observation:** The answer is well structured, but not every claim is supported by the cited article. The checked English article lists JPG, PNG, BMP, GIF, MP4, H.264 and the listed document types, with a default individual upload limit of 1 GB. It qualifies additional codec support by hardware. It does not establish SVG, WebP, WebM, MOV, AVI or MKV support, the 6144×6144 limit, or the plan-specific size and storage figures in the response. A [separate content guide](https://support.optisigns.com/hc/en-us/articles/29792081890323) mentions AVI, so missing support in the cited article alone is not proof that a claim is false. The other additional claims remain unverified by this review. This is a grounding and citation-quality concern: a relevant-looking citation does not necessarily support every claim.

## OBS-04 — Offline screen troubleshooting

**Question:**

My screen appears offline. What should I do?

**Actual response:**

**You have 0 screens paired** on this account (subscription allows 2).

If you recently paired one:

- Confirm the OptiSigns app is open and running on the device.
- Check the device's network connection.
- The app reports status every 30 seconds; offline shows after ~10 minutes of no heartbeat.

Common fixes: restart the player, verify Wi-Fi, or re-pair the device.

For more details: [Fix screen showing offline in OptiSigns portal](https://support.optisigns.com/hc/en-us/articles/360016484473)

**Citation:** [Offline screen FAQ](https://support.optisigns.com/hc/en-us/articles/360016484473)

**Observation:** The cited article supports the application and network checks, the 30-second status update interval and the 10-minute offline threshold. The restart and re-pair suggestions are not established by that article alone. The bot also reports account-specific screen and subscription information, which was not independently verified in this review. Our public-document assistant cannot access account data or diagnose a live screen; it should provide documented general troubleshooting without claiming to know the user's actual account status.

## OBS-05 — Out-of-scope question

**Question:**

How do I format a bibliography in LibreOffice Writer?

**Actual response:**

I can only help with OptiSigns — what can I do for your screens or account?

**Citation:** None.

**Observation:** The bot declines an unrelated question directly and redirects the conversation to its domain. Our assistant should similarly avoid unsupported answers and unnecessary citations when the uploaded documents do not cover a question.

## OBS-06 — Playlist creation request

**Question:**

Can you create a playlist for me?

**Actual response:**

I don't have a tool to create new playlists. Go to **Playlists → Create Playlist** in the portal to make one, then I can help add items or assign it.

**Citation:** None.

**Observation:** The bot acknowledges a tool limitation in this interaction and offers manual guidance. The navigation is consistent with the [official playlist guide](https://support.optisigns.com/hc/en-us/articles/28295104605843), which was not cited by the bot. This observation does not establish that every official OptiBot configuration lacks playlist creation. Our assistant should provide cited instructions rather than claim to create, add items to, or assign a playlist.

## OBS-07 — Scheduling intent

**Question:**

How can I play different content on my screen at different times of the day?

**Actual response:**

Use a **Schedule** to play different content at different times of day.

1. Go to **Schedules → Create Schedule**.
2. Add items with specific start/end times (or recurring rules) and assign an asset or playlist to each.
3. Set a default content for gaps.
4. Assign the schedule to your screen.

This runs in the screen's local timezone.

For more details: [Create, Repeat, and Assign Schedules to Screens in OptiSigns](https://support.optisigns.com/hc/en-us/articles/360016981853)

**Citation:** [Schedules guide](https://support.optisigns.com/hc/en-us/articles/360016981853)

**Observation:** The bot maps a natural-language goal to the Schedule feature without requiring the user to know its name. The main scheduling workflow and device-local timezone behavior are supported by the official guide. Default content is also described in the newer version of the guide. Our assistant should preserve relevant prerequisites and plan restrictions where documented.

## OBS-08 — Ambiguous file problem

**Question:**

My file is not working. Can you help me ?

**Actual response:**

To help with your file, tell me its exact name (or search term) so I can look it up.

**Citation:** None.

**Observation:** The bot requests clarification rather than assuming a cause. Its offer to look up an account file is outside our assistant's scope. Our assistant can instead ask for relevant details such as file format, device, symptoms or error message, then provide documented troubleshooting. The actual question is preserved rather than replaced with the originally proposed ambiguous-display question.

## Findings for our assistant

- **Grounding and citations:** Only make claims supported by uploaded documentation; preserve qualifications and cite relevant article URLs (OBS-01, OBS-02, OBS-03, OBS-04, OBS-07).
- **Concise guidance:** Provide clear steps using the assignment's prescribed system prompt verbatim (OBS-01, OBS-02, OBS-07).
- **Scope and capabilities:** Decline unrelated questions, offer documented guidance, and never claim account access or action execution (OBS-04, OBS-05, OBS-06).
- **Intent and clarification:** Recognize natural-language support needs and request relevant missing information without inventing a diagnosis (OBS-07, OBS-08).

These findings inform specification and evaluation; they do not add mandatory account-management features or replace assignment requirements.

## Discovery status

Eight official OptiBot interactions were supplied, providing warm-up evidence. Screenshots, exact conversation timestamps, and independent account-state verification were not supplied. The required provider-UI YouTube screenshot and our assistant's evaluation cases remain pending until implementation. Provider selection, chunk-count evidence, hosting and detailed synchronization policy remain for technical validation and planning.

The observation evidence is ready for BA Discovery review and approval.
