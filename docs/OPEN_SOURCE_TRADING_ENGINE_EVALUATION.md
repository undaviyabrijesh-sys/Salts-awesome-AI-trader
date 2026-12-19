# Open-Source Trading Engine Evaluation

Date: 2026-12-19

## Decision summary

Do not adopt one open-source repository as the entire Salts platform. Use a modular architecture and reuse proven components behind internal interfaces.

Recommended evaluation outcome:
- **NautilusTrader**: preferred candidate for the event-driven execution/backtesting core, subject to a technical proof of concept and LGPL-3.0 compliance review.
- **Hummingbot**: reference for exchange connector patterns, deterministic executors, and its Condor AI-to-execution separation. Do not adopt as the whole platform; its strategy center of gravity is crypto market making/arbitrage.
- **Freqtrade/FreqAI**: reference or optional research component for crypto strategy testing, feature engineering and supervised adaptive model training. GPL-3.0 obligations make direct code reuse a deliberate legal decision.
- **LEAN**: alternative to benchmark if Nautilus adapter development or language/runtime integration proves unsuitable. Apache-2.0.
- **FinRL / FinRL-Trading**: research sandbox for reinforcement-learning experiments, not a trusted live execution authority. Verify the separate FinRL-Trading repository's code, license and maturity before adopting.
- **Jesse**: crypto-specific strategy/backtest reference, not the cross-market foundation.

No repository has been adopted wholesale. No third-party source code has been copied into this project.

## Comparison

| Project | Main strength | Main limitation for Salts | Proposed use |
|---|---|---|---|
| NautilusTrader | Same event-driven strategy model across backtest and live; multi-asset/venue; Rust core and Python control plane | Indian broker adapters and Delta Exchange India adapter need validation/custom implementation; LGPL-3.0 | Primary engine candidate |
| Hummingbot | Exchange connectors, order lifecycle executors, crypto strategies, Condor AI harness | Strongest in crypto CEX/DEX, market making and arbitrage; does not provide our course-learning system or full Indian broker coverage | Connector/executor/agent architecture reference |
| Freqtrade | Crypto bot, backtests, hyperopt, FreqAI supervised model retraining | Crypto-focused; GPL-3.0; not a multi-broker Indian market platform | Research reference and possible isolated adapter |
| LEAN | Mature multi-asset event-driven backtesting/live engine; Python/C#; Apache-2.0 | More C#/.NET-centric and broker/data integration work; AI video learning remains custom | Benchmark/alternative engine |
| FinRL | DRL environments, agents and academic experimentation | Original repository is research/education oriented; RL is not a substitute for deterministic risk and execution controls | Offline research experiments only |
| Jesse | Crypto strategy development and backtesting | Crypto-centric; narrower venue and asset coverage | Optional crypto research reference |

## Critical market connectivity findings

### Delta Exchange India

Delta's official API documentation explicitly supports CCXT and instructs users to override the API base URL for the India deployment. CCXT's Delta adapter does not provide Delta WebSocket `watch*` streaming, so Salts must use Delta's native WebSocket for live public/private streaming and CCXT or the official REST client for REST operations. Test all order types, product IDs, precision, margin, position mode, fees, and reconciliation on the India environment.

References:
- https://docs.delta.exchange/
- https://docs.ccxt.com/docs/comparisons/ccxt-vs-delta-api

### Indian brokers

Do not assume any candidate engine has turnkey support for FYERS, Upstox, Zerodha, Angel One or Kotak Neo. Implement and certify each adapter separately against the broker's current API documentation, product support, static IP, authentication, rate limits and applicable retail algo requirements.

FYERS API documentation: https://fyers.in/api-docs

## Proposed Salts architecture

1. **Salts Learning Intelligence** — custom video ingestion, ASR, OCR, vision, timestamp alignment, evidence-grounded retrieval and course memory.
2. **Salts AI Research Orchestrator** — custom agents for hypotheses, strategy generation, experiments, critique and post-trade analysis.
3. **Strategy Contract** — Salts-owned deterministic interface and versioned strategy specification.
4. **Backtest/Execution Core** — NautilusTrader proof-of-concept; preserve a thin internal abstraction so LEAN or a custom engine remains possible.
5. **Venue Adapters** — Delta India, FYERS, Upstox, Zerodha, Angel One, Kotak, each with independent capability metadata and conformance tests.
6. **Risk Authority** — Salts-owned deterministic pre-trade and portfolio risk service. AI cannot override it.
7. **Model Governance** — supervised models and RL experiments can propose signals or allocations only inside defined limits; no self-modification of production execution code.
8. **Audit and Observability** — every AI proposal, evidence source, model version, strategy version, risk decision, order and fill is traceable.

## Required proof of concept before committing to NautilusTrader

- Run one identical deterministic strategy in historical simulation and paper/live-simulated mode.
- Verify event ordering, bar construction, fees, slippage, partial fills, rejected orders, reconnects and restart reconciliation.
- Implement a small custom adapter against Delta Exchange India test environment or safe read-only data first.
- Validate option contract metadata and expiry handling.
- Validate Indian market sessions, holidays, lot sizes, tick sizes, freeze quantities and broker-specific order semantics.
- Compare operational complexity, performance and test coverage against a small LEAN proof of concept.
- Review LGPL-3.0 distribution and linking obligations before packaging/deployment.

## Adoption rule

A project is selected only after a pinned-version technical spike, security review, license review, reproducible tests and written decision record. GitHub stars are not an adoption criterion.

## Sources

- NautilusTrader: https://github.com/nautechsystems/nautilus_trader
- Hummingbot: https://github.com/hummingbot/hummingbot
- Freqtrade: https://github.com/freqtrade/freqtrade
- LEAN: https://github.com/QuantConnect/Lean
- FinRL: https://github.com/AI4Finance-Foundation/FinRL
- FinRL-Trading: https://github.com/AI4Finance-Foundation/FinRL-Trading
- Jesse: https://github.com/jesse-ai/jesse
