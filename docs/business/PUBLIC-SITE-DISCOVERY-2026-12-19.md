# Public Help Center Discovery — 2026-12-19

**Status:** Initial public-site research notes; not a complete crawl and not manual observation of the authenticated OptiBot.

## Scope

Reviewed the public OptiSigns Help Center entry point and selected public articles/documentation. This is a discovery sample only. It does not satisfy the take-home requirement to ingest at least 30 articles.

## Public site

- Help Center: https://support.optisigns.com/
- Site appears to use Zendesk Help Center. Confirm by checking current page markup and public API responses before implementation.
- Candidate public API root: `https://support.optisigns.com/api/v2/help_center/`.

## Initial category themes observed

The public Help Center navigation includes topics such as getting started, screen setup, content management, apps/integrations, use cases, Designer, interactive/kiosk experiences, collaboration, troubleshooting, advanced features, accounts/security and FAQs. Re-validate the exact current taxonomy when running discovery because categories can change.

## Representative article candidates

The following URLs were found during initial research. Re-fetch and validate titles, IDs, locale and updated timestamps before treating them as current canonical records:

- YouTube: https://support.optisigns.com/hc/en-us/articles/360051014713-How-to-Use-YouTube-with-OptiSigns
- Playlist: https://support.optisigns.com/hc/en-us/articles/28295104605843-How-to-Create-Use-Playlists
- Scheduling: https://support.optisigns.com/hc/en-us/articles/360016981853-Creating-and-Using-Schedules-with-OptiSigns
- Offline screen: https://support.optisigns.com/hc/en-us/articles/360016484473-Why-Does-My-Screen-Show-as-Offline-on-the-Web-Portal
- Split Screen: https://support.optisigns.com/hc/en-us/articles/360026559573-How-to-Create-and-Use-the-Split-Screen-App

## API research direction

Investigate the official Zendesk Help Center API documentation and the public site's API responses. Confirm:

- article listing endpoint and locale behavior;
- pagination strategy and page termination;
- article detail fields including `id`, `title`, `body`, `html_url`, `locale`, `updated_at` and `edited_at` where available;
- incremental listing/filter behavior and timestamp semantics;
- rate limits, caching and error responses.

Do not assume every listed field is present for every article. Inspect actual JSON responses and document what is confirmed.

## Not established

- OptiBot's internal LLM/provider/model;
- internal system prompt;
- retrieval/indexing/vector database implementation;
- chunking size/overlap/embedding model/ranking;
- authenticated account behavior not supplied through manual transcripts/screenshots.

These remain `UNKNOWN` until direct evidence or official documentation is supplied.

## Next action

Use `$ba-discovery` to build a sourced source catalog and test matrix. The human must manually test authenticated OptiBot and supply redacted screenshots/transcripts.
