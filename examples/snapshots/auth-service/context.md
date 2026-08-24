# Extractum context graph — auth-service

**Domain:** `software`  stance=`ok`
**Net:** 128 nodes · 293 edges · backend `extractum`

## How to read this

This is the complete net. Each node below is one section: id, kind/family/label, source/stance, text, then its outgoing edges. `neighbors: _(none)_` means no edges **out** — something may still point in.

**Ids are addresses.** Read them before you traverse:

```text
page:<path>#L<a>-<b>    path and line range — open the file directly
page:<path>#p<n>        page n of an image or PDF
page:<path>#L<a>-<b>    also a FASTA record (header + measured bases)
web:<source>:<id>       peripheral / validation (degree 3, not a project file)
morpheme:<rule>:<stem>  the word, and the rule that found it
visual:<slug>:…         asset path with non-alphanumerics as `_`
file:<path> · path:<path> · policy:<name> · domain:<label>
symbol:<path>:<qualname>  a definition — open path at that name
entry:<name> · package:<name> · cycle:<n>
```

Do not start from RAG or PageIndex. **Traversals.** Load `.extractum/context_map.md` first — that is the briefing for this project; every explanation in it comes from these files. What a change will touch: `file:*` reverse-`imports` (the predict section). Where a name is defined: `file:*` `defines` → `symbol:*`. What a file imports: `file:*` `imports` → `file:*`. What a function calls: `symbol:*` `calls` → `symbol:*`. Where a term is used: `morpheme:*` `same_morpheme` → page ids. What a file says in order: `file:*` `contains` → page, then `next_page`. What a FASTA file encodes: `file:*` `encodes` → sequence page. What a picture showed: load `.extractum/visual/<asset>/context_map.md` first, then `file:*` `depicts` → page, and `visual:<slug>:world` for the scene.

**Do not misread.** A morpheme is a word, not a topic — `ident:str` and `ident:def` are language, not subject matter. Source lists cap at 6, so corroboration is a floor, not a total. `retrieved` and `same_morpheme` are one fact in two directions, not two witnesses. `insufficient` is a finding with a reason attached — quote it rather than guessing around it.

Cite node `id` values as evidence. Do not invent why a line exists; silent git records and unlabeled images are `insufficient`. Literature nodes bolster search vocabulary — they are not proof a project file exists. Web nodes validate shared terms — they do not prove sequence identity. Falsifier: not in index / insufficient.

## Families

- families: `knowledge`=6, `taxon`=25, `context`=17, `flow`=80
- kinds: `authority`=1, `policy`=5, `path`=8, `text`=2, `file`=5, `page`=15, `morpheme`=80, `domain`=1, `type`=1, `symbol`=7, `entry`=1, `package`=2

## Mermaid spine

_Graph is large; mermaid omitted so the net is not truncated. Full adjacency is below._

## Net

### `authority:extractum`

- kind: `authority` · family: `knowledge` · label: extractum
- source=`extractum`
- neighbors: _(none)_

### `policy:insufficient-if-silent`

- kind: `policy` · family: `knowledge` · label: insufficient-if-silent
- source=`extractum`
- text: Do not invent why a line exists when the record is silent.
- neighbors:
  - `constrained_by` → `authority:extractum`

### `policy:no-chaos`

- kind: `policy` · family: `knowledge` · label: no-chaos
- source=`extractum`
- text: Do not claim chaos or Lyapunov exponents from git history.
- neighbors:
  - `constrained_by` → `authority:extractum`

### `policy:lit-not-project-history`

- kind: `policy` · family: `knowledge` · label: lit-not-project-history
- source=`extractum`
- text: Literature bolsters search context; it is not evidence a project file exists.
- neighbors:
  - `constrained_by` → `authority:extractum`

### `policy:web-not-observed`

- kind: `policy` · family: `knowledge` · label: web-not-observed
- source=`extractum`
- text: Web hits are peripheral context; they are not observed project files and do not prove sequence identity.
- neighbors:
  - `constrained_by` → `authority:extractum`

### `policy:falsifier-required`

- kind: `policy` · family: `knowledge` · label: falsifier-required
- source=`extractum`
- text: Claims need evidence ids; else falsifier: not in index / insufficient.
- neighbors:
  - `constrained_by` → `authority:extractum`

### `project:root`

- kind: `path` · family: `taxon` · label: auth-service
- source=`extractum`
- text: examples/auth-service
- neighbors:
  - `contains` → `file:pyproject.toml`
  - `contains` → `file:README.md`
  - `contains` → `file:src/authpkg/__init__.py`
  - `contains` → `file:src/authpkg/cli.py`
  - `contains` → `file:src/authpkg/login.py`
  - `contains` → `file:src/authpkg/tokens.py`
  - `contains` → `file:tests/test_login.py`
  - `typed_as` → `domain:software`
  - `contains` → `entry:auth`

### `file:pyproject.toml`

- kind: `text` · family: `context` · label: pyproject.toml
- source=`fs`
- neighbors:
  - `contains` → `page:pyproject.toml#L1-16`

### `path:pyproject.toml`

- kind: `path` · family: `taxon` · label: pyproject.toml
- source=`fs`
- neighbors:
  - `contains` → `file:pyproject.toml`

### `file:README.md`

- kind: `text` · family: `context` · label: README.md
- source=`fs`
- neighbors:
  - `contains` → `page:README.md#L1-10`
  - `contains` → `page:README.md#L11-18`

### `path:README.md`

- kind: `path` · family: `taxon` · label: README.md
- source=`fs`
- neighbors:
  - `contains` → `file:README.md`

### `file:src/authpkg/__init__.py`

