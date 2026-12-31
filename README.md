# MayQuant BYOS & Safety Kit — Local Python Execution Infrastructure

> **[필수 법적 고지 / Disclaimer]**  
> 본 저장소와 연계된 모든 자료 및 소프트웨어는 사용자가 직접 정의한 조건을 검증·실행·모니터링하는 **순수 IT 개발 인프라 도구**입니다. 특정 종목·코인 추천, 매매 시그널, 투자 자문, 전략 제공, 원금·수익률 보장은 일절 포함하지 않으며 모든 투자 판단의 책임은 사용자 본인에게 있습니다.

월 서버비 0원 · 내 PC 로컬 환경에서 직접 실행하는 바이낸스/업비트(KRW) 자동매매 실행 방어 가이드 & BYOS(Bring Your Own Strategy) 인프라입니다.

## Official Demo & Free Technical Series
- **Official Product Landing (UI 4종 미리보기)**: https://sswooha-crypto.github.io/mayquant-byos/
- **Free Engineering Blog (1~15편 무료 공개)**: https://mayquant.tistory.com
- **Free Sample Guard Code (1종 무료 체험)**: [examples/decimal_order_filter_sample.py](./examples/decimal_order_filter_sample.py)

## 5 Core Execution Guards (실전 버그 방어 5대 원칙)
1. **Decimal Order Filter (`-1013 LOT_SIZE` / `MIN_NOTIONAL`)** — `ROUND_DOWN` + `format(val, "f")` fixed-point normalization without `float` drift or `1E-5` scientific notation.
2. **TokenBucket & `Retry-After` Backoff (`HTTP 429/418`)** — Thread-safe API weight pacing and jittered exponential backoff.
3. **Idempotent Order State Machine** — Explicit transition table + terminal-state lock + mandatory `RECONCILING` (`REST GET`) after timeouts to block duplicate orders.
4. **Atomic State Store & SQLite WAL** — `fsync` + temp file + `os.replace` with SHA-256 checksum envelope and crash-safe WAL journal.
5. **Backtest vs Live Execution Parity Diff** — JSONL fill comparator computing partial-fill VWAP, directional `slippage_bps`, `fee_diff_bps`, and `latency_ms` (`p50`/`p95`).

## Step-by-Step Packages
| Tier | Package | Price | Link |
| :--- | :--- | :---: | :--- |
| Free Lead | 수수료·슬리피지 계산 & 로컬 서킷브레이커 가이드 PDF | **0원** | https://www.latpeed.com/products/xWmAw |
| Starter Pack | MayQuant Safety Kit v1.0 (Python 3.10+ stdlib 방어 모듈 5종 + 테스트 13/13 PASS) | **19,000원** | https://www.latpeed.com/products/oPKoh |
| Full Package | MayQuant BYOS Studio v1.0 풀소스 (노코드 6블록 · 웹훅 · Python 슬롯 · 6중 리스크) | **149,000원** | https://www.latpeed.com/products/KHII2 |

© 2026 MayQuant Lab (Pure IT Execution Infrastructure).
