# Security & Privacy Policy

## Privacy-by-Design Architecture

`repobiome` is built around strict offline and zero-telemetry guarantees:

- **100% Offline Execution**: `repobiome` makes zero network requests and requires zero external runtime dependencies on Python 3.11+.
- **Zero PII in Outputs**: When scanning `.git` commit history, `repobiome` hashes author identifiers ephemerally in memory solely to compute an anonymous `contributors_count` integer. Raw Git author names, email addresses, commit messages, and absolute host filesystem paths are **never** stored in `RepoDNA`, JSON exports, terminal cards, or generated SVG files.
- **Script-Free SVGs**: Every generated SVG uses pure declarative XML and inline CSS `@keyframes` animations with strict `html.escape` sanitization and zero `<script>` tags or external asset loads.

## Supported Versions

| Version | Supported |
| ------- | --------- |
| 0.1.x   | Yes       |

## Reporting a Vulnerability

Please report suspected security or privacy vulnerabilities privately through [GitHub Security Advisories](https://github.com/chuanfeng-he/repobiome/security/advisories/new) rather than opening a public issue. You can expect an initial acknowledgment within 72 hours.
