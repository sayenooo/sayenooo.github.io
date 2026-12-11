# Kubernetes HPA — measured CPU autoscaling

Local single-node kind cluster only. Reuse the verified FP32 model and stable serving Deployment, starting with one replica. Kubernetes autoscaling/v2 uses CPU average utilization relative to 100m requests, target 60%, range 1–3 replicas. Metrics Server v0.8.0 is installed from its versioned upstream release. The kubelet certificate validation bypass is exclusively for this disposable cluster with self-signed certificates; do not copy it into production.

Wait for real CPU metrics and one ready replica, then run a finite 180-second synthetic HTTP load Job with 12 concurrent clients inside the cluster. Require at least two ready replicas during load, successful HTTP predictions, and return to one ready replica after the job ends. Collect sampled HPA current/desired/ready counts and CPU utilization, load success/error counts, observed scale-up and scale-down times. The sampling and metrics/control-loop cadence affect timing. The job does not assert zero errors, fair per-replica distribution, continuous availability, improved latency or throughput. No external traffic or cloud cluster; delete isolated kind cluster after CI. No measured result until CI passes.

[CI](https://github.com/sayenooo/sayenooo.github.io/actions/workflows/serving-hpa.yml).

## First CI failure and repair

[Run 48855787200](https://github.com/sayenooo/sayenooo.github.io/actions/runs/48855787200) installed Metrics Server successfully, but the first HPA poll crashed with TypeError because currentMetrics was null before initial samples. Handle null/missing lists as not-yet-measured, preserving the requirement to observe actual CPU utilization (including valid zero). Add two parser tests. No load, scale thresholds or timeout requirements relaxed. Scale-up and scale-down remain unverified pending rerun.
