# agent-decision-receipt-maker-20260804

## 解决的痛点

自主 Agent 经常留下“已完成”的结论，却没有可审计的决策收据。

## 为什么现在值得做

Agentic coding and operator CLIs are moving into daily engineering workflows; teams now need lightweight audit artifacts before trusting unattended changes.

## 安装与运行

无需第三方依赖，使用 Python 3.10+。

```bash
python src/agent_decision_receipt_maker.py --help
python src/agent_decision_receipt_maker.py examples/run.json
python src/agent_decision_receipt_maker.py examples/run.json examples/risky-run.json --format markdown
python src/agent_decision_receipt_maker.py examples/run.json --format sarif
python tests/test_cli.py
```

## 示例

示例输入位于 `examples/`，可运行：

```bash
python src/agent_decision_receipt_maker.py examples/run.json
```

## SARIF 导出

使用 `--format sarif` 可把收据缺口输出为 SARIF warning，便于 CI 或代码扫描类看板消费。

## 多收据 bundle

传入多个输入 JSON 文件时，会输出多 Agent / 多步骤运行的 bundle 汇总，包含 `receipt_count`、`status_counts`、每个子收据和 `bundle_sha256`。Markdown 与 SARIF 输出也会沿用 bundle 的总体状态。

## 路线图

- Optional signed receipts with local keys

## 许可证

MIT