- kind: `file` · family: `taxon` · label: src/authpkg/__init__.py
- source=`fs`
- neighbors:
  - `contains` → `page:src/authpkg/__init__.py#L1-4`
  - `imports` → `file:src/authpkg/login.py`
  - `imports` → `file:src/authpkg/tokens.py`

### `path:src/authpkg/__init__.py`

- kind: `path` · family: `taxon` · label: src/authpkg/__init__.py
- source=`fs`
- neighbors:
  - `contains` → `file:src/authpkg/__init__.py`

### `file:src/authpkg/cli.py`

- kind: `file` · family: `taxon` · label: src/authpkg/cli.py
- source=`fs`
- neighbors:
  - `contains` → `page:src/authpkg/cli.py#L1-10`
  - `contains` → `page:src/authpkg/cli.py#L11-25`
  - `imports` → `file:src/authpkg/login.py`
  - `defines` → `symbol:src/authpkg/cli.py:main`

### `path:src/authpkg/cli.py`

- kind: `path` · family: `taxon` · label: src/authpkg/cli.py
- source=`fs`
- neighbors:
  - `contains` → `file:src/authpkg/cli.py`

### `file:src/authpkg/login.py`

- kind: `file` · family: `taxon` · label: src/authpkg/login.py
- source=`fs`
- neighbors:
  - `contains` → `page:src/authpkg/login.py#L1-7`
  - `contains` → `page:src/authpkg/login.py#L8-12`
  - `contains` → `page:src/authpkg/login.py#L13-16`
  - `imports` → `file:src/authpkg/tokens.py`
  - `defines` → `symbol:src/authpkg/login.py:check_password`
  - `defines` → `symbol:src/authpkg/login.py:login`

### `path:src/authpkg/login.py`

- kind: `path` · family: `taxon` · label: src/authpkg/login.py
- source=`fs`
- neighbors:
  - `contains` → `file:src/authpkg/login.py`

### `file:src/authpkg/tokens.py`

- kind: `file` · family: `taxon` · label: src/authpkg/tokens.py
- source=`fs`
- neighbors:
  - `contains` → `page:src/authpkg/tokens.py#L1-12`
  - `contains` → `page:src/authpkg/tokens.py#L13-18`
  - `contains` → `page:src/authpkg/tokens.py#L19-23`
  - `defines` → `symbol:src/authpkg/tokens.py:mint_token`
  - `defines` → `symbol:src/authpkg/tokens.py:verify_token`

### `path:src/authpkg/tokens.py`

- kind: `path` · family: `taxon` · label: src/authpkg/tokens.py
- source=`fs`
- neighbors:
  - `contains` → `file:src/authpkg/tokens.py`

### `file:tests/test_login.py`

- kind: `file` · family: `taxon` · label: tests/test_login.py
- source=`fs`
- neighbors:
  - `contains` → `page:tests/test_login.py#L1-4`
  - `contains` → `page:tests/test_login.py#L5-10`
  - `contains` → `page:tests/test_login.py#L11-12`
  - `imports` → `file:src/authpkg/login.py`
  - `imports` → `file:src/authpkg/tokens.py`
  - `defines` → `symbol:tests/test_login.py:test_login_mints_a_verifiable_token`
  - `defines` → `symbol:tests/test_login.py:test_wrong_password_is_none`
  - `tests` → `file:src/authpkg/login.py`
  - `tests` → `file:src/authpkg/tokens.py`

### `path:tests/test_login.py`

- kind: `path` · family: `taxon` · label: tests/test_login.py
- source=`fs`
- neighbors:
  - `contains` → `file:tests/test_login.py`

### `page:pyproject.toml#L1-16`

