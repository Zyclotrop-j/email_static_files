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
The HTML pages are maintained in `src/` and copied into the generated site.
The ZIP contains:

- `index.html` (contact form and Imprint; required at the root of a Stalwart Application bundle)
- `contact.html` (contact form and Imprint, retained for direct links)
- `contact.css` and `contact.js` (same-origin contact form assets)
- `stalwart-app.json` (the root manifest required by Stalwart 1.0+)
- `.well-known/security.txt`
- `bimi.svg`
- `bimi-record.txt` with the DNS TXT record to publish

The BIMI record points to the generated public `bimi.svg` URL. Serve
`security.txt` at the generated `/.well-known/security.txt` URL. The app ID is
derived from the configured domain; set `stalwart_app_version` in `site.json`
and bump it when publishing an updated Stalwart application bundle. The
`Expires` date is set to one year after each build.

## GitHub Actions

In the repository's **Settings → Pages**, set the source to **GitHub Actions**.
Push to the default branch or run **Build static resources** from the Actions
tab. The workflow publishes `dist/` to GitHub Pages; its public URL appears in
the workflow summary.

Use the hosted files directly, without downloading the ZIP:

- `/` (contact form and Imprint)
- `/contact.html` (contact form and Imprint, retained for direct links)
- `/.well-known/security.txt`
- `/bimi.svg`
- `/bimi-record.txt`
- `/stalwart-static-resources.zip` (optional bundle)

For this repository, the ZIP's stable URL is
<https://zyclotrop-j.github.io/email_static_files/stalwart-static-resources.zip>.
The workflow summary also shows the exact URL after deployment.

The contact form submits URL-encoded fields to the domain-root `/form` endpoint
and expects a JSON response with `data.success` set to `true`. Configure that
endpoint on the hosting domain; a static GitHub Pages deployment does not
provide a form handler. Its CSP permits only same-origin scripts, styles,
connections, and form submissions. If setting an HTTP CSP header, allow
`'self'` in `script-src`, `style-src`, `connect-src`, and `form-action`.

The generated security.txt and BIMI DNS record use the Pages URL, including the
repository path for project sites. For local builds, those URLs default to the
domain in `site.json`.
