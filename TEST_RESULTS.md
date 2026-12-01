# V7 verification

Passed in Node.js:

- `node tests/test_fee6.js`: reference-period, retrospective filtering, wind time-zone/DST, growth thresholds.
- `node tests/test_vgov4.js`: synthetic chart, precipitation, percentile and FRISK checks.
- `node tests/test_browser_core.js`: historical request windows, date parsing, CSV validation, complete-station means, hourly QA and observed-only filtering.
- `node tests/test_adapter.js`: mocked FEMS fetch, request dispatch, bundled station self-test and explicit network/CORS failure response. IndexedDB unavailable in Node; this test exercises the uncached fallback.
- JavaScript syntax checks on all deployed scripts.

Not verified:

- Browser UI smoke test: Chromium refused both local HTTP and simulated HTTPS navigation with `ERR_BLOCKED_BY_ADMINISTRATOR`. An optional smoke test is provided for a permitted development environment (uses synthetic CSVs only).
- Live FEMS access from the real GitHub Pages origin, end-to-end import/IndexedDB in a real browser, all UI paths, external map/imagery access, performance for large hourly data and government-network access.

Recommended real-site acceptance: publish, open in the target browser, run 4-feed test; verify a known incident with original FEMS CSV exports and compare against the desktop version. Verify date and year filters, PDF, wind, SFDI, maps, station coverage, and browser-local settings. No synthetic data are deployed in the application.


## V2 FDOP Lab verification

Executed in this build environment:

- PASS: original Node tests `test_adapter.js`, `test_browser_core.js`, `test_fee6.js`, `test_vgov4.js`. The adapter logs expected IndexedDB-unavailable messages in Node; mocked network and failure checks passed.
- PASS: `test_fdop.js`: perfect, inverted and tied ROC, one-class failure, station combinations, lower-is-higher direction, QA/forecast/duplicate filtering, polygon holes and circle geometry, target aggregation, mocked FOD pagination and failure on incomplete responses. Changing only holdout labels left selected candidate and fitted threshold unchanged in the synthetic fixture.
- PASS: `node --check` for new JavaScript and modified browser adapter.
- BLOCKED: `tests/fdop_browser_smoke.py` Chromium launched but navigation to its mocked test origin failed with `net::ERR_BLOCKED_BY_ADMINISTRATOR`. No end-to-end UI pass is claimed.
- NOT VERIFIED: live API access/CORS, PNW boundary availability, FEMS daily CSV schema/coverage for every station/fuel, agency network policy, operational threshold validity, parity to the PNW Python implementation.

Synthetic test values are fixtures, not operational fire danger results.
