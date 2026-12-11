# ML observability — local Prometheus and Grafana

Local-only research stack, with three services: existing checksum-verified ONNX inference API, Prometheus scrape every five seconds, Grafana provisioned dashboard (six panels). Ports published to loopback; use a unique local Grafana password. Container tags are versioned, not digest pinned. Do not expose to the internet.

Proposed demonstration SLOs: at least 99% successful eligible prediction responses and successful handler p95 at most 250 ms, on rolling five-minute windows, minimum 20 observed eligible responses (or successful responses for latency). Error ratio excludes known input validation 4xx and includes 503, 504 and other statuses conservatively. This is response-based, not end-to-end availability; unreachable requests are not counted, separate scrape-up alert addresses target outage. Histograms approximate quantiles and exclude transport. No requests does not imply 100% availability. Targets are illustrative, not verified long-term SLAs.

Rules: target down for 10 seconds; error ratio above 1% for one minute; p95 above 250 ms for one minute. Promtool tests simulated failure, recovery, healthy and low-traffic series. Actual Compose acceptance checks scrape, six provisioned Grafana panels and datasource health, 24 real prediction responses and one invalid request counted, target-down firing after explicit container stop, clearing after restart and subsequent prediction. No Alertmanager, notification delivery, automatic remediation or cloud hosting. First execution completed.

## Local start

Use the exact model.onnx from the source artifact documented in the parent README. Put it in a directory readable by UID 10001. From this directory (Linux/WSL):

```bash
export MODEL_DIR=/absolute/path/to/model-directory
export GRAFANA_ADMIN_PASSWORD="$(python -c 'import secrets; print(secrets.token_hex(24))')"
docker compose up -d --build
```

Grafana: http://127.0.0.1:3000 (admin and the generated password). Prometheus: http://127.0.0.1:9090. API: http://127.0.0.1:8768. Use `docker compose down -v` to stop and discard this lab's monitoring volumes. No raw request data sent to Grafana or Prometheus. For reproduction the acceptance script assumes a clean stack with zero previous prediction requests.

[CI](https://github.com/sayenooo/sayenooo.github.io/actions/workflows/ml-observability.yml).

## Verified result

[CI 48853219597](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48853219597) · [receipt](../reports/observability-20261212.json). Promtool config and all three rule tests passed. Live stack scraped 24 valid and one invalid request, six provisioned Grafana panels and datasource health confirmed. Explicit stop to target-down firing 15.467 s, explicit restart to alert clear 5.233 s; subsequent HTTP prediction succeeded. Timing includes polling and scrape/evaluation cadence. No automatic recovery or external alert delivery.
