# GenLayer tutorial: an AI-judged escrow in 30 minutes

**Read it here → https://kashyapjii.github.io/genlayer-escrow-tutorial/** (or [TUTORIAL.md](TUTORIAL.md))

A hands-on tutorial for developers new to GenLayer. You build **MiniEscrow**, an Intelligent
Contract that holds GEN for a job described in plain language and pays the worker **only when
GenLayer validators independently agree an LLM judged every acceptance criterion as met**.

You learn, in order: contract storage and payable writes → `gl.nondet.web.render` +
`gl.nondet.exec_prompt` → the Equivalence Principle with a custom `validator_fn` → direct-mode
tests with mocked web/LLM and `run_validator()` → deploying and calling it on the Studio network.

| File | What it is |
|---|---|
| [`TUTORIAL.md`](TUTORIAL.md) | the tutorial (also published as the Pages site from `docs/`) |
| [`contracts/mini_escrow.py`](contracts/mini_escrow.py) | the finished contract (~130 lines) |
| [`tests/direct/test_mini_escrow.py`](tests/direct/test_mini_escrow.py) | 9 direct-mode tests incl. consensus agree/reject |
| [`deploy/e2e.py`](deploy/e2e.py) | deploy + post + submit + check on the Studio network |

```bash
python -m venv .venv && source .venv/bin/activate
pip install genlayer-test==0.29.2 pytest genvm-linter
genvm-lint check contracts/mini_escrow.py   # ✓ Lint passed · ✓ Validation passed
pytest tests/direct -v                      # 9 passed
```

**Live on the Studio network:** [`0x7010055D771f6494417CdE1729c95bfB7C17F6aE`](https://explorer-studio.genlayer.com/address/0x7010055D771f6494417CdE1729c95bfB7C17F6aE)
— a 1 GEN job judged by validators (MAJORITY_AGREE, all 3 criteria met, paid).

The production-grade version (many bounties, attempt caps, refunds, web app) is
[genlayer-acceptance-escrow](https://github.com/kashyapjii/genlayer-acceptance-escrow).

MIT licensed.
