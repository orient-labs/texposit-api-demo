#!/usr/bin/env python3
"""A guided walkthrough of the TeXposit external API.

Run it once with no token to register this demo app and get a consent link:

    python3 demo.py

Approve the link in your browser, paste the token it shows you into a
`.env` file (copy `.env.example`) or export it directly:

    export TEXPOSIT_TOKEN=...
    python3 demo.py

With a token set, the script creates a small scratch project and walks
through most of the API surface end to end: writing and reading files,
applying a targeted edit, commenting, checking history, compiling, and
downloading the resulting PDF. Every step prints the request it made and
the response it got back, so you can follow along.

Full endpoint reference: https://texposit.com/api-reference
"""
import os
import sys

import requests

TEXPOSIT_URL = os.environ.get("TEXPOSIT_URL", "https://app.texposit.com")
TEXPOSIT_TOKEN = os.environ.get("TEXPOSIT_TOKEN")
APP_SLUG = "texposit-api-demo"
APP_NAME = "TeXposit API Demo"

API = f"{TEXPOSIT_URL}/api/external"


def step(title):
    print(f"\n--- {title} ---")


def call(method, path, **kwargs):
    """Makes one API call, printing the request and response, and raises on
    an unexpected status so the walkthrough stops at the first surprise
    rather than piling up confusing follow-on errors."""
    url = f"{API}{path}"
    headers = kwargs.pop("headers", {})
    if TEXPOSIT_TOKEN:
        headers["Authorization"] = f"Bearer {TEXPOSIT_TOKEN}"
    ok_statuses = kwargs.pop("ok", (200, 201))

    print(f"{method} {path}")
    resp = requests.request(method, url, headers=headers, timeout=30, **kwargs)

    try:
        body = resp.json()
    except ValueError:
        body = f"<{len(resp.content)} bytes, content-type: {resp.headers.get('Content-Type')}>"
    print(f"  -> {resp.status_code} {body}")

    if resp.status_code not in ok_statuses:
        raise SystemExit(f"Unexpected status {resp.status_code} from {method} {path}")
    return resp


def register_and_explain_consent():
    step("Registering this demo app")
    call("POST", "/apps/register", json={"slug": APP_SLUG, "name": APP_NAME}, ok=(200, 201))

    consent_url = f"{TEXPOSIT_URL}/integrations/authorize?app={APP_SLUG}&scope=read_write"
    print(
        "\nNo TEXPOSIT_TOKEN set. Open this link, sign in, and approve access:\n"
        f"\n    {consent_url}\n\n"
        "You'll be shown a bearer token. Set it and re-run:\n\n"
        "    export TEXPOSIT_TOKEN=<the token>\n"
        "    python3 demo.py\n"
    )


def run_walkthrough():
    step("Who am I?")
    call("GET", "/whoami")

    step("Listing existing projects")
    call("GET", "/projects")

    step("Creating a scratch project")
    project = call("POST", "/projects", json={"name": "API Demo Project"}).json()
    project_uuid = project["uuid"]
    print(f"  created project {project_uuid}")

    step("Reading the project's metadata")
    call("GET", f"/projects/{project_uuid}")

    step("Listing its files")
    call("GET", f"/projects/{project_uuid}/files")

    step("Reading main.tex")
    main_tex = call("GET", f"/projects/{project_uuid}/file", params={"path": "main.tex"}).json()
    print(f"  content is {len(main_tex['content'])} characters")

    step("Applying a targeted edit")
    call(
        "POST",
        f"/projects/{project_uuid}/edits",
        json={
            "edits": [
                {
                    "file": "main.tex",
                    "type": "replace",
                    "search": "Project Title",
                    "replace": "Written via the TeXposit API",
                }
            ]
        },
    )

    step("Creating a folder")
    call("POST", f"/projects/{project_uuid}/folder", json={"path": "figures"})

    step("Uploading an asset")
    call(
        "POST",
        f"/projects/{project_uuid}/asset",
        files={"file": ("note.txt", b"Uploaded by the API demo.\n", "text/plain")},
    )

    step("Adding a comment")
    comment = call(
        "POST",
        f"/projects/{project_uuid}/comments",
        json={
            "filename": "main.tex",
            "text": "Left here by the API demo.",
            "start_line": 1,
            "start_col": 0,
            "end_line": 1,
            "end_col": 0,
        },
    ).json()

    step("Listing comments")
    call("GET", f"/projects/{project_uuid}/comments")

    step("Deleting that comment")
    call("DELETE", f"/projects/{project_uuid}/comments/{comment['uuid']}")

    step("Checking main.tex's history")
    call("GET", f"/projects/{project_uuid}/history", params={"path": "main.tex"})

    step("Compiling the project")
    compile_result = call(
        "POST", f"/projects/{project_uuid}/compile", ok=(200, 422)
    ).json()

    if compile_result.get("status") == "success":
        step("Downloading the compiled PDF")
        pdf = call("GET", f"/projects/{project_uuid}/pdf")
        out_path = "demo-output.pdf"
        with open(out_path, "wb") as f:
            f.write(pdf.content)
        print(f"  saved to {out_path}")
    else:
        print("\n  Compile failed (see log above) -- skipping the PDF download step.")

    step("Creating a public view link")
    call("POST", f"/projects/{project_uuid}/share_link", json={"mode": "view"})

    if "--cleanup" in sys.argv:
        step("Cleaning up: deleting the scratch project")
        call("DELETE", f"/projects/{project_uuid}")
    else:
        print(
            f"\nDone. Project {project_uuid} was left in place -- "
            "re-run with --cleanup to delete it, or open it in TeXposit."
        )


if __name__ == "__main__":
    if not TEXPOSIT_TOKEN:
        register_and_explain_consent()
    else:
        run_walkthrough()
