# Security Policy

## Reporting a vulnerability

Please do **not** open a public issue for security vulnerabilities. Report them
privately using GitHub's "Report a vulnerability" (private security advisory)
feature on this repository, or contact the maintainer through GitHub at
`https://github.com/sayideepssai-dev`.

Include a description, affected version, reproduction steps, and impact.
Please allow up to 14 days for an initial response.

## Supported versions

The latest published `0.1.x` release receives security fixes.

## Scope

This package is a local calculation/validation library. It has no runtime
dependencies, does not read secrets, and performs no network requests.
Validate untrusted input at the application boundary before passing it to
these functions.
