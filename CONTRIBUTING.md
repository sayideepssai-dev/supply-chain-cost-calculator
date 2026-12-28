# Contributing

Contributions are welcome.

## Development setup

```powershell
python -m pip install -e .
python -m unittest discover -s tests -v
```

## Guidelines

- Keep public functions typed and documented; state units and rounding rules explicitly.
- Use `decimal.Decimal` for monetary and tax arithmetic; do not use binary floats for currency.
- Reject `NaN`, infinity, and invalid percentages with clear `ValueError`/`TypeError` messages.
- Add unit tests for every new function and for boundary, negative, and non-finite inputs.
- Run the full test suite before opening a pull request.

## Reporting issues

Open a GitHub issue with the Python version, operating system, exact command,
expected behavior, and observed behavior. For security issues, follow
[SECURITY.md](SECURITY.md) instead of filing a public issue.
