# Edie Encryption

Status: active rebuild.

This project has been rebuilt from a custom cipher into a password-based message sealing tool using the Python `cryptography` package. It encrypts and authenticates short messages with Fernet and derives keys from passwords with PBKDF2-HMAC-SHA256.

## Quick Start

```bash
pip install -r requirements.txt
python main.py seal "hello"
python main.py open "edie-v2$..."
```

## Security Notes

- Use long, unique passphrases.
- This is for small messages, notes, and demos. Use mature secret-management tooling for production systems.
- The old custom algorithm has been removed because home-grown cryptography is easy to break.

## Testing

```bash
python -m unittest discover -s tests
```
