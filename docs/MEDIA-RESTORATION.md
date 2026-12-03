# ORC-P05 — media restoration

The owner-uploaded WebP is stored unchanged at public/brand/orchidhr-logo.webp.
SHA-256: 344921692eda0debc79401b1a086033018e88a582ca21db6fc67dbb762ec4e1a.
The build uses this exact original on all static and backend portal pages.
The current site's full-resolution WebP has a different SHA-256 and is not substituted for the supplied file.

The media restoration workflow archives source-confirmed images from the public homepage as locally served, proportionally resized WebP derivatives. Client images must be in the original Our Clients section and match the observed filename allowlist. No client identities are guessed. The contact-sheet artifact supports review of logo identities and image licensing. Photographs are stock imagery already used on the live site, not representations of OrchidHR employees. Production permission and all missing article/other media remain separate release gates. A previously published payroll photo returns 404 and is not reused.

Run python scripts/build_site.py, python scripts/check_site.py and python scripts/check_media.py to validate integrity and paths.
