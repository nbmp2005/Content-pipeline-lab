# Source registry

The live OptiSigns API responses used for this registry reported **20 December 2026 UTC** in the HTTP `Date` header. Source IDs are used in [source analysis](../business/source-analysis.md) and [chatbot evaluation](../business/chatbot-evaluation.md).

## Assignment and project inputs

| ID | Source | Use |
| --- | --- | --- |
| A-01 | [OptiSigns Fullstack Take-Home Test](../assignment/OptiSigns_-_Fullstack_Intern_Take-Home_Test.pdf) | All five pages reviewed in text and rendered form. Controls scope, submission, and grading. |
| P-01 | [AGENTS.md](../../AGENTS.md), [assignment README](../assignment/README.md), [discovery brief](../BA-DISCOVERY-PROMPT.md), and [question bank](../EXPLORATION-QUESTION-BANK.md) | Repository constraints and discovery inputs. The question bank supplies prompts for evaluation. |
| P-02 | [Initial public-site discovery notes](../business/PUBLIC-SITE-DISCOVERY-2026-12-19.md) | Prior candidate sources. Current category, article, and API claims rely on the sources below. |
| P-03 | [Authenticated OptiBot warm-up observations](../business/optibot-observations.md) | Eight user-reported official OptiBot replies. The log records what the bot said. Public product claims were checked separately against the articles below. |

## Official site and API references

