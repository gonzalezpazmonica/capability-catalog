---
name: operate-kubernetes
description: "Reviews workloads, network, storage and upgrades of a cluster on EKS, AKS, GKE or self-managed, avoiding common assumptions. Use it to deploy, upgrade, isolate or debug on Kubernetes (NetworkPolicy, probes, PVC, CrashLoopBackOff)."
---

# Operate Kubernetes

## Workloads

- **Startup** gives time to start; **readiness** decides whether it receives traffic; **liveness** restarts. A liveness probe that depends on the database turns a slowdown into a general outage.
- Measured memory and CPU requests. Without a memory limit, one process takes down its neighbours.
- Orderly shutdown: stop receiving, finish and exit.
- The disruption budget protects from **voluntary** maintenance; not from failures or from the rollout itself.
- Several replicas on different nodes and zones.

## Network

A network policy **does nothing if the plug-in does not enforce it**: test it. Rules add up. Namespace and pod selectors in the same element are “and”; in separate elements they are “or”. When isolating egress, allow DNS. Check with a pod that **should** be rejected.

## Storage

- `ReadWriteOnce` is one **node**, not one pod.
- Look at the reclaim policy before deleting a volume: it may take the disk with it.
- Late binding to respect zones.
- A snapshot is not an independent backup.

## Upgrade

1. Supported version and path. The control plane goes up **one minor version at a time**.
2. Removed APIs in manifests, add-ons and operators.
3. Compatibility of network, DNS, storage, ingress and meshes. On EKS add-ons do not update by themselves.
4. A restored backup and a way back: downgrading the control plane is usually not possible.
5. Pre-production, control plane, add-ons, nodes in batches.
6. Watch errors, pending pods and evictions before each batch.

## Debug

`kubectl get events`, `describe`, logs of the **previous** container, real usage and recent changes. *Pending*: resources, affinity, volume or quota. *CrashLoop*: previous logs and exit code. *ImagePull*: name, permission or network.

## Security

No privileges, no root, read-only file system, its own service account, least permissions and encrypted secrets.

Check the provider's version matrix and dates the same day: they change.
