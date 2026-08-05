# Security Policy

Do not open a public issue for a security vulnerability. Email the
maintainer directly (see GitHub profile) with reproduction steps.

OmniShell reads model API keys from environment variables only — never
commit `models.json` with real keys, only `config/models.example.json`.
