"""Password-based message sealing with Fernet.

This is a practical rebuild of the old custom cipher. It uses the vetted
`cryptography` package instead of home-grown substitution/permutation logic.
"""

from __future__ import annotations

import argparse
import base64
import getpass
import secrets

from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC


FORMAT = "edie-v2"
DEFAULT_ITERATIONS = 390_000


def _b64encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64decode(value: str) -> bytes:
    padding = "=" * ((4 - len(value) % 4) % 4)
    return base64.urlsafe_b64decode(value + padding)


def derive_key(password: str, salt: bytes, iterations: int = DEFAULT_ITERATIONS) -> bytes:
    if not password:
        raise ValueError("Password must not be empty.")
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=iterations,
        backend=default_backend(),
    )
    return base64.urlsafe_b64encode(kdf.derive(password.encode("utf-8")))


def seal(message: str, password: str, *, salt: bytes | None = None, iterations: int = DEFAULT_ITERATIONS) -> str:
    salt = salt or secrets.token_bytes(16)
    key = derive_key(password, salt, iterations)
    token = Fernet(key).encrypt(message.encode("utf-8")).decode("ascii")
    return f"{FORMAT}${iterations}${_b64encode(salt)}${token}"


def open_sealed(payload: str, password: str) -> str:
    try:
        version, iterations_text, salt_text, token = payload.split("$", 3)
        iterations = int(iterations_text)
    except ValueError as exc:
        raise ValueError("Invalid sealed message format.") from exc
    if version != FORMAT:
        raise ValueError(f"Unsupported format: {version}")

    key = derive_key(password, _b64decode(salt_text), iterations)
    try:
        return Fernet(key).decrypt(token.encode("ascii")).decode("utf-8")
    except InvalidToken as exc:
        raise ValueError("Password was incorrect or payload was modified.") from exc


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Seal and open messages with a password.")
    subcommands = parser.add_subparsers(dest="command", required=True)
    seal_parser = subcommands.add_parser("seal", help="Encrypt and authenticate a message.")
    seal_parser.add_argument("message")
    open_parser = subcommands.add_parser("open", help="Decrypt and verify a sealed message.")
    open_parser.add_argument("payload")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    password = getpass.getpass("Password: ")
    if args.command == "seal":
        print(seal(args.message, password))
        return 0
    if args.command == "open":
        print(open_sealed(args.payload, password))
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
