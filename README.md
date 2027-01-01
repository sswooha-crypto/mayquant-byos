# MayQuant BYOS & Safety Kit — Local Python Execution Infrastructure

> **[필수 법적 고지 / Disclaimer]**  
> 본 저장소와 연계된 모든 자료 및 소프트웨어는 사용자가 직접 정의한 조건을 검증·실행·모니터링하는 **순수 IT 개발 인프라 도구**입니다. 특정 종목·코인 추천, 매매 시그널, 투자 자문, 전략 제공, 원금·수익률 보장은 일절 포함하지 않으며 모든 투자 판단의 책임은 사용자 본인에게 있습니다.

월 서버비 0원 · 내 PC 로컬 환경에서 직접 실행하는 바이낸스/업비트(KRW) 자동매매 실행 방어 가이드 & BYOS(Bring Your Own Strategy) 인프라입니다.

## Official Demo & Free Technical Series
- **Official Product Landing (UI 4종 미리보기)**: https://sswooha-crypto.github.io/mayquant-byos/
- **Free Engineering Blog (1~15편 무료 공개)**: https://mayquant.tistory.com
- **Free Sample Guard Code (2종 무료 체험 · Python 3.10+ stdlib)**:
  1. [examples/decimal_order_filter_sample.py](./examples/decimal_order_filter_sample.py) — `-1013 LOT_SIZE` · `MIN_NOTIONAL` `ROUND_DOWN` 고정소수점 정규화
  2. [examples/check_api_rate_limit_sample.py](./examples/check_api_rate_limit_sample.py) — `TokenBucket` 레이트 리미터 & `HTTP 429/418 Retry-After` 지수 백오프 (`python3 examples/check_api_rate_limit_sample.py`)

## 5 Core Execution Guards (실전 버그 방어 5대 원칙)
1. **Decimal Order Filter (`-1013 LOT_SIZE` / `MIN_NOTIONAL`)** — `ROUND_DOWN` + `format(val, "f")` fixed-point normalization without `float` drift or `1E-5` scientific notation.
2. **TokenBucket & `Retry-After` Backoff (`HTTP 429/418`)** — Thread-safe API weight pacing and jittered exponential backoff.
3. **Idempotent Order State Machine** — Explicit transition table + terminal-state lock + mandatory `RECONCILING` (`REST GET`) after timeouts to block duplicate orders.
4. **Atomic State Store & SQLite WAL** — `fsync` + temp file + `os.replace` with SHA-256 checksum envelope and crash-safe WAL journal.
5. **Backtest vs Live Execution Parity Diff** — JSONL fill comparator computing partial-fill VWAP, directional `slippage_bps`, `fee_diff_bps`, and `latency_ms` (`p50`/`p95`).

## Exchange API Error FAQ (바이낸스·업비트 자주 묻는 실행 오류)

### Q1. 바이낸스 `-1013 Filter failure: LOT_SIZE` / `MIN_NOTIONAL` 주문 거절은 왜 나나요?
Python `float` 연산(`0.1 + 0.2`)과 `ROUND_HALF_UP` 반올림 때문에 단차(`stepSize`/`tickSize`) 오차나 잔고 부족이 발생합니다. 문자열 기반 `Decimal` + `ROUND_DOWN`과 고정소수점 직렬화(`format(val, "f")`)로 해결합니다.
- 무료 코드: [examples/decimal_order_filter_sample.py](./examples/decimal_order_filter_sample.py)
- 상세 가이드: https://mayquant.tistory.com/14

### Q2. `HTTP 429 Too Many Requests` · `418 IP Ban` 차단은 어떻게 막나요?
단순 `time.sleep` 대신 엔드포인트 가중치(weight) 기준 `TokenBucket` 스로틀링과 `Retry-After` 헤더 우선 백오프(418 시 추가 쿨다운 버퍼)가 필수입니다.
- 무료 코드: [examples/check_api_rate_limit_sample.py](./examples/check_api_rate_limit_sample.py)
- 상세 가이드: https://mayquant.tistory.com/7

### Q3. `-1021 Timestamp for this request is outside of the recvWindow` 오류는?
VPS·로컬 PC 시계가 거래소 서버 시간보다 빠르거나 느려 서명(HMAC-SHA256) 검증에서 거절되는 현상입니다. NTP 동기화와 `/api/v3/time` 오프셋 보정 로직을 분리해 진단합니다.
- 상세 가이드: https://mayquant.tistory.com/12

## Step-by-Step Packages
| Tier | Package | Price | Link |
| :--- | :--- | :---: | :--- |
| Free Lead | 수수료·슬리피지 계산 & 로컬 서킷브레이커 가이드 PDF | **0원** | https://www.latpeed.com/products/xWmAw |
| Starter Pack | MayQuant Safety Kit v1.0 (Python 3.10+ stdlib 방어 모듈 5종 + 테스트 13/13 PASS) | **19,000원** | https://www.latpeed.com/products/oPKoh |
| Full Package | MayQuant BYOS Studio v1.0 풀소스 (노코드 6블록 · 웹훅 · Python 슬롯 · 6중 리스크) | **149,000원** | https://www.latpeed.com/products/KHII2 |

> **[필수 법적 고지]** 본 저장소 및 연결된 자료·소프트웨어는 순수 IT 개발 도구이며 특정 종목 추천·매매 전략 제공·수익 보장을 하지 않습니다.

© 2026 MayQuant Lab (Pure IT Execution Infrastructure).
