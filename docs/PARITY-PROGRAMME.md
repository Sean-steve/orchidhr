# ORC-P01 through ORC-P12 — parity implementation and release control

**Staging only. No production domain, DNS, mail, private records or current applications changed.**

## Public preview
Run `python3 scripts/build_site.py && python3 scripts/check_site.py && python3 scripts/check_parity.py`.
The preview has 31 pages: nine expanded service pages, commercial packages, homepage benefits and competitive advantages, expanded company messaging, ten vacancy summaries at source paths, two legacy landing routes and one featured editorial route. Published deadlines are evaluated at build time. The complete live professional and casual job boards, original vacancy descriptions and application forms, articles and enquiry channels remain authoritative. Do not treat this limited archive as the full migration. The support widget is navigation, not live chat.

## Backend staging
Chosen architecture: Python/Django 5.2 with PostgreSQL 17, same-origin forms, Django admin, separate permission groups, a notification outbox and a private database-backed scanned CV blob. The public static site remains dependency-free. GitHub Pages cannot execute the backend. Application and enquiry submission is off by default and must remain off until approval. The Compose preview exposes only a loopback port. Never connect it to the existing mail database or services.
```sh
cp .env.example .env
# Generate strong unique secrets, choose staging database and configure hosts.
docker compose -f compose.staging.yml up -d --build
docker compose -f compose.staging.yml exec web python manage.py setup_roles
docker compose -f compose.staging.yml exec web python manage.py import_public_content
docker compose -f compose.staging.yml exec web python manage.py createsuperuser
```
Access through an authenticated HTTPS staging proxy. Configure secure cookies, CSRF origins, rate limiting, body size, worker limits and admin access restrictions. Provision current ClamAV signatures, test real PDF/DOC/DOCX handling and scanner failure; current integration tests mock scanning. Provide the approved privacy notice and retention/deletion process, dedicated database roles and encrypted backup/restore. The Compose network is internal; configure tightly scoped SMTP egress before enabling notification delivery. Schedule the notification command and monitor retries; SMTP is at-least-once, not exactly-once. Pin resolved dependencies and image digests for release. No real applicant data in Git or test environments.

## Archive and media work
Run the existing public inventory locally, review the manifest, paginate all public archives and record missing routes, asset hashes, page titles and canonical metadata. Verify the actual source paths before permanent redirects. Preserve raw captures outside Git under .capture. Store the exact supplied 638×214 WebP at public/brand/orchidhr-logo.webp; current preview uses an optimised cropped derivative. Obtain approved client logos, original photos and editorial images, their usage rights, alt text and local assets. Do not fabricate missing clients, vacancies, testimonials or article bodies. Import complete, approved public content into CMS as drafts; publish only confirmed vacancies and articles.

## SEO and release gates
Known routes are rebuilt, not blanket redirected. Review every original indexed URL, canonical, title, description and redirect mapping, including pagination, attachments and individual vacancies/articles. Preserve analytics only with authorised tracking configuration and privacy consent. Generate the final canonical sitemap only after the domain and content inventory are approved. Noindex remains in place for both preview implementations.
`python scripts/check_parity.py --release` intentionally fails until each gate in content/release-gates.json is marked certified with concrete evidence. Do not bypass it. A release requires browser/mobile/accessibility and security checks, all functional journeys including staff workflow and real notification delivery, data retention, restore rehearsal, management signoff, deployment and rollback plan. The static preview may be updated without production activation.
