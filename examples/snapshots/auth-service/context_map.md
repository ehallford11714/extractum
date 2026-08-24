# context map — auth-service
root: examples/auth-service
domain: software (software) stance=ok
modalities: {'code': 5, 'text': 2}
purpose: enrich this project; every explanation is from these files

## this project
- Session tokens are minted after a password check.  `README.md#L1-10`
- - `src/authpkg/login.py` — `login()`, imports `mint_token` - `src/authpkg/tokens.py` — token mint / verify - `src/authpkg/cli.py` — console entry `auth` - `tests/test_login.py` — imports `login` The filename is not the domain.  `README.md#L11-18`
- The README and the `login` / `oauth` pages are.  `README.md#L11-18`
- enter `auth` → `authpkg.cli:main` — Console entry for a one-shot login.  `src/authpkg/cli.py#L1-10`
- `src/authpkg/tokens.py` — Mint and verify opaque session tokens. A token is not a proof of identity.  `src/authpkg/tokens.py#L1-12`
- `src/authpkg/login.py` — Password check, then a session token.  `src/authpkg/login.py#L1-7`
- `src/authpkg/cli.py` — Console entry for a one-shot login.  `src/authpkg/cli.py#L1-10`

## entities
- `auth` entry → `authpkg.cli:main`
- `main` fn `src/authpkg/cli.py`  `file:src/authpkg/cli.py`
- `check_password` fn `src/authpkg/login.py`  `file:src/authpkg/login.py`
- `login` fn `src/authpkg/login.py`  `file:src/authpkg/login.py`
- `mint_token` fn `src/authpkg/tokens.py`  `file:src/authpkg/tokens.py`
- `verify_token` fn `src/authpkg/tokens.py`  `file:src/authpkg/tokens.py`
- `test_login_mints_a_verifiable_token` fn `tests/test_login.py`  `file:tests/test_login.py`

## roles
- `src/authpkg/tokens.py` role=hub importers=3 stance=derived degree=1  `file:src/authpkg/tokens.py`
- `src/authpkg/login.py` role=hub importers=3 stance=derived degree=1  `file:src/authpkg/login.py`
- `src/authpkg/__init__.py` role=hub importers=0 stance=derived degree=1  `file:src/authpkg/__init__.py`
- `src/authpkg/cli.py` role=hub importers=0 stance=derived degree=1  `file:src/authpkg/cli.py`
- `auth` role=entry

## grain
- entry `auth` → `authpkg.cli:main` → file `src/authpkg/cli.py`

## elements
- entry `auth` → `authpkg.cli:main`

## composition
- package `authpkg` ⊃ 4 file(s) stance=derived degree=1
- package `tests` ⊃ 1 file(s) stance=derived degree=1
- project ⊃ 7 file(s) (code=5, text=2) stance=derived degree=1

## associations
- `src/authpkg/__init__.py` imports `src/authpkg/login.py` stance=derived degree=1  `file:src/authpkg/__init__.py`
- `src/authpkg/__init__.py` imports `src/authpkg/tokens.py` stance=derived degree=1  `file:src/authpkg/__init__.py`
- `src/authpkg/cli.py` imports `src/authpkg/login.py` stance=derived degree=1  `file:src/authpkg/cli.py`
- `src/authpkg/login.py` imports `src/authpkg/tokens.py` stance=derived degree=1  `file:src/authpkg/login.py`
- `tests/test_login.py` tests `src/authpkg/login.py` stance=derived degree=1  `file:tests/test_login.py`
- `tests/test_login.py` tests `src/authpkg/tokens.py` stance=derived degree=1  `file:tests/test_login.py`

## limits
- import resolution is a rule, not a runtime guarantee stance=derived degree=1

## questions
- answered: `auth`, `main`, `check_password`, `login`, `mint_token`, `verify_token` stance=derived degree=1
- insufficient: why a line exists (silent git / no history)

## architecture
- hub `src/authpkg/tokens.py` importers=3 imports=0
- hub `src/authpkg/login.py` importers=3 imports=1
- hub `src/authpkg/__init__.py` importers=0 imports=2
- hub `src/authpkg/cli.py` importers=0 imports=1
- hub `tests/test_login.py` importers=0 imports=2
- package `authpkg` files=4
- package `tests` files=1

## predict (if this file changes, these files move)
- `src/authpkg/tokens.py` → `src/authpkg/__init__.py`, `src/authpkg/login.py`, `tests/test_login.py`, `src/authpkg/cli.py`
- `src/authpkg/login.py` → `src/authpkg/__init__.py`, `src/authpkg/cli.py`, `tests/test_login.py`
- `src/authpkg/__init__.py` → (none inbound)
- `src/authpkg/cli.py` → (none inbound)
- `tests/test_login.py` → (none inbound)
- untested subjects: `src/authpkg/__init__.py`, `src/authpkg/cli.py`

## symbols
- `mint_token` fn `src/authpkg/tokens.py:13`
- `verify_token` fn `src/authpkg/tokens.py:19`
- `check_password` fn `src/authpkg/login.py:8`
- `login` fn `src/authpkg/login.py:13`
- `main` fn `src/authpkg/cli.py:11`
- `test_login_mints_a_verifiable_token` fn `tests/test_login.py:5`
- `test_wrong_password_is_none` fn `tests/test_login.py:11`

## entry
- `auth` → `authpkg.cli:main` stance=ok

## tests
- `tests/test_login.py` tests `src/authpkg/login.py`
- `tests/test_login.py` tests `src/authpkg/tokens.py`

## visual (physics + objects)
- insufficient: no images or clips observed

## coverage (every file, including the unreadable ones)
- files: 7 indexed / 7 seen
- readable: 7  opaque: 0
  - code: 5 file(s), 5 read, 0 opaque
  - text: 2 file(s), 2 read, 0 opaque

## provenance
- degree = steps from the asset; 0 observed → 3 external
- degrees: derived=69, observed=11
- second pass: resolved=0 unresolved=0

Do not start from RAG or PageIndex.
Falsifier: not in index / insufficient.
Complete net: `.extractum/context.md`.