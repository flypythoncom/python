# Repository-to-website operating model

The repository and flypython.com should form one user journey without becoming
duplicate websites.

## Value split

| Layer | User value | Owns |
| --- | --- | --- |
| GitHub repository | Inspect, run, verify, reuse, and contribute | Source guides, playbooks, examples, templates, catalog records, tests, and manifests |
| flypython.com | Discover the right path and continue learning | Presentation, search, navigation, newsletter, progress, and live offers |

The website consumes a pinned repository commit. A website-only editorial copy
must not become a second source of truth.

## Funnel

1. A visitor lands on a README, guide, example, or search result.
2. The visitor completes a small useful outcome in the repository.
3. One contextual call to action offers the next step on flypython.com.
4. The website may invite an email subscription after delivering useful
   content, not before.
5. A paid offer may appear only when its scope, price, delivery, support, and
   refund behavior are live and verifiable.

Good calls to action continue the current task: a guided learning path after a
guide, related tools after an example, or reviewed updates after Project Radar.
Avoid generic banners, repeated marketing copy, and links to placeholder pages.

## Attribution and acceptance

The dedicated `/from-github` landing route is now in production. Repository
calls to action may link to that route when attribution matters, while generic
“continue learning” links may still use the site root. The English README's
“continue on flypython.com” calls to action link `/from-github`; the Chinese
README keeps the site root until that route has a Chinese version, so Chinese
readers do not land on an English-only page. Badges and navigation links stay
on the site root. Re-verify the custom domain after each website release.
Measure, at minimum:

- repository link clicks by source document;
- landing-page engagement with a learning path;
- newsletter opt-ins attributed to the repository;
- requests for a clearly defined service or product;
- confirmed payments and completed delivery, kept separate from registrations
  or pricing-page views.

Do not treat stars, traffic, email signups, a checkout route, or a deploy log as
paid-demand evidence. Review the funnel monthly and remove calls to action that
do not help visitors take a useful next step.

## Repository release status

The package version is `0.1.3`. The retroactive `v0.1.2` tag points to the
original 0.1.2 release commit, and `v0.1.3` names the release containing the
three additional EN+ZH courses plus the follow-up verifier and bilingual
content fixes. The exact tag SHAs and release notes live in the repository
CHANGELOG. FlyPython.com builds from an exact commit pinned on the website
side, so `master` can be ahead of what the site serves. A pinned, served
commit proves release delivery, not learner outcomes or paid demand; the
website's payment and email operations still have separate acceptance gates.

## Free data analysis practice

[Practice](../practice/data-analysis/README.md) owns the bilingual lesson and assignment text, teaching instructions, public cases, local file checks and an account-free CLI. It builds on the existing order exercise and capstone. It creates no additional badge or claim contract.

Edit the sources here and run `make practice`, then `make check`. The generated `practice/data-analysis/manifest.json` lists the reviewed inputs and SHA-256 digests. Keep the original course files in their own folders. The website imports these files from one content commit, compares shared files to its course bundles and generates the public Skill, downloads and course text. A new public commit takes effect on the website only after its content pin is updated and a build is deployed.

Authentication, online progress, submission transport, grading keys, credits and paid material belong to the website. No learner files, tokens, production data or private answer tables belong here. A local check reports file evidence. It never issues credit.
