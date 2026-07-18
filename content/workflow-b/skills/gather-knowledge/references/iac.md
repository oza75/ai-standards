# IaC — retrieval guide (Terraform / Pulumi / OpenTofu)

This is a **retrieval guide, not an article.** Infrastructure-as-Code docs are
huge and move fast — provider schemas, resource arguments, and CLI flags change
release to release. This file tells you *how to fetch the current knowledge* and
gives a stable map of what to look for. It does **not** hold the docs.

URLs and product structure were fetched live; treat the detail behind them as
volatile and re-verify.

## 1. Canonical sources

### Terraform (HashiCorp)

- Docs home: <https://developer.hashicorp.com/terraform>
  - Configuration language: `/terraform/language`
  - CLI workflows: `/terraform/cli`
  - HCP Terraform (managed): `/terraform/cloud-docs`
  - Registry publishing: `/terraform/registry`
  - Policy (Sentinel/OPA): `/terraform/policy`
  - Migrate tooling: `/terraform/migrate`
- Registry (providers + modules, the schema source of truth):
  <https://registry.terraform.io>
- **Terraform MCP server** — `hashicorp/terraform-mcp-server`.
  Docs: <https://developer.hashicorp.com/terraform/mcp-server> · repo:
  <https://github.com/hashicorp/terraform-mcp-server>. Gives an agent real-time
  access to current provider docs, module inputs/outputs/examples, Sentinel
  policies, and HCP/TFE workspace ops. Transports: stdio and StreamableHTTP.
  Works with Claude Code. **Prefer this over any memory of provider schema.**

### Pulumi

- Docs home: <https://www.pulumi.com/docs/>
  - IaC (languages: TS, Python, Go, .NET, Java, YAML): `/docs/iac/`
  - Secrets & config (ESC / Environments): `/docs/esc/`
  - Reference (CLI, SDK, API): `/docs/reference/`
  - Registry (providers): <https://www.pulumi.com/registry/>
- Pulumi also ships a Pulumi MCP server (see the docs `/docs/ai/` section).

### OpenTofu (Terraform-compatible, Linux Foundation)

- Docs home: <https://opentofu.org/docs/>
  - Getting started / migration from Terraform: `/docs/intro/`
  - Language: `/docs/language/`
  - CLI: `/docs/cli/`
  - Internals (dependency graph, etc.): `/docs/internals/`
- HCL-compatible with Terraform; most Terraform concepts and registry providers
  apply. Confirm version-specific divergence in the OpenTofu docs, not from
  Terraform docs.

### Practitioner best-practices (opinion, cross-check against official)

- Spacelift: <https://spacelift.io/blog/terraform-best-practices>

### `/llms.txt` status (re-check periodically)

- HashiCorp developer site: **none** — `/llms.txt` and `/terraform/llms.txt`
  both 404. Do not rely on one; use the Terraform MCP server instead.
- Pulumi: **yes** — <https://www.pulumi.com/llms.txt> (maps doc sections, MCP
  server, provider schemas, markdown doc access). Start here for Pulumi.
- OpenTofu: **none** — `/llms.txt` 404. Use the docs nav / Context7.

## 2. How to retrieve

Go in this order; stop when you have the current answer:

1. **`/llms.txt`** — for Pulumi, read <https://www.pulumi.com/llms.txt> first.
   HashiCorp / OpenTofu don't publish one at time of writing.
2. **Terraform MCP server / Context7** — for anything Terraform/OpenTofu, the
   MCP server is the authoritative live lookup for provider docs, module
   signatures, and policies. If it isn't wired up, use Context7 to pull the
   relevant provider/module docs.
3. **Provider registry docs** — `registry.terraform.io` (or Pulumi registry) for
   the exact resource, its arguments, and version constraints. This is the
   schema source of truth.
4. **Web search** — last resort, for best-practice framing, migration notes, or
   error messages. Cross-check any concrete syntax against 1–3.

**Never write provider names, resource arguments, attribute names, version
constraints, or CLI flags from memory.** Fetch them current. LLMs are frequently
wrong on exact Terraform schema — a plausible-looking argument that doesn't
exist wastes an apply cycle. Fetch, then write.

## 3. Orientation map (the stable part)

The durable subtopics. Names are stable; fetch the specifics.

**Core concepts** — providers (plugins that talk to an API), resources (managed
objects), data sources (read-only lookups), variables (inputs), outputs,
modules (reusable groupings), and state (the mapping from config to real
infra). Everything else builds on these.

**State management** — use a **remote backend**, never local state in a shared
environment (it can't be locked and leaks). Enable **state locking**: S3 +
DynamoDB, or GCS (native locking), or HCP Terraform. State stores plaintext,
including anything marked sensitive — treat the backend as a secret store and
restrict access.

**Module design** — compose small modules into larger ones; **version** them
(pin sources / registry versions); publish shared ones to a private registry;
keep them DRY but don't abstract prematurely.

**Environments** — two common layouts: **workspaces** (one config, per-workspace
state) vs **directory-per-env** (separate dirs for dev/stage/prod). Directory
layout is usually clearer for divergent envs; workspaces suit near-identical
ones. Layer stacks (network → platform → app) so blast radius stays small.

**Drift & reconciliation** — `plan` shows the diff between config and real
state; `apply` reconciles. Detect drift by running `plan` regularly (CI or HCP).
Use `import` (or `import` blocks) to bring existing infra under management.

**Testing & CI** — `fmt` (format), `validate` (syntax), **tflint** (lint),
**checkov / tfsec** (policy & security scan), **terratest** or the native
`terraform test` framework (behavior), and **plan-in-CI** with review before any
apply. Gate merges on these.

**Secrets management** — never hardcode secrets in config or `.tfvars`. Pull
from a secrets manager / vault (Vault, cloud secret managers, Pulumi ESC) at
run time. Remember secrets still land in state — secure the backend.

**Tooling landscape** (one-line trade-offs):
- **Terraform** — HCL, largest ecosystem, mature registry; BSL-licensed since
  1.6.
- **OpenTofu** — open-source (MPL) Terraform fork under the Linux Foundation;
  HCL-compatible, community-governed, the drop-in for teams avoiding BSL.
- **Pulumi** — real programming languages (TS/Python/Go/.NET/Java) instead of
  HCL; better for complex logic and existing dev toolchains.
- **CDKTF** — write Terraform in TS/Python/etc.; synthesizes to Terraform JSON,
  so you keep the provider ecosystem with a general-purpose language.
