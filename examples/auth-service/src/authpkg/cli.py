"""Console entry for a one-shot login."""

from __future__ import annotations

import argparse
import sys

from authpkg.login import login


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="auth")
    p.add_argument("user")
    p.add_argument("password")
    args = p.parse_args(argv)
    token = login(args.user, args.password)
    if token is None:
        sys.stderr.write("login failed\n")
        return 1
    sys.stdout.write(token + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