- kind: `page` · family: `context` · label: pyproject.toml
- source=`pageindex`
- text: [project] name = "authpkg" version = "0.1.0" description = "Session tokens after a password check." requires-python = ">=3.10" dependencies = []  [project.scripts] auth = "authpkg.cli:main"  [build-system] requires = ["setuptools>=68"] build-backend = "setuptools.build_meta"  [to
- neighbors:
  - `retrieved` → `morpheme:label:auth`
  - `retrieved` → `morpheme:label:authpkg`
  - `retrieved` → `morpheme:label:tokens`
  - `retrieved` → `morpheme:label:src`
  - `retrieved` → `morpheme:label:build`
  - `retrieved` → `morpheme:label:setuptools`
  - `retrieved` → `morpheme:heading:pyproject`
  - `retrieved` → `morpheme:heading:toml`
  - `retrieved` → `morpheme:filename:pyproject`
  - `retrieved` → `morpheme:label:project`
  - `retrieved` → `morpheme:label:session`
  - `retrieved` → `morpheme:label:after`
  - `retrieved` → `morpheme:label:password`
  - `retrieved` → `morpheme:label:check`
  - `retrieved` → `morpheme:label:requires`
  - `retrieved` → `morpheme:label:cli`
  - `retrieved` → `morpheme:label:pyproject`
  - `retrieved` → `morpheme:label:toml`
  - `retrieved` → `morpheme:label:name`
  - `retrieved` → `morpheme:label:version`
  - `retrieved` → `morpheme:label:description`
  - `retrieved` → `morpheme:label:python`
  - `retrieved` → `morpheme:label:">=3`
  - `retrieved` → `morpheme:label:10"`
  - `retrieved` → `morpheme:label:dependencies`
  - `retrieved` → `morpheme:label:scripts`
  - `retrieved` → `morpheme:label:main`
  - `retrieved` → `morpheme:label:system`
  - `retrieved` → `morpheme:label:backend`
  - `retrieved` → `morpheme:label:meta`
  - `retrieved` → `morpheme:label:tool`
  - `retrieved` → `morpheme:label:packages`
  - `retrieved` → `morpheme:label:find`
  - `retrieved` → `morpheme:label:where`

### `page:README.md#L1-10`

- kind: `page` · family: `context` · label: Auth service
- source=`pageindex`
- text: # Auth service  Small login toolkit. Session tokens are minted after a password check.  ```text extractum graph examples/auth-service --no-research ```  Load `.extractum/context_map.md` first. `## predict` says what moves if `tokens.py` changes.
- neighbors:
  - `next_page` → `page:README.md#L11-18`
  - `retrieved` → `morpheme:label:login`
  - `retrieved` → `morpheme:label:auth`
  - `retrieved` → `morpheme:label:tokens`
  - `retrieved` → `morpheme:filename:readme`
  - `retrieved` → `morpheme:label:service`
  - `retrieved` → `morpheme:heading:auth`
  - `retrieved` → `morpheme:heading:service`
  - `retrieved` → `morpheme:label:session`
  - `retrieved` → `morpheme:label:after`
  - `retrieved` → `morpheme:label:password`
  - `retrieved` → `morpheme:label:check`
  - `retrieved` → `morpheme:label:extractum`
  - `retrieved` → `morpheme:label:small`
  - `retrieved` → `morpheme:label:toolkit`

### `page:README.md#L11-18`

- kind: `page` · family: `context` · label: Layout
- source=`pageindex`
- text: ## Layout  - `src/authpkg/login.py` — `login()`, imports `mint_token` - `src/authpkg/tokens.py` — token mint / verify - `src/authpkg/cli.py` — console entry `auth` - `tests/test_login.py` — imports `login`  The filename is not the domain. The README and the `login` / `oauth` page
- neighbors:
  - `retrieved` → `morpheme:label:login`
  - `retrieved` → `morpheme:label:auth`
  - `retrieved` → `morpheme:label:authpkg`
  - `retrieved` → `morpheme:label:tokens`
  - `retrieved` → `morpheme:label:src`
  - `retrieved` → `morpheme:filename:readme`
  - `retrieved` → `morpheme:label:layout`
  - `retrieved` → `morpheme:heading:layout`
  - `retrieved` → `morpheme:label:cli`
  - `retrieved` → `morpheme:label:imports`
  - `retrieved` → `morpheme:label:mint`
  - `retrieved` → `morpheme:label:token`

### `page:src/authpkg/__init__.py#L1-4`

- kind: `page` · family: `context` · label: __init__.py
- source=`pageindex`
- text: from authpkg.login import login from authpkg.tokens import mint_token, verify_token  __all__ = ["login", "mint_token", "verify_token"]
- neighbors:
  - `retrieved` → `morpheme:heading:init`
  - `retrieved` → `morpheme:filename:init`

### `page:src/authpkg/cli.py#L1-10`

- kind: `page` · family: `context` · label: cli.py
- source=`pageindex`
- text: """Console entry for a one-shot login."""  from __future__ import annotations  import argparse import sys  from authpkg.login import login
- neighbors:
  - `next_page` → `page:src/authpkg/cli.py#L11-25`
  - `retrieved` → `morpheme:filename:cli`
  - `retrieved` → `morpheme:heading:cli`

### `page:src/authpkg/cli.py#L11-25`

- kind: `page` · family: `context` · label: def main(argv: list[str] | None = None) -> int:
- source=`pageindex`
- text: def main(argv: list[str] | None = None) -> int:     p = argparse.ArgumentParser(prog="auth")     p.add_argument("user")     p.add_argument("password")     args = p.parse_args(argv)     token = login(args.user, args.password)     if token is None:         sys.stderr.write("login f
- neighbors:
  - `retrieved` → `morpheme:filename:cli`
  - `retrieved` → `morpheme:heading:main`
  - `retrieved` → `morpheme:heading:argv`

### `page:src/authpkg/login.py#L1-7`

- kind: `page` · family: `context` · label: login.py
- source=`pageindex`
- text: """Password check, then a session token."""  from __future__ import annotations  from authpkg.tokens import mint_token
- neighbors:
  - `next_page` → `page:src/authpkg/login.py#L8-12`
  - `retrieved` → `morpheme:filename:login`
  - `retrieved` → `morpheme:heading:login`

### `page:src/authpkg/login.py#L8-12`

- kind: `page` · family: `context` · label: def check_password(user: str, password: str) -> bool:
- source=`pageindex`
- text: def check_password(user: str, password: str) -> bool:     # Demo only — a real store would hash and compare.     return bool(user) and bool(password) and password != "wrong"
- neighbors:
  - `next_page` → `page:src/authpkg/login.py#L13-16`
  - `retrieved` → `morpheme:filename:login`
  - `retrieved` → `morpheme:heading:password`
  - `retrieved` → `morpheme:heading:user`
  - `retrieved` → `morpheme:heading:check`

### `page:src/authpkg/login.py#L13-16`

- kind: `page` · family: `context` · label: def login(user: str, password: str) -> str | None:
- source=`pageindex`
- text: def login(user: str, password: str) -> str | None:     if not check_password(user, password):         return None     return mint_token(user)
- neighbors:
  - `retrieved` → `morpheme:filename:login`
  - `retrieved` → `morpheme:heading:login`
  - `retrieved` → `morpheme:heading:password`
  - `retrieved` → `morpheme:heading:user`
  - `retrieved` → `morpheme:ident:login`

### `page:src/authpkg/tokens.py#L1-12`

- kind: `page` · family: `context` · label: tokens.py
- source=`pageindex`
- text: """Mint and verify opaque session tokens.  A token is not a proof of identity. It is a handle the login path issued. """  from __future__ import annotations  import hashlib import hmac import os
- neighbors:
  - `next_page` → `page:src/authpkg/tokens.py#L13-18`
  - `retrieved` → `morpheme:filename:tokens`
  - `retrieved` → `morpheme:heading:tokens`

### `page:src/authpkg/tokens.py#L13-18`

- kind: `page` · family: `context` · label: def mint_token(user: str, *, secret: str | None = None) -> str:
- source=`pageindex`
- text: def mint_token(user: str, *, secret: str | None = None) -> str:     key = (secret or os.environ.get("AUTH_SECRET") or "dev-only").encode()     digest = hmac.new(key, user.encode(), hashlib.sha256).hexdigest()     return f"{user}.{digest[:24]}"
- neighbors:
  - `next_page` → `page:src/authpkg/tokens.py#L19-23`
  - `retrieved` → `morpheme:heading:token`
  - `retrieved` → `morpheme:heading:user`
  - `retrieved` → `morpheme:filename:tokens`
  - `retrieved` → `morpheme:heading:secret`
  - `retrieved` → `morpheme:heading:mint`

### `page:src/authpkg/tokens.py#L19-23`

- kind: `page` · family: `context` · label: def verify_token(token: str, *, secret: str | None = None) -> bool:
- source=`pageindex`
- text: def verify_token(token: str, *, secret: str | None = None) -> bool:     if "." not in token:         return False     user, _sig = token.split(".", 1)     return hmac.compare_digest(token, mint_token(user, secret=secret))
- neighbors:
  - `retrieved` → `morpheme:heading:token`
  - `retrieved` → `morpheme:ident:token`
  - `retrieved` → `morpheme:filename:tokens`
  - `retrieved` → `morpheme:heading:secret`
  - `retrieved` → `morpheme:ident:verify`
  - `retrieved` → `morpheme:heading:verify`

### `page:tests/test_login.py#L1-4`

- kind: `page` · family: `context` · label: test_login.py
- source=`pageindex`
- text: from authpkg.login import login from authpkg.tokens import verify_token
- neighbors:
  - `next_page` → `page:tests/test_login.py#L5-10`
  - `retrieved` → `morpheme:filename:login`
  - `retrieved` → `morpheme:heading:login`
  - `retrieved` → `morpheme:heading:test`
  - `retrieved` → `morpheme:filename:test`

### `page:tests/test_login.py#L5-10`

- kind: `page` · family: `context` · label: def test_login_mints_a_verifiable_token():
- source=`pageindex`
- text: def test_login_mints_a_verifiable_token():     token = login("ada", "correct")     assert token is not None     assert verify_token(token)
- neighbors:
  - `next_page` → `page:tests/test_login.py#L11-12`
  - `retrieved` → `morpheme:filename:login`
  - `retrieved` → `morpheme:heading:login`
  - `retrieved` → `morpheme:heading:token`
  - `retrieved` → `morpheme:heading:test`
  - `retrieved` → `morpheme:filename:test`
  - `retrieved` → `morpheme:heading:mints`
  - `retrieved` → `morpheme:heading:verifiable`

### `page:tests/test_login.py#L11-12`

- kind: `page` · family: `context` · label: def test_wrong_password_is_none():
- source=`pageindex`
- text: def test_wrong_password_is_none():     assert login("ada", "wrong") is None
- neighbors:
  - `retrieved` → `morpheme:filename:login`
  - `retrieved` → `morpheme:heading:password`
  - `retrieved` → `morpheme:heading:test`
  - `retrieved` → `morpheme:ident:password`
  - `retrieved` → `morpheme:ident:test`
  - `retrieved` → `morpheme:filename:test`
  - `retrieved` → `morpheme:ident:wrong`
  - `retrieved` → `morpheme:heading:wrong`

### `morpheme:filename:login`

- kind: `morpheme` · family: `flow` · label: login
- source=`derived` stance=`ok`
- text: `login` (filename): derived (degree 1) — tokenized the file name from the path on disk; corroborated across 2 independent files. A name is a label chosen by an author, not a description of content.
- neighbors:
  - `same_morpheme` → `page:src/authpkg/login.py#L1-7`
  - `same_morpheme` → `page:src/authpkg/login.py#L8-12`
  - `same_morpheme` → `page:src/authpkg/login.py#L13-16`
  - `same_morpheme` → `page:tests/test_login.py#L1-4`
  - `same_morpheme` → `page:tests/test_login.py#L5-10`
  - `same_morpheme` → `page:tests/test_login.py#L11-12`

### `morpheme:heading:login`

- kind: `morpheme` · family: `flow` · label: login
- source=`derived` stance=`ok`
- text: `login` (heading): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:src/authpkg/login.py#L1-7`
  - `same_morpheme` → `page:src/authpkg/login.py#L13-16`
  - `same_morpheme` → `page:tests/test_login.py#L1-4`
  - `same_morpheme` → `page:tests/test_login.py#L5-10`

### `morpheme:heading:password`

- kind: `morpheme` · family: `flow` · label: password
- source=`derived` stance=`ok`
- text: `password` (heading): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:src/authpkg/login.py#L8-12`
  - `same_morpheme` → `page:src/authpkg/login.py#L13-16`
  - `same_morpheme` → `page:tests/test_login.py#L11-12`

### `morpheme:heading:token`

- kind: `morpheme` · family: `flow` · label: token
- source=`derived` stance=`ok`
- text: `token` (heading): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:src/authpkg/tokens.py#L13-18`
  - `same_morpheme` → `page:src/authpkg/tokens.py#L19-23`
  - `same_morpheme` → `page:tests/test_login.py#L5-10`

### `morpheme:ident:token`

- kind: `morpheme` · family: `flow` · label: token
- source=`observed` stance=`ok`
- text: `token` (ident): observed (degree 0) — read a defined name from the parser's definition node; corroborated across 2 independent files. A definition proves the name exists, not what it is for.
- neighbors:
  - `same_morpheme` → `page:src/authpkg/tokens.py#L19-23`

### `morpheme:heading:user`

- kind: `morpheme` · family: `flow` · label: user
- source=`derived` stance=`ok`
- text: `user` (heading): derived (degree 1) — tokenized a document heading from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:src/authpkg/login.py#L8-12`
  - `same_morpheme` → `page:src/authpkg/login.py#L13-16`
  - `same_morpheme` → `page:src/authpkg/tokens.py#L13-18`

### `morpheme:heading:test`

- kind: `morpheme` · family: `flow` · label: test
- source=`derived` stance=`ok`
- text: `test` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:tests/test_login.py#L1-4`
  - `same_morpheme` → `page:tests/test_login.py#L5-10`
  - `same_morpheme` → `page:tests/test_login.py#L11-12`

### `morpheme:ident:password`

- kind: `morpheme` · family: `flow` · label: password
- source=`observed` stance=`ok`
- text: `password` (ident): observed (degree 0) — read a defined name from the parser's definition node; corroborated across 2 independent files. A definition proves the name exists, not what it is for.
- neighbors:
  - `same_morpheme` → `page:tests/test_login.py#L11-12`

### `morpheme:ident:login`

- kind: `morpheme` · family: `flow` · label: login
- source=`observed` stance=`ok`
- text: `login` (ident): observed (degree 0) — read a defined name from the parser's definition node; corroborated across 2 independent files. A definition proves the name exists, not what it is for.
- neighbors:
  - `same_morpheme` → `page:src/authpkg/login.py#L13-16`

### `morpheme:ident:test`

- kind: `morpheme` · family: `flow` · label: test
- source=`observed` stance=`ok`
- text: `test` (ident): observed (degree 0) — read a defined name from the parser's definition node; a single source, so nothing corroborates it. A definition proves the name exists, not what it is for.
- neighbors:
  - `same_morpheme` → `page:tests/test_login.py#L11-12`

### `morpheme:label:login`

- kind: `morpheme` · family: `flow` · label: login
- source=`derived` stance=`ok`
- text: `login` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-10`
  - `same_morpheme` → `page:README.md#L11-18`

### `morpheme:filename:tokens`

- kind: `morpheme` · family: `flow` · label: tokens
- source=`derived` stance=`ok`
- text: `tokens` (filename): derived (degree 1) — tokenized the file name from the path on disk; a single source, so nothing corroborates it. A name is a label chosen by an author, not a description of content.
- neighbors:
  - `same_morpheme` → `page:src/authpkg/tokens.py#L1-12`
  - `same_morpheme` → `page:src/authpkg/tokens.py#L13-18`
  - `same_morpheme` → `page:src/authpkg/tokens.py#L19-23`

### `morpheme:filename:test`

- kind: `morpheme` · family: `flow` · label: test
- source=`derived` stance=`ok`
- text: `test` (filename): derived (degree 1) — tokenized the file name from the path on disk; a single source, so nothing corroborates it. A name is a label chosen by an author, not a description of content.
- neighbors:
  - `same_morpheme` → `page:tests/test_login.py#L1-4`
  - `same_morpheme` → `page:tests/test_login.py#L5-10`
  - `same_morpheme` → `page:tests/test_login.py#L11-12`

### `morpheme:label:auth`

- kind: `morpheme` · family: `flow` · label: auth
- source=`derived` stance=`ok`
- text: `auth` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 2 independent files; also reached by tokenized a document heading.
- neighbors:
  - `same_morpheme` → `page:pyproject.toml#L1-16`
  - `same_morpheme` → `page:README.md#L1-10`
  - `same_morpheme` → `page:README.md#L11-18`

### `morpheme:heading:secret`

- kind: `morpheme` · family: `flow` · label: secret
- source=`derived` stance=`ok`
- text: `secret` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:src/authpkg/tokens.py#L13-18`
  - `same_morpheme` → `page:src/authpkg/tokens.py#L19-23`

### `morpheme:label:authpkg`

- kind: `morpheme` · family: `flow` · label: authpkg
- source=`derived` stance=`ok`
- text: `authpkg` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:pyproject.toml#L1-16`
  - `same_morpheme` → `page:README.md#L11-18`

### `morpheme:label:tokens`

- kind: `morpheme` · family: `flow` · label: tokens
- source=`derived` stance=`ok`
- text: `tokens` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:pyproject.toml#L1-16`
  - `same_morpheme` → `page:README.md#L1-10`
  - `same_morpheme` → `page:README.md#L11-18`

### `morpheme:label:src`

- kind: `morpheme` · family: `flow` · label: src
- source=`derived` stance=`ok`
- text: `src` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:pyproject.toml#L1-16`
  - `same_morpheme` → `page:README.md#L11-18`

### `morpheme:filename:readme`

- kind: `morpheme` · family: `flow` · label: readme
- source=`derived` stance=`ok`
- text: `readme` (filename): derived (degree 1) — tokenized the file name from the path on disk; a single source, so nothing corroborates it. A name is a label chosen by an author, not a description of content.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-10`
  - `same_morpheme` → `page:README.md#L11-18`

### `morpheme:filename:cli`

- kind: `morpheme` · family: `flow` · label: cli
- source=`derived` stance=`ok`
- text: `cli` (filename): derived (degree 1) — tokenized the file name from the path on disk; a single source, so nothing corroborates it. A name is a label chosen by an author, not a description of content.
- neighbors:
  - `same_morpheme` → `page:src/authpkg/cli.py#L1-10`
  - `same_morpheme` → `page:src/authpkg/cli.py#L11-25`

### `morpheme:label:service`

- kind: `morpheme` · family: `flow` · label: service
- source=`derived` stance=`ok`
- text: `service` (label): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it; also reached by tokenized body text.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-10`

### `morpheme:ident:main`

- kind: `morpheme` · family: `flow` · label: main
- source=`observed` stance=`ok`
- text: `main` (ident): observed (degree 0) — read a defined name from the parser's definition node; a single source, so nothing corroborates it. A definition proves the name exists, not what it is for.
- neighbors: _(none)_

### `morpheme:ident:check`

- kind: `morpheme` · family: `flow` · label: check
- source=`observed` stance=`ok`
- text: `check` (ident): observed (degree 0) — read a defined name from the parser's definition node; a single source, so nothing corroborates it. A definition proves the name exists, not what it is for.
- neighbors: _(none)_

### `morpheme:ident:mint`

- kind: `morpheme` · family: `flow` · label: mint
- source=`observed` stance=`ok`
- text: `mint` (ident): observed (degree 0) — read a defined name from the parser's definition node; a single source, so nothing corroborates it. A definition proves the name exists, not what it is for.
- neighbors: _(none)_

### `morpheme:ident:verify`

- kind: `morpheme` · family: `flow` · label: verify
- source=`observed` stance=`ok`
- text: `verify` (ident): observed (degree 0) — read a defined name from the parser's definition node; a single source, so nothing corroborates it. A definition proves the name exists, not what it is for.
- neighbors:
  - `same_morpheme` → `page:src/authpkg/tokens.py#L19-23`

### `morpheme:ident:mints`

- kind: `morpheme` · family: `flow` · label: mints
- source=`observed` stance=`ok`
- text: `mints` (ident): observed (degree 0) — read a defined name from the parser's definition node; a single source, so nothing corroborates it. A definition proves the name exists, not what it is for.
- neighbors: _(none)_

### `morpheme:ident:verifiable`

- kind: `morpheme` · family: `flow` · label: verifiable
- source=`observed` stance=`ok`
- text: `verifiable` (ident): observed (degree 0) — read a defined name from the parser's definition node; a single source, so nothing corroborates it. A definition proves the name exists, not what it is for.
- neighbors: _(none)_

### `morpheme:ident:wrong`

- kind: `morpheme` · family: `flow` · label: wrong
- source=`observed` stance=`ok`
- text: `wrong` (ident): observed (degree 0) — read a defined name from the parser's definition node; a single source, so nothing corroborates it. A definition proves the name exists, not what it is for.
- neighbors:
  - `same_morpheme` → `page:tests/test_login.py#L11-12`

### `morpheme:label:build`

- kind: `morpheme` · family: `flow` · label: build
- source=`derived` stance=`ok`
- text: `build` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:pyproject.toml#L1-16`

### `morpheme:label:setuptools`

- kind: `morpheme` · family: `flow` · label: setuptools
- source=`derived` stance=`ok`
- text: `setuptools` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:pyproject.toml#L1-16`

### `morpheme:label:layout`

- kind: `morpheme` · family: `flow` · label: layout
- source=`derived` stance=`ok`
- text: `layout` (label): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it; also reached by tokenized body text.
- neighbors:
  - `same_morpheme` → `page:README.md#L11-18`

### `morpheme:heading:pyproject`

- kind: `morpheme` · family: `flow` · label: pyproject
- source=`derived` stance=`ok`
- text: `pyproject` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:pyproject.toml#L1-16`

### `morpheme:heading:toml`

- kind: `morpheme` · family: `flow` · label: toml
- source=`derived` stance=`ok`
- text: `toml` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:pyproject.toml#L1-16`

### `morpheme:heading:auth`

- kind: `morpheme` · family: `flow` · label: auth
- source=`derived` stance=`ok`
- text: `auth` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-10`

### `morpheme:heading:service`

- kind: `morpheme` · family: `flow` · label: service
- source=`derived` stance=`ok`
- text: `service` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-10`

### `morpheme:heading:layout`

- kind: `morpheme` · family: `flow` · label: layout
- source=`derived` stance=`ok`
- text: `layout` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:README.md#L11-18`

### `morpheme:heading:init`

- kind: `morpheme` · family: `flow` · label: init
- source=`derived` stance=`ok`
- text: `init` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:src/authpkg/__init__.py#L1-4`

### `morpheme:heading:cli`

- kind: `morpheme` · family: `flow` · label: cli
- source=`derived` stance=`ok`
- text: `cli` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:src/authpkg/cli.py#L1-10`

### `morpheme:heading:main`

- kind: `morpheme` · family: `flow` · label: main
- source=`derived` stance=`ok`
- text: `main` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:src/authpkg/cli.py#L11-25`

### `morpheme:heading:argv`

- kind: `morpheme` · family: `flow` · label: argv
- source=`derived` stance=`ok`
- text: `argv` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:src/authpkg/cli.py#L11-25`

### `morpheme:heading:check`

- kind: `morpheme` · family: `flow` · label: check
- source=`derived` stance=`ok`
- text: `check` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:src/authpkg/login.py#L8-12`

### `morpheme:heading:tokens`

- kind: `morpheme` · family: `flow` · label: tokens
- source=`derived` stance=`ok`
- text: `tokens` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:src/authpkg/tokens.py#L1-12`

### `morpheme:heading:mint`

- kind: `morpheme` · family: `flow` · label: mint
- source=`derived` stance=`ok`
- text: `mint` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:src/authpkg/tokens.py#L13-18`

### `morpheme:heading:verify`

- kind: `morpheme` · family: `flow` · label: verify
- source=`derived` stance=`ok`
- text: `verify` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:src/authpkg/tokens.py#L19-23`

### `morpheme:heading:mints`

- kind: `morpheme` · family: `flow` · label: mints
- source=`derived` stance=`ok`
- text: `mints` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:tests/test_login.py#L5-10`

### `morpheme:heading:verifiable`

- kind: `morpheme` · family: `flow` · label: verifiable
- source=`derived` stance=`ok`
- text: `verifiable` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:tests/test_login.py#L5-10`

### `morpheme:heading:wrong`

- kind: `morpheme` · family: `flow` · label: wrong
- source=`derived` stance=`ok`
- text: `wrong` (heading): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:tests/test_login.py#L11-12`

### `morpheme:filename:pyproject`

- kind: `morpheme` · family: `flow` · label: pyproject
- source=`derived` stance=`ok`
- text: `pyproject` (filename): derived (degree 1) — tokenized the file name from the path on disk; a single source, so nothing corroborates it. A name is a label chosen by an author, not a description of content.
- neighbors:
  - `same_morpheme` → `page:pyproject.toml#L1-16`

### `morpheme:label:project`

- kind: `morpheme` · family: `flow` · label: project
- source=`derived` stance=`ok`
- text: `project` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:pyproject.toml#L1-16`

### `morpheme:label:session`

- kind: `morpheme` · family: `flow` · label: session
- source=`derived` stance=`ok`
- text: `session` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:pyproject.toml#L1-16`
  - `same_morpheme` → `page:README.md#L1-10`

### `morpheme:label:after`

- kind: `morpheme` · family: `flow` · label: after
- source=`derived` stance=`ok`
- text: `after` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:pyproject.toml#L1-16`
  - `same_morpheme` → `page:README.md#L1-10`

### `morpheme:label:password`

- kind: `morpheme` · family: `flow` · label: password
- source=`derived` stance=`ok`
- text: `password` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:pyproject.toml#L1-16`
  - `same_morpheme` → `page:README.md#L1-10`

### `morpheme:label:check`

- kind: `morpheme` · family: `flow` · label: check
- source=`derived` stance=`ok`
- text: `check` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:pyproject.toml#L1-16`
  - `same_morpheme` → `page:README.md#L1-10`

### `morpheme:label:requires`

- kind: `morpheme` · family: `flow` · label: requires
- source=`derived` stance=`ok`
- text: `requires` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:pyproject.toml#L1-16`

### `morpheme:label:cli`

- kind: `morpheme` · family: `flow` · label: cli
- source=`derived` stance=`ok`
- text: `cli` (label): derived (degree 1) — tokenized body text from text read from the file; corroborated across 2 independent files.
- neighbors:
  - `same_morpheme` → `page:pyproject.toml#L1-16`
  - `same_morpheme` → `page:README.md#L11-18`

### `morpheme:label:extractum`

- kind: `morpheme` · family: `flow` · label: extractum
- source=`derived` stance=`ok`
- text: `extractum` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-10`

### `morpheme:label:imports`

- kind: `morpheme` · family: `flow` · label: imports
- source=`derived` stance=`ok`
- text: `imports` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:README.md#L11-18`

### `morpheme:label:mint`

- kind: `morpheme` · family: `flow` · label: mint
- source=`derived` stance=`ok`
- text: `mint` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:README.md#L11-18`

### `morpheme:label:token`

- kind: `morpheme` · family: `flow` · label: token
- source=`derived` stance=`ok`
- text: `token` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:README.md#L11-18`

### `morpheme:filename:init`

- kind: `morpheme` · family: `flow` · label: init
- source=`derived` stance=`ok`
- text: `init` (filename): derived (degree 1) — tokenized the file name from the path on disk; a single source, so nothing corroborates it. A name is a label chosen by an author, not a description of content.
- neighbors:
  - `same_morpheme` → `page:src/authpkg/__init__.py#L1-4`

### `morpheme:label:pyproject`

- kind: `morpheme` · family: `flow` · label: pyproject
- source=`derived` stance=`ok`
- text: `pyproject` (label): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:pyproject.toml#L1-16`

### `morpheme:label:toml`

- kind: `morpheme` · family: `flow` · label: toml
- source=`derived` stance=`ok`
- text: `toml` (label): derived (degree 1) — tokenized a document heading from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:pyproject.toml#L1-16`

### `morpheme:label:name`

- kind: `morpheme` · family: `flow` · label: name
- source=`derived` stance=`ok`
- text: `name` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:pyproject.toml#L1-16`

### `morpheme:label:version`

- kind: `morpheme` · family: `flow` · label: version
- source=`derived` stance=`ok`
- text: `version` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:pyproject.toml#L1-16`

### `morpheme:label:description`

- kind: `morpheme` · family: `flow` · label: description
- source=`derived` stance=`ok`
- text: `description` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:pyproject.toml#L1-16`

### `morpheme:label:python`

- kind: `morpheme` · family: `flow` · label: python
- source=`derived` stance=`ok`
- text: `python` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:pyproject.toml#L1-16`

### `morpheme:label:">=3`

- kind: `morpheme` · family: `flow` · label: ">=3
- source=`derived` stance=`ok`
- text: `">=3` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:pyproject.toml#L1-16`

### `morpheme:label:10"`

- kind: `morpheme` · family: `flow` · label: 10"
- source=`derived` stance=`ok`
- text: `10"` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:pyproject.toml#L1-16`

### `morpheme:label:dependencies`

- kind: `morpheme` · family: `flow` · label: dependencies
- source=`derived` stance=`ok`
- text: `dependencies` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:pyproject.toml#L1-16`

### `morpheme:label:scripts`

- kind: `morpheme` · family: `flow` · label: scripts
- source=`derived` stance=`ok`
- text: `scripts` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:pyproject.toml#L1-16`

### `morpheme:label:main`

- kind: `morpheme` · family: `flow` · label: main
- source=`derived` stance=`ok`
- text: `main` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:pyproject.toml#L1-16`

### `morpheme:label:system`

- kind: `morpheme` · family: `flow` · label: system
- source=`derived` stance=`ok`
- text: `system` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:pyproject.toml#L1-16`

### `morpheme:label:backend`

- kind: `morpheme` · family: `flow` · label: backend
- source=`derived` stance=`ok`
- text: `backend` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:pyproject.toml#L1-16`

### `morpheme:label:meta`

- kind: `morpheme` · family: `flow` · label: meta
- source=`derived` stance=`ok`
- text: `meta` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:pyproject.toml#L1-16`

### `morpheme:label:tool`

- kind: `morpheme` · family: `flow` · label: tool
- source=`derived` stance=`ok`
- text: `tool` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:pyproject.toml#L1-16`

### `morpheme:label:packages`

- kind: `morpheme` · family: `flow` · label: packages
- source=`derived` stance=`ok`
- text: `packages` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:pyproject.toml#L1-16`

### `morpheme:label:find`

- kind: `morpheme` · family: `flow` · label: find
- source=`derived` stance=`ok`
- text: `find` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:pyproject.toml#L1-16`

### `morpheme:label:where`

- kind: `morpheme` · family: `flow` · label: where
- source=`derived` stance=`ok`
- text: `where` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:pyproject.toml#L1-16`

### `morpheme:label:small`

- kind: `morpheme` · family: `flow` · label: small
- source=`derived` stance=`ok`
- text: `small` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-10`

### `morpheme:label:toolkit`

- kind: `morpheme` · family: `flow` · label: toolkit
- source=`derived` stance=`ok`
- text: `toolkit` (label): derived (degree 1) — tokenized body text from text read from the file; a single source, so nothing corroborates it.
- neighbors:
  - `same_morpheme` → `page:README.md#L1-10`

### `domain:software`

- kind: `domain` · family: `taxon` · label: software
- source=`domain` stance=`ok` confidence=0.3095
- neighbors:
  - `typed_as` → `type:software`

### `type:software`

- kind: `type` · family: `taxon` · label: software
- source=`domain` stance=`ok`
- neighbors: _(none)_

### `symbol:src/authpkg/cli.py:main`

- kind: `symbol` · family: `taxon` · label: main
- source=`symbol.definition` stance=`ok`
- text: fn src/authpkg/cli.py:11
- neighbors:
  - `calls` → `symbol:src/authpkg/login.py:login`

### `symbol:src/authpkg/login.py:check_password`

- kind: `symbol` · family: `taxon` · label: check_password
- source=`symbol.definition` stance=`ok`
- text: fn src/authpkg/login.py:8
- neighbors: _(none)_

### `symbol:src/authpkg/login.py:login`

- kind: `symbol` · family: `taxon` · label: login
- source=`symbol.definition` stance=`ok`
- text: fn src/authpkg/login.py:13
- neighbors:
  - `calls` → `symbol:src/authpkg/login.py:check_password`
  - `calls` → `symbol:src/authpkg/tokens.py:mint_token`

### `symbol:src/authpkg/tokens.py:mint_token`

- kind: `symbol` · family: `taxon` · label: mint_token
- source=`symbol.definition` stance=`ok`
- text: fn src/authpkg/tokens.py:13
- neighbors: _(none)_

### `symbol:src/authpkg/tokens.py:verify_token`

- kind: `symbol` · family: `taxon` · label: verify_token
- source=`symbol.definition` stance=`ok`
- text: fn src/authpkg/tokens.py:19
- neighbors:
  - `calls` → `symbol:src/authpkg/tokens.py:mint_token`

### `symbol:tests/test_login.py:test_login_mints_a_verifiable_token`

- kind: `symbol` · family: `taxon` · label: test_login_mints_a_verifiable_token
- source=`symbol.definition` stance=`ok`
- text: fn tests/test_login.py:5
- neighbors:
  - `calls` → `symbol:src/authpkg/login.py:login`
  - `calls` → `symbol:src/authpkg/tokens.py:verify_token`

### `symbol:tests/test_login.py:test_wrong_password_is_none`

- kind: `symbol` · family: `taxon` · label: test_wrong_password_is_none
- source=`symbol.definition` stance=`ok`
- text: fn tests/test_login.py:11
- neighbors:
  - `calls` → `symbol:src/authpkg/login.py:login`

### `entry:auth`

- kind: `entry` · family: `taxon` · label: auth
- source=`entry.console_scripts` stance=`ok`
- text: authpkg.cli:main
- neighbors:
  - `enters_at` → `symbol:src/authpkg/cli.py:main`

### `package:authpkg`

- kind: `package` · family: `taxon` · label: authpkg
- source=`fs` stance=`ok`
- text: 4 file(s)
- neighbors:
  - `contains` → `file:src/authpkg/__init__.py`
  - `contains` → `file:src/authpkg/cli.py`
  - `contains` → `file:src/authpkg/login.py`
  - `contains` → `file:src/authpkg/tokens.py`

### `package:tests`

- kind: `package` · family: `taxon` · label: tests
- source=`fs` stance=`ok`
- text: 1 file(s)
- neighbors:
  - `contains` → `file:tests/test_login.py`
