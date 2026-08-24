# Auth service

Small login toolkit. Session tokens are minted after a password check.

```text
extractum graph examples/auth-service --no-research
```

Load `.extractum/context_map.md` first. `## predict` says what moves if `tokens.py` changes.
Then `extractum repl examples/auth-service --exec "grep('OAuth')"` or MCP `rlm_grep` — do not paste `context.md`.

## Layout

- `src/authpkg/login.py` — `login()`, imports `mint_token`
- `src/authpkg/tokens.py` — token mint / verify
- `src/authpkg/cli.py` — console entry `auth`
- `tests/test_login.py` — imports `login`

The filename is not the domain. The README and the `login` / `oauth` pages are.
