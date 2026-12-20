# OptiSigns Help Center source analysis

The initial discovery sample covers the public English Help Center homepage, selected category and section pages, 10 article records, and a few anonymous JSON reads. The corpus survey below extends that evidence. The [source registry](../references/source-registry.md) records URLs, article IDs, taxonomy placement, and source timestamps.

## Public English corpus survey

`OBSERVED` The anonymous `en-us` API survey returned **399 unique articles, 13 categories, and 74 sections**. The article listing used `page[size]=100` and followed `links.next` through four HTTP 200 responses with 100, 100, 100, and 99 records. The final page set `meta.has_more` to false.

All 399 articles had a non-empty HTML `body` after trimming whitespace. The decoded body fields totaled **4,136,026 UTF-8 bytes (about 4.14 MB)**, excluding JSON metadata and linked assets. These figures measure the public source at the time of the survey. [Survey endpoints and timestamp](../references/source-registry.md#official-site-and-api-references)

## Taxonomy

`OBSERVED` The homepage and English categories API returned the same 13 top-level categories. In homepage order:

1. Welcome to OptiSigns
2. Setup Screens
3. Create & Manage Contents
4. Apps & Integrations
5. Essential Use Cases
6. Designer
7. Engage & Kiosk
8. Wireless Presentation & Conferences
9. Teams & Collaboration
10. Troubleshooting
11. Advanced Features
12. Accounts & Security
13. How-to / FAQs

[Help Center homepage](https://support.optisigns.com/hc/en-us) · [English categories JSON](https://support.optisigns.com/api/v2/help_center/en-us/categories.json)

- `OBSERVED` Setup Screens groups player setup paths, including OptiSigns players and third-party players. Create & Manage Contents has separate sections for files, templates and Designer, playlists, split-screen layouts, and schedules. Troubleshooting groups topics by area and platform, including screen management, playback, and networking. [Setup Screens](https://support.optisigns.com/hc/en-us/categories/26318380891923-Setup-Screens) · [Create & Manage Contents](https://support.optisigns.com/hc/en-us/categories/26318446072467-Create-Manage-Contents) · [Troubleshooting](https://support.optisigns.com/hc/en-us/categories/26318549123731-Troubleshooting)
- `OBSERVED` Accounts & Security has sections for security and teams, billing and account management, and SSO and SAML. These are source categories. Account-management capabilities are outside the assistant scope. [Category sections JSON](https://support.optisigns.com/api/v2/help_center/en-us/categories/26318541299475/sections.json)
- `OBSERVED` An article's topic can differ from its taxonomy placement. The offline-screen article resolves to How-to / FAQs → FAQ, while the YouTube guide resolves to Apps & Integrations → Youtube & Other Video Platforms. Use the API IDs to resolve taxonomy. [Article and section metadata](../references/source-registry.md#sample-articles)

## Article structure and metadata

- `OBSERVED` Longer guides have an article title, an introduction, an in-page contents list, nested headings, procedures, screenshots and callouts. Short FAQ articles may have a heading, a brief explanation, a list and related articles. The Getting Started guide uses tables for side-by-side portal versions and embeds video. The YouTube body includes fragment links and inline code. [YouTube guide](https://support.optisigns.com/hc/en-us/articles/360051014713-How-to-Use-YouTube-with-OptiSigns) · [Getting Started guide](https://support.optisigns.com/hc/en-us/articles/18823504383891-OptiSigns-Getting-Started-Guide) · [Offline FAQ](https://support.optisigns.com/hc/en-us/articles/360016484473-Why-Does-My-Screen-Show-as-Offline-on-the-Web-Portal)
- `OBSERVED` Article detail JSON returned `id`, `locale`, `source_locale`, `title`, `section_id`, HTML `body`, `html_url`, API `url`, `created_at`, `updated_at`, and `edited_at`. Section records returned `category_id`. For YouTube, the rendered page's canonical link matched `html_url`. Several records had distinct edit and update timestamps. [YouTube JSON](https://support.optisigns.com/api/v2/help_center/en-us/articles/360051014713.json) · [Sample records](../references/source-registry.md#sample-articles)
- `DOCUMENTED` Zendesk defines `updated_at` as the article's last update time and `edited_at` as the last edit in the displayed locale. Sorting by `edited_at` tracks when the localized title or body was last edited. [Articles API](https://developer.zendesk.com/api-reference/help_center/help-center-api/articles/)
- `INFERRED` The API body is a practical starting point for Markdown normalization. Keep the title, article ID, locale, canonical article URL and source timestamps alongside the content. Preserve headings, lists, meaningful tables, links and their relative or fragment semantics, and code where present. Page search, header and footer are site chrome. Compare extracted content with rendered guides where media or tables carry instructions. [Assignment requirements](scope-and-requirements.md#assignment-requirements)

## Source findings from the warm-up

- `DOCUMENTED` The pairing guide confirms case-sensitive codes. The scheduling guide confirms screen-local time, default content for gaps, and paid-plan and permission requirements for deployment. These details matter when summarizing steps from the warm-up. [Pairing guide](https://support.optisigns.com/hc/en-us/articles/360016374813-Set-Up-Add-or-Unpair-a-Screen) · [Scheduling guide](https://support.optisigns.com/hc/en-us/articles/360016981853-Creating-and-Using-Schedules-with-OptiSigns)
- `DOCUMENTED` The dedicated file-types article names MP4 and qualifies codec support by hardware. The broader content guide also lists AVI. The checked articles do not establish universal AVI support or the extra plan limits and dimensions in OBS-03. `INFERRED` Preserve these source qualifications and cite the article that supports each claim. [File types](https://support.optisigns.com/hc/en-us/articles/360016342373-What-types-of-files-are-supported) · [Content guide](https://support.optisigns.com/hc/en-us/articles/29792081890323-Guide-for-Creating-Content-with-OptiSigns)

## Public API

Paths below are relative to `https://support.optisigns.com/api/v2/help_center/`. Samples used anonymous, read-only access.

| Capability | Live evidence |
| --- | --- |
| Categories and sections | `OBSERVED` `en-us/categories.json`, `en-us/sections.json` with cursor pagination, category-scoped sections, and section detail returned public taxonomy JSON. |
| Article list and detail | `OBSERVED` `en-us/articles.json` and `en-us/articles/{id}.json` returned HTTP 200 JSON. The list supported `sort_by=updated_at&sort_order=desc` across the first two cursor pages sampled. `DOCUMENTED` Zendesk also supports category- and section-scoped lists. |
| Pagination | `OBSERVED` `page[size]=2` returned `links.next` and `meta.has_more`. The returned next link produced a second page with different articles. The offset list with `per_page=2` returned `next_page`. `DOCUMENTED` Follow cursor links until `meta.has_more` is false, or offset links until `next_page` is null. |
| Article search | `OBSERVED` `articles/search.json` with locale `en-us` and query `YouTube` returned matching articles and a next-page link. |
| Incremental listing | `DOCUMENTED` The endpoint reference lists anonymous callers for the `start_time` route, while Zendesk's dedicated export guide requires an agent or admin. `OBSERVED` The initial anonymous probe on the OptiSigns host returned HTTP 401, consistent with the dedicated guide. |
| Rate limiting | `DOCUMENTED` Zendesk describes HTTP 429 and `Retry-After`. `UNKNOWN` This discovery did not establish the site's effective anonymous rate limit or caching behavior. |

[Live API links and Zendesk references](../references/source-registry.md#official-site-and-api-references)

**Approved direction.** Use the anonymous public Help Center REST listing and compare normalized article content with the last successful sync state for daily delta uploads. OptiSigns account and product GraphQL APIs, trial credentials, and privileged incremental export access are outside the ingestion scope. [Approved ingestion direction](scope-and-requirements.md#approved-ingestion-direction)
