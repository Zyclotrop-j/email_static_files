#!/usr/bin/env python3
import json
import os
import re
import shutil
import zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlparse
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"


def fail(message):
    raise SystemExit(f"Build error: {message}")


def main():
    try:
        config = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        fail(f"cannot read site.json: {error}")

    if not isinstance(config, dict):
        fail("site.json must contain a JSON object")
    domain = config.get("domain", "")
    contact = config.get("security_contact", "")
    if not isinstance(domain, str) or not re.fullmatch(
        r"(?=.{1,253}$)(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)+[A-Za-z]{2,}",
        domain,
    ):
        fail("site.json domain must be a hostname such as example.com")
    app_version = config.get("stalwart_app_version", "1.0.0")
    if not isinstance(app_version, str) or not re.fullmatch(
        r"\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?", app_version
    ):
        fail("stalwart_app_version must be a semantic version such as 1.0.0")
    if not isinstance(contact, str) or any(char.isspace() for char in contact):
        fail("security_contact must be a mailto: or https: URL")
    parsed_contact = urlparse(contact)
    valid_mailto = (
        parsed_contact.scheme == "mailto"
        and "@" in parsed_contact.path
        and not parsed_contact.query
        and not parsed_contact.fragment
    )
    valid_https = (
        parsed_contact.scheme == "https"
        and bool(parsed_contact.netloc)
        and bool(parsed_contact.path)
    )
    if not (valid_mailto or valid_https):
        fail("security_contact must be a mailto: address or absolute https: URL")

    public_base_url = os.environ.get("PUBLIC_BASE_URL", f"https://{domain}").rstrip("/")
    parsed_base_url = urlparse(public_base_url)
    if (
        parsed_base_url.scheme != "https"
        or not parsed_base_url.netloc
        or parsed_base_url.query
        or parsed_base_url.fragment
    ):
        fail("PUBLIC_BASE_URL must be an absolute https: URL without query or fragment")

    logo_path = ROOT / "src" / "bimi.svg"
    try:
        svg_root = ET.parse(logo_path).getroot()
    except (OSError, ET.ParseError) as error:
        fail(f"cannot parse src/bimi.svg: {error}")
    if (
        svg_root.tag != "{http://www.w3.org/2000/svg}svg"
        or svg_root.get("version") != "1.2"
        or svg_root.get("baseProfile") != "tiny-ps"
        or svg_root.find("{http://www.w3.org/2000/svg}title") is None
    ):
        fail("src/bimi.svg must be SVG Tiny 1.2 PS and include a title")

    expires = (datetime.now(timezone.utc) + timedelta(days=365)).strftime(
        "%Y-%m-%dT%H:%M:%SZ"
    )
    security_txt = (
        f"Contact: {contact}\n"
        f"Expires: {expires}\n"
        f"Canonical: {public_base_url}/.well-known/security.txt\n"
    )
    bimi_url = f"{public_base_url}/bimi.svg"

    if DIST.exists():
        shutil.rmtree(DIST)
    well_known = DIST / ".well-known"
    well_known.mkdir(parents=True)
    (well_known / "security.txt").write_text(security_txt, encoding="utf-8")
    shutil.copyfile(logo_path, DIST / "bimi.svg")
    app_manifest = {
        "id": f"static-resources-{domain.lower().replace('.', '-')}",
        "version": app_version,
    }
    (DIST / "stalwart-app.json").write_text(
        json.dumps(app_manifest, indent=2) + "\n", encoding="utf-8"
    )
    (DIST / "bimi-record.txt").write_text(
        f"v=BIMI1; l={bimi_url};\n", encoding="utf-8"
    )
    (DIST / "index.html").write_text(
        """<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Stalwart static resources</title>
  </head>
  <body>
    <h1>Stalwart static resources</h1>
    <ul>
      <li><a href=".well-known/security.txt">security.txt</a></li>
      <li><a href="bimi.svg">BIMI SVG</a></li>
      <li><a href="stalwart-app.json">Stalwart application manifest</a></li>
      <li><a href="bimi-record.txt">BIMI DNS record</a></li>
      <li><a href="stalwart-static-resources.zip">ZIP bundle</a></li>
    </ul>
  </body>
</html>
""",
        encoding="utf-8",
    )

    archive = DIST / "stalwart-static-resources.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as bundle:
        bundle.write(DIST / "index.html", "index.html")
        bundle.write(well_known / "security.txt", ".well-known/security.txt")
        bundle.write(DIST / "bimi.svg", "bimi.svg")
        bundle.write(DIST / "stalwart-app.json", "stalwart-app.json")
        bundle.write(DIST / "bimi-record.txt", "bimi-record.txt")
    print(f"Built {archive.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