| ID | Source | Publisher | Use and limits |
| --- | --- | --- | --- |
| HC-00 | [Help Center home](https://support.optisigns.com/hc/en-us) | OptiSigns | Public English taxonomy and entry point. |
| LIVE-01 | [English categories](https://support.optisigns.com/api/v2/help_center/en-us/categories.json), [section list](https://support.optisigns.com/api/v2/help_center/en-us/sections.json?page%5Bsize%5D=2), and [Accounts & Security sections](https://support.optisigns.com/api/v2/help_center/en-us/categories/26318541299475/sections.json) | OptiSigns | Observed taxonomy and parent relationships. |
| LIVE-02 | [Sorted cursor list](https://support.optisigns.com/api/v2/help_center/en-us/articles.json?page%5Bsize%5D=2&sort_by=updated_at&sort_order=desc), [offset list](https://support.optisigns.com/api/v2/help_center/en-us/articles.json?per_page=2), and [YouTube article JSON](https://support.optisigns.com/api/v2/help_center/en-us/articles/360051014713.json) | OptiSigns | Observed public list and detail payloads. Followed one returned cursor link. |
| LIVE-03 | [YouTube search](https://support.optisigns.com/api/v2/help_center/articles/search.json?locale=en-us&query=YouTube&per_page=2) and [incremental route](https://support.optisigns.com/api/v2/help_center/incremental/articles.json?start_time=1797638400) | OptiSigns | Observed search results and anonymous 401 from the incremental route. |
| LIVE-04 | [English articles](https://support.optisigns.com/api/v2/help_center/en-us/articles.json?page%5Bsize%5D=100), [categories](https://support.optisigns.com/api/v2/help_center/en-us/categories.json?page%5Bsize%5D=100), and [sections](https://support.optisigns.com/api/v2/help_center/en-us/sections.json?page%5Bsize%5D=100) | OptiSigns | Anonymous survey. HTTP `Date` headers reported 20 December 2026, 03:54 UTC. [Counts and method](../business/source-analysis.md#public-english-corpus-survey). |
| ZD-01 | [Zendesk Help Center Articles API](https://developer.zendesk.com/api-reference/help_center/help-center-api/articles/) | Zendesk | List, detail, sorting, incremental route, and field definitions. The live host result governs anonymous incremental access for this discovery. |
| ZD-02 | [Categories API](https://developer.zendesk.com/api-reference/help_center/help-center-api/categories/) and [Sections API](https://developer.zendesk.com/api-reference/help_center/help-center-api/sections/) | Zendesk | Category and section hierarchy and listing contracts. |
| ZD-03 | [Pagination](https://developer.zendesk.com/api-reference/introduction/pagination/) and [rate limits](https://developer.zendesk.com/api-reference/introduction/rate-limits/) | Zendesk | Cursor and offset termination rules and documented handling of rate-limit responses. |
| ZD-04 | [Understanding incremental article exports](https://developer.zendesk.com/documentation/help_center/help-center-api/understanding-incremental-article-exports/) | Zendesk | Dedicated guide specifies agent or admin access. This conflicts with the caller list in ZD-01 and is consistent with the anonymous 401 in LIVE-03. |

## Sample articles

Article links are the observed `html_url` values. All rows use locale `en-us`. Category and section were resolved from the article's `section_id` and the section's `category_id`. Timestamps are copied from the article detail responses in UTC. Articles provide official product guidance. They were sampled for discovery and have no evaluation results yet.

| ID | Article | Article ID | Category / section | `updated_at` | `edited_at` | Use |
| --- | --- | --- | --- | --- | --- | --- |
| HC-01 | [OptiSigns - Getting Started Guide](https://support.optisigns.com/hc/en-us/articles/18823504383891-OptiSigns-Getting-Started-Guide) | `18823504383891` | Welcome to OptiSigns / Getting Started | `2026-12-08T23:06:48Z` | `2026-12-03T20:15:21Z` | Setup and pairing |
| HC-02 | [How to Create & Use Playlists](https://support.optisigns.com/hc/en-us/articles/28295104605843-How-to-Create-Use-Playlists) | `28295104605843` | Create & Manage Contents / Playlist | `2026-12-15T17:49:16Z` | `2026-12-03T20:32:10Z` | Playlist guidance |
| HC-03 | [Creating and Using Schedules with OptiSigns](https://support.optisigns.com/hc/en-us/articles/360016981853-Creating-and-Using-Schedules-with-OptiSigns) | `360016981853` | Create & Manage Contents / Schedule | `2026-12-04T22:27:29Z` | `2026-12-03T21:04:31Z` | Schedule guidance |
| HC-04 | [How to Use OptiSigns' Template & Designer to Make Your Digital Signs in Minutes](https://support.optisigns.com/hc/en-us/articles/4404151402899-How-to-Use-OptiSigns-Template-Designer-to-Make-Your-Digital-Signs-in-Minutes) | `4404151402899` | Create & Manage Contents / Templates, Designers | `2026-11-25T17:54:38Z` | `2026-11-25T17:54:38Z` | Designer and templates |
| HC-05 | [Why Does My Screen Show as "Offline" on the Web Portal?](https://support.optisigns.com/hc/en-us/articles/360016484473-Why-Does-My-Screen-Show-as-Offline-on-the-Web-Portal) | `360016484473` | How-to / FAQs / FAQ | `2026-12-17T15:35:05Z` | `2026-11-25T18:03:21Z` | Offline-screen guidance |
| HC-06 | [Amazon Fire Stick and security considerations](https://support.optisigns.com/hc/en-us/articles/360047232054-Amazon-Fire-Stick-and-security-considerations) | `360047232054` | Troubleshooting / Fire TV | `2026-11-25T17:56:39Z` | `2026-11-25T17:56:39Z` | Security topic sample |
| HC-07 | [What hardware and devices are supported?](https://support.optisigns.com/hc/en-us/articles/360021855653-What-hardware-and-devices-are-supported) | `360021855653` | How-to / FAQs / FAQ | `2026-12-07T17:10:39Z` | `2026-12-07T16:54:08Z` | Hardware FAQ |
| HC-08 | [What types of files are supported?](https://support.optisigns.com/hc/en-us/articles/360016342373-What-types-of-files-are-supported) | `360016342373` | Create & Manage Contents / Files | `2026-12-17T15:34:44Z` | `2026-12-04T20:39:49Z` | Supported formats |
| HC-09 | [How to Create and Use the Split Screen App](https://support.optisigns.com/hc/en-us/articles/360026559573-How-to-Create-and-Use-the-Split-Screen-App) | `360026559573` | Create & Manage Contents / SplitScreen - Multi Zones | `2026-12-10T22:25:30Z` | `2026-12-10T22:06:13Z` | Multi-zone use case |
| HC-10 | [How to Use YouTube with OptiSigns](https://support.optisigns.com/hc/en-us/articles/360051014713-How-to-Use-YouTube-with-OptiSigns) | `360051014713` | Apps & Integrations / Youtube & Other Video Platforms | `2026-11-25T18:07:32Z` | `2026-11-25T18:07:32Z` | Required YouTube sanity check |

### Additional warm-up references

These English Help Center articles were checked in their public article pages.

| ID | Article | Article ID | Use |
| --- | --- | --- | --- |
| HC-11 | [Set Up, Add, or Unpair a Screen](https://support.optisigns.com/hc/en-us/articles/360016374813-Set-Up-Add-or-Unpair-a-Screen) | `360016374813` | OBS-02 pairing procedure and case sensitivity |
| HC-12 | [Guide for Creating Content with OptiSigns](https://support.optisigns.com/hc/en-us/articles/29792081890323-Guide-for-Creating-Content-with-OptiSigns) | `29792081890323` | OBS-03 cross-check for AVI support |
