# Neobank Dispute Evidence Builder

Chargeback and dispute evidence package builder for neobank card programs.

This component helps support and risk teams assemble consistent dispute packets before a processor deadline. It is built as a deterministic backend core that can be embedded behind an admin UI, a workflow worker, or a processor integration.

## Product use cases

- Build evidence checklists for card disputes and chargebacks.
- Detect missing artifacts before representment deadlines.
- Produce support-ready reason codes and next actions.
- Standardize evidence packages across processors and card networks.

## Principal-engineer signals

- Deadline handling is explicit and testable.
- Evidence requirements vary by dispute reason, not one generic checklist.
- Package completeness is separated from final submission.
- Output includes machine-readable missing artifacts and human-readable actions.

## Run

```bash
PYTHONPATH=src python -m unittest discover -s tests
```

## Author

Dambert Munoz

Email: [dmsantillana2705@gmail.com](mailto:dmsantillana2705@gmail.com)

## License

MIT
