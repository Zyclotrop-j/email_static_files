# Stalwart static resources

Builds a ZIP containing a domain-specific `security.txt` and a BIMI SVG for
hosting alongside Stalwart or on a static web server.

## Configure

Edit [`site.json`](site.json) with your domain and security contact, then replace
[`src/bimi.svg`](src/bimi.svg) with your own BIMI logo. The included SVG is only
a sample. Use an SVG Tiny 1.2 PS logo that meets the BIMI requirements; the
build checks the basic SVG format but is not a full BIMI validator.

## Build

Run locally with Python 3:

```sh
python3 scripts/build.py
```

The output is written to `dist/` and `dist/stalwart-static-resources.zip`.
The ZIP contains:

- `.well-known/security.txt`
- `bimi.svg`
- `bimi-record.txt` with the DNS TXT record to publish

The BIMI record points to
`https://default._bimi.<your-domain>/.well-known/bimi.svg`; serve the SVG at
that URL. Serve `security.txt` at `https://<your-domain>/.well-known/security.txt`.
The generated security contact and URLs use the domain in `site.json`. The
`Expires` date is set to one year after each build.

## GitHub Actions

In the repository's **Settings → Pages**, set the source to **GitHub Actions**.
Push to the default branch or run **Build static resources** from the Actions
tab. The workflow publishes `dist/` to GitHub Pages; its public URL appears in
the workflow summary.

Use the hosted files directly, without downloading the ZIP:

- `/.well-known/security.txt`
- `/bimi.svg`
- `/bimi-record.txt`
- `/stalwart-static-resources.zip` (optional bundle)

For this repository, the ZIP's stable URL is
<https://zyclotrop-j.github.io/email_static_files/stalwart-static-resources.zip>.
The workflow summary also shows the exact URL after deployment.

The generated security.txt and BIMI DNS record use the Pages URL, including the
repository path for project sites. For local builds, those URLs default to the
domain in `site.json`.
