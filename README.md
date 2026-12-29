# texposit-api-demo

Drive a [TeXposit](https://texposit.com) project from your own code. TeXposit is a collaborative LaTeX editor, and its external API lets a script do over plain HTTP what you would otherwise do by hand. `demo.py` is a short, readable walkthrough of that API, meant to be copied from when you build a tool, a CI job or an import script.

## What it shows

- Registering an app and getting a user's consent for a bearer token
- Listing and creating projects
- Listing and reading files, applying a search-and-replace edit
- Creating a folder and uploading an asset
- Adding, listing and deleting a comment
- Reading a file's history
- Compiling and downloading the PDF
- Creating a public view link

## Requirements

Python 3, [`requests`](https://pypi.org/project/requests/) (the only dependency) and a TeXposit account.

## Quick start

```sh
git clone https://github.com/orient-labs/texposit-api-demo.git
cd texposit-api-demo
pip install -r requirements.txt
python3 demo.py
```

With no token set, the script registers itself and prints a consent link. Open it, sign in and approve access. Then export the token you are shown and run it again:

```sh
export TEXPOSIT_TOKEN=<the token>
python3 demo.py
```

The second run creates a project called "API Demo Project" and works through the list above. The PDF is saved to `demo-output.pdf` if the compile succeeds. The project and its public view link stay in your account unless you ask for cleanup:

```sh
python3 demo.py --cleanup
```

## How it works

Every request goes to `<server>/api/external` with an `Authorization: Bearer <token>` header. The `call()` helper in `demo.py` prints each request and response, and stops at the first unexpected status. For example, the targeted edit is one `POST /projects/<uuid>/edits`:

```json
{"edits": [{"file": "main.tex", "type": "replace",
            "search": "Project Title", "replace": "Written via the TeXposit API"}]}
```

This is a reference implementation, not a library. The full list of endpoints and parameters is in the [API reference (OpenAPI)](https://texposit.com/api-reference).

### Pointing at a local dev instance

```sh
export TEXPOSIT_URL=http://localhost:8080
```

### License

MIT, see [LICENSE](LICENSE).

**Community:** [Discord](https://discord.gg/fxxFGV2YuM) · [X](https://x.com/orient_labs) · [X 日本語](https://x.com/orient_labs_jp) · [Bluesky](https://bsky.app/profile/orientlabs.bsky.social) · [LinkedIn](https://www.linkedin.com/company/orientlabs/) · [GitHub](https://github.com/orient-labs) · [Zenn](https://zenn.dev/orient)
