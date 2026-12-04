# ORC-01 — Public content and asset inventory

Status: initial inventory committed; full capture not certified.

Source: https://orchidhr.co.ke/ (reviewed 2026-12-01). No legacy database export is available per project owner. The public site is the content baseline, not evidence of access to historical applications or administrative records.

## Captured
- Company positioning, founding year, differentiators and reported impact.
- Nine service routes and substantive service summaries, including payroll and manpower packages and recruitment models.
- Main navigation, legacy page URLs, article and vacancy examples, two conflicting published telephone numbers, and the existing logo URL.

## Local capture
From the repository root, with Python 3.9+:
```sh
python3 scripts/inventory_public_site.py --max-pages 100 --delay 1.5
```
This bounded GET-only crawler respects robots.txt, refuses external hosts and redirects, discovers same-site links and image references, and stores HTML snapshots, hashes, titles and metadata locally under ignored .capture/. It does not download all referenced assets, submit forms, authenticate, or recover database records. Review failures and remaining URLs; manually check pagination and sitemaps. Do not commit unreviewed raw snapshots, personal records or confidential information.

## Acceptance gates
- Verify all navigation, job archives and individual articles, including historic URLs and pagination; record unreachable pages.
- Recover approved logo master, brand colours, licensed images, client logos and permission for testimonials; do not use mockup logo as the official brand.
- Reconcile public contact numbers, form destinations, statistics and industry scope with management.
- Preserve published URLs or define individual permanent redirects; verify titles, canonical URLs and descriptions.
- Review content and assets for approval before public release. Vacancy status and deadlines must be checked before publication.
- Confirm privacy notice, application consent and secure data storage before enabling forms. No personal applicant data in Git.
- Review public capture manifest and test the crawler before declaring this phase complete.

## Next
ORC-02: derive brand tokens from approved assets; create typography, colour and accessibility standards. ORC-03: site architecture and visual components. No changes to production hosting, DNS or email in this phase.
