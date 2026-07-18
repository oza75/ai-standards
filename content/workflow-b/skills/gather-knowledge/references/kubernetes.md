# Kubernetes — Retrieval Guide

Kubernetes docs are enormous and **versioned**. This file is not an article;
it tells an agent HOW to fetch current, version-correct Kubernetes knowledge,
plus a stable map of durable subtopics for orientation. Never recite manifest
fields, API groups, or CLI flags from memory — fetch them for the cluster's
exact version.

## 1. Canonical sources

- **kubernetes.io/docs** — https://kubernetes.io/docs/
  The authority. **Versioned**: the site hosts the current release plus the
  previous four (at time of writing: v1.36 current, back through v1.32).
  Always read the docs matching the cluster's version — use the site's version
  selector or the versioned path. Top-level sections:
  - Concepts — https://kubernetes.io/docs/concepts/
    (Overview, Cluster Architecture, Containers, Workloads, Services/
    Networking, Storage, Configuration, Security, Policies, Scheduling &
    Eviction, Cluster Administration, Extending Kubernetes)
  - Tasks — https://kubernetes.io/docs/tasks/
  - Tutorials — https://kubernetes.io/docs/tutorials/
  - Setup / Production environment —
    https://kubernetes.io/docs/setup/production-environment/
  - Setup / Best practices — https://kubernetes.io/docs/setup/best-practices/
  - Reference (API groups, kubectl, component tools, kubeadm) —
    https://kubernetes.io/docs/reference/
- **Kubernetes API reference** — https://kubernetes.io/docs/reference/kubernetes-api/
  The definitive source for object schemas. Fields and API groups move across
  versions — this is where you confirm them, not memory.
- **CNCF Landscape** — https://landscape.cncf.io/
  Categorical map of the cloud-native ecosystem (ingress controllers, GitOps,
  observability, service mesh, storage, security). Use to find the current
  tool for a category and its maturity (Graduated / Incubating / Sandbox).
- **CNCF** — https://www.cncf.io/ — projects, case studies, Cloud Native
  Glossary, KubeCon, and training/certs (CKA, CKAD, CKS).
- **Project-specific docs** — the CNCF/vendor project owns the current truth
  for its own tool (Argo CD, Flux, Helm, Cilium, Prometheus, etc.). Follow the
  landscape entry to the project's own site.
- **Managed-platform docs** — EKS / GKE / AKS have provider-specific defaults,
  version support windows, and add-ons; read the provider's docs for anything
  cluster-lifecycle related on a managed cluster.

## 2. How to retrieve

Retrieval order:

1. **`/llms.txt`** — check https://kubernetes.io/llms.txt first. (Currently
   **404** — kubernetes.io publishes no llms.txt index. Re-check; it may
   appear later.)
2. **Context7 / a Kubernetes MCP** — if a docs MCP is connected, use it.
   Context7 serves version-pinned docs: call `resolve-library-id` for
   "kubernetes" (and separately for Helm, Argo CD, etc.), then `query-docs`
   with the resolved ID. Prefer this for exact, version-specific snippets.
3. **kubernetes.io** — fetch the section for the **cluster's version**. Use
   the version selector or versioned URL; do not read `latest` for an older
   cluster.
4. **Web search** — for current best practices, CVEs, deprecation timelines,
   and ecosystem tool choices not settled in the core docs.

State plainly, every time:

- **Match the cluster's Kubernetes version.** Confirm it (`kubectl version`)
  before quoting any API field or flag.
- **API groups and fields change across versions** (beta→stable graduations,
  removals). Never recite manifest fields, `apiVersion`, or resource schemas
  from memory — fetch and confirm.
- Ecosystem tools (Helm, Argo, Cilium, Prometheus) version independently of
  Kubernetes; pin each to its own installed version.

## 3. Orientation map (stable subtopics)

Durable topics for navigation. Names are stable; **fields and behavior are
not** — fetch specifics per §2.

- **Workloads**: Pod, ReplicaSet, Deployment, StatefulSet, DaemonSet, Job,
  CronJob; Pod lifecycle, init containers.
- **Networking**: Service (ClusterIP / NodePort / LoadBalancer), Ingress,
  Gateway API, NetworkPolicy, DNS.
- **Config & storage**: ConfigMap, Secret, Volumes, PersistentVolume / PVC,
  StorageClass, dynamic provisioning, volume snapshots.
- **Scheduling**: resource requests/limits, QoS classes, affinity /
  anti-affinity, taints/tolerations, PodDisruptionBudget, priority/preemption.
- **Autoscaling**: HPA, VPA, Cluster Autoscaler, right-sizing.
- **Security**: RBAC least privilege, Pod Security Standards / Admission,
  ServiceAccounts, secrets handling, image scanning, network policies.
- **Supply chain**: SBOM (Syft), image signing (Sigstore/cosign), admission
  control (OPA/Gatekeeper, Kyverno).
- **Delivery**: GitOps (Argo CD, Flux), Helm / Kustomize, progressive
  delivery.
- **Observability**: Prometheus, Grafana, OpenTelemetry, logging.
- **Production readiness**: resilience, multi-AZ / multiple zones, upgrades,
  backup (Velero), supported version skew, large-cluster considerations, PKI
  certificates.
