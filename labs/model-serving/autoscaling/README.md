# Kubernetes HPA — measured CPU autoscaling

Local single-node kind cluster only. Reuse the verified FP32 model and stable serving Deployment, starting with one replica. Kubernetes autoscaling/v2 uses CPU average utilization relative to 100m requests, target 60%, range 1–3 replicas. Metrics Server v0.8.0 is installed from its versioned upstream release. The kubelet certificate validation bypass is exclusively for this disposable cluster with self-signed certificates; do not copy it into production.

Wait for real CPU metrics and one ready replica, then run a finite 180-second synthetic HTTP load Job with 12 concurrent clients inside the cluster. Require at least two ready replicas during load, successful HTTP predictions, and return to one ready replica after the job ends. Collect sampled HPA current/desired/ready counts and CPU utilization, load success/error counts, observed scale-up and scale-down times. The sampling and metrics/control-loop cadence affect timing. The job does not assert zero errors, fair per-replica distribution, continuous availability, improved latency or throughput. No external traffic or cloud cluster; delete isolated kind cluster after CI. No measured result until CI passes.

[CI](https://github.com/sayenooo/sayenooo.github.io/actions/workflows/serving-hpa.yml).

## First CI failure and repair

[Run 48855787200](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48855787200) installed Metrics Server successfully, but the first HPA poll crashed with TypeError because currentMetrics was null before initial samples. Handle null/missing lists as not-yet-measured, preserving the requirement to observe actual CPU utilization (including valid zero). Add two parser tests. No load, scale thresholds or timeout requirements relaxed. Scale-up and scale-down remain unverified pending rerun.

## Second CI attempt: scale-up observed, acceptance incomplete

[Run 48856884316](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48856884316) · [partial receipt](../reports/hpa-partial-20261212.json). Parser tests and Metrics Server installation passed. HPA reported 3% CPU utilization at one ready replica, then 492% utilization relative to CPU requests, desired three replicas, and three ready replicas. The load pod subsequently completed, but the Python wrapper timed out at 150 seconds while kubectl was allowed 240 seconds to await the Job Complete condition. Request counts and scale-down were not collected. Set the outer wait timeout to 260 seconds, preserving the inner 240-second limit and all load/scale criteria. Add a test for timeout forwarding. No complete HPA acceptance claim until the repeat finishes.

## Verified third execution

[CI 48858281142](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48858281142) · [receipt](../reports/hpa-20261212.json). Three parser/timeout tests passed. Observed one ready replica initially (3% CPU relative to request), three ready replicas under load (694% HPA utilization at the recorded scale-up sample), then one ready replica (3%) after the job completed. 93,141 successful synthetic HTTP requests, zero client-reported errors. Observed scale-up 18.848 s; scale-down after completion 58.643 s. The CPU percentage uses the requested 100m denominator, not percent of host capacity. HPA current replica count may lag ready/desired counts. Success is scoped to this single-node, finite synthetic load run; no cloud scaling, per-replica fairness or latency SLA. The two earlier failures and partial evidence are retained.
