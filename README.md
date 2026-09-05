# texposit-api-demo

A minimal, guided walkthrough of the [TeXposit](https://texposit.com) external
API: register an app, get a user's consent, then create a project and read,
edit, comment on, compile, and download a PDF from it — all over plain HTTP.

Full API reference (OpenAPI): https://texposit.com/api-reference

## Setup

```sh
pip install -r requirements.txt
cp .env.example .env
```

## Usage

First run, with no token set, registers this demo app and prints a consent
link:

```sh
python3 demo.py
```

Open the link, sign in, and approve access. You'll be shown a bearer token —
put it in `.env` (or export it directly) and re-run:

```sh
export TEXPOSIT_TOKEN=<the token>
python3 demo.py
```

This walks through the API end to end: creates a scratch project, writes and
reads a file, applies a targeted edit, uploads an asset, adds and deletes a
comment, checks history, compiles, and (if the compile succeeds) downloads
the resulting PDF to `demo-output.pdf`. Every step prints the request it made
and the response it got back.

Pass `--cleanup` to delete the scratch project when the script finishes:

```sh
python3 demo.py --cleanup
```

### Pointing at a local dev instance

```sh
export TEXPOSIT_URL=http://localhost:8080
```

## What this is (and isn't)

This is a reference implementation, not a library — the whole point is that
`demo.py` is short enough to read top to bottom and copy from. It has one
dependency (`requests`) and no framework. For the full endpoint/parameter
reference, see the OpenAPI spec linked above.

### License

MIT — see [LICENSE](LICENSE).
