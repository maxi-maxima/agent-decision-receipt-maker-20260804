# agent-decision-receipt-maker-20260804

Autonomous agents often finish with claims but no compact, reviewable receipt showing goal, actions, evidence, assumptions, risks, and verification status.

## Why now

Agentic coding and operator CLIs are moving into daily engineering workflows; teams now need lightweight audit artifacts before trusting unattended changes.

## Install and run

No third-party dependencies are required. Use Python 3.10+.

```bash
python src/agent_decision_receipt_maker.py --help
python src/agent_decision_receipt_maker.py examples/run.json
python src/agent_decision_receipt_maker.py examples/run.json examples/risky-run.json --format markdown
python src/agent_decision_receipt_maker.py examples/run.json --format sarif
python tests/test_cli.py
```

## Example

Sample input lives in `examples/`. Example command:

```bash
python src/agent_decision_receipt_maker.py examples/run.json
```

## SARIF export

Use `--format sarif` to emit receipt gaps as SARIF warnings for CI dashboards and code-scanning style review artifacts. A complete receipt produces an empty `results` array and records the receipt hash in the SARIF invocation properties.

## Receipt bundles

Pass multiple input JSON files to create a bundle summary for multi-agent or multi-step runs. Bundle JSON includes `receipt_count`, `status_counts`, each nested receipt, and a `bundle_sha256`; Markdown and SARIF output use the same bundle status.

## Roadmap

- Optional signed receipts with local keys

## License

MIT
