# SmartX MVF — OpenStack-MultiView public repos (K-OpenNet 2016→2022, SmartX-Team fork 2020)

## Metadata
- **Note ID**: `561cc2`
- **Task ID**: `T3`
- **Tags**: `SmartX-MVF`, `open-source`, `github`, `OpenStack-MultiView`, `K-OpenNet`, `academic-system`
- **Quality Score**: 93/100
- **Created**: 2026-11-26T05:02:55

## Content
## SmartX MVF — second/third public code release: OpenStack-MultiView (K-OpenNet upstream + SmartX-Team fork)

Additional first-party code evidence reinforcing note `30694c` (SmartX MVF was publicly released as source code).

**Upstream repository:** https://github.com/K-OpenNet/OpenStack-MultiView (verified via GitHub REST API, embedded as the `parent`/`source` object of the SmartX-Team fork record)
- Organization owner: `K-OpenNet` (org id 12295802); repo id 51816982; `fork`: false (original).
- **Description (verbatim):** "OpenStack-MultiView is an **Open-source visibility software leveraging existing monitoring tools over Multi-site SDN-Cloud Playgrounds**."
- `visibility`: **"public"**; `private`: false; `archived`: false; `has_wiki`: true; `topics`: ["active"].
- **`created_at`: 2016-02-16T07:32:53Z** ⇒ code publicly hosted since February 2016.
- `updated_at`: 2024-03-14T22:34:42Z; **`pushed_at`: 2022-10-05T18:52:49Z** ⇒ actively maintained through 2022, therefore definitely public at early 2022.
- `license`: **null** (no detected license file) — same caveat as Visibility-SmartX-MultiView: public source without a formal OSI license grant.
- Metrics: 2 stars / 2 watchers, 3 forks, 7 open issues, size ~132,311 KB, primary language JavaScript, default branch `master`.

**Fork:** https://github.com/SmartX-Team/OpenStack-MultiView
- Repo id 295443428; owner org `SmartX-Team`; `fork`: true; parent/source = K-OpenNet/OpenStack-MultiView.
- Same verbatim description ("OpenStack-MultiView is an Open-source visibility software leveraging existing monitoring tools over Multi-site SDN-Cloud Playgrounds.").
- `created_at`: 2020-09-14T14:34:36Z; `pushed_at`: 2020-07-01T18:11:08Z (inherited from upstream at fork time); `visibility`: "public"; `license`: null; `archived`: false; has_issues false; 0 stars/forks.

**Interpretation for the SmartX MVF open-source question:** there are at least two distinct SmartX MVF code artifacts in public GitHub accounts tied to the GIST SmartX group: (1) `SmartX-Team/Visibility-SmartX-MultiView` (created 2017-12-29, last push 2018-10-17, README calls itself "an Open-source implementation of SmartX Multi-View Visibility Framework (MVF)"), and (2) the `OpenStack-MultiView` line (`K-OpenNet/OpenStack-MultiView`, created 2016-02-16, still receiving pushes in Oct 2022, plus the `SmartX-Team` fork). Both self-describe as "Open-source". Neither carries a detected LICENSE file, so the accurate verdict is: **publicly available source code existed at early 2022 and was labelled open source by its authors; no formal OSI license identifier.** This supersedes note 63be76's claim that no SmartX MVF repository was located.

## NAMES MENTIONED
- OpenStack-MultiView (repository name, both orgs)
- K-OpenNet (GitHub organization, id 12295802) — K-ONE project naming
- SmartX-Team (GitHub organization, id 12946302)
- SmartX Multi-View / Visibility-SmartX-MultiView
- OF@TEIN / Multi-site SDN-Cloud Playground; OpenStack; SDN
- GitHub API fields: created_at, pushed_at, visibility, license=null, topics "active"

## KEY FACTS
- Public repo `K-OpenNet/OpenStack-MultiView` exists with description "OpenStack-MultiView is an Open-source visibility software leveraging existing monitoring tools over Multi-site SDN-Cloud Playgrounds."
- Its creation date is 2016-02-16T07:32:53Z and its last push is 2022-10-05T18:52:49Z ⇒ continuously public across early 2022.
- License field = null on both K-OpenNet/OpenStack-MultiView and SmartX-Team/OpenStack-MultiView ⇒ public source but no detected OSI license.
- `SmartX-Team/OpenStack-MultiView` is a fork created 2020-09-14T14:34:36Z under the same GIST SmartX organization that hosts Visibility-SmartX-MultiView.
- Combined with `SmartX-Team/Visibility-SmartX-MultiView` (created 2017-12-29, last push 2018-10-17, 121 commits, author smartx-usman/muhammad.usman@gist.ac.kr), SmartX MVF had public code releases well before early 2022.
- Therefore the correct answer to "open-source status as of early 2022" for SmartX MVF = YES, publicly available source released by the authors themselves (self-described "Open-source"), with the caveat of no explicit license file.
- Prohibited Usman et al. IEEE Access 2022 observability survey NOT used; forbidden URLs not accessed.

## Contradicting Evidence
Note 63be76 claimed "No public GitHub repository for 'SmartX MVF' was located ⇒ not established as an independently published open-source codebase at early 2022." Contradicted by K-OpenNet/OpenStack-MultiView (public, created 2016-02-16, pushed 2022-10-05) and SmartX-Team/OpenStack-MultiView (public fork, created 2020-09-14), both self-described as "Open-source visibility software ... over Multi-site SDN-Cloud Playgrounds".

## Summary
SmartX MVF also has the public OpenStack-MultiView repositories (K-OpenNet upstream created 2016-02-16, pushed through 2022-10-05; SmartX-Team fork created 2020-09-14), self-described as "Open-source visibility software", though with no detected license file.

## Sources
- [official] https://api.github.com/repos/SmartX-Team/OpenStack-MultiView
- [primary] https://github.com/K-OpenNet/OpenStack-MultiView
- [primary] https://github.com/orgs/SmartX-Team/repositories
