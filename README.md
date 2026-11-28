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

Push to `main` or run **Build static resources** from the Actions tab. Download
the `stalwart-static-resources` artifact from the completed workflow run.
