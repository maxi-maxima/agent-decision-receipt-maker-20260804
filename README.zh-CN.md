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
python tests/test_cli.py
```

## 示例

示例输入位于 `examples/`，可运行：

```bash
python src/agent_decision_receipt_maker.py examples/run.json
```

## 路线图

- Add SARIF export
- Support receipt bundles for multi-agent runs
- Optional signed receipts with local keys

## 许可证

MIT
