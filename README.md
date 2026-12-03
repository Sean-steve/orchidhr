# OrchidHR website redevelopment

A static, responsive staging implementation of the OrchidHR Outsourcing public website. Built from the existing public content inventory, using Python 3.12+ and plain HTML, CSS and JavaScript. No database, paid CMS or frontend dependency installation is required for this public-site phase.

## Local preview

```sh
python3 scripts/build_site.py
python3 scripts/check_site.py
python3 -m http.server 8080 --directory dist
```

Open http://localhost:8080/. The build creates 18 pages including nine dedicated service routes, company information, industries, careers, insights, contact and quote. The staging site deliberately blocks indexing. All internal links are relative so it can be served from a staging subpath.

## Brand and content

- Original owner-supplied logo artwork is used via a locally stored cropped, resized PNG preview derivative. Place the supplied exact WebP at `public/brand/orchidhr-logo.webp` to use the full original automatically. The derivative is not an official master.
- Design tokens use the sampled sage and grey-green palette with deep forest, white and charcoal.
- Hero photography references an existing public website image; archive the approved licensed original locally before release.
- Content and legacy routes derive from `content/source-inventory.json`; management must approve wording, metrics, industries and contact details.
- Career and article routes link to the existing live site; they are not migrated archives. Quote enquiries open an email client rather than pretending to submit to a backend.
- No candidate records or CVs are stored. No production deployment, DNS or mail changes.

## Next

Complete the source archive and media approval, implement a secure CMS and recruitment backend (PostgreSQL, authentication, private file storage and enquiry delivery), validate privacy and consent, complete accessibility/browser testing, preserve legacy URLs, and obtain approval before enabling production indexing or deployment.
