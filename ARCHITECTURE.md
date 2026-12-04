# How the Skill Works — Technical Reference

This document describes the end-to-end approach that turns a user request into a
draw.io diagram. Diagrams are authored directly by Kiro's reasoning, guided by
Markdown steering files and visual references. This document covers the agent
workflow, the house-style rules the agent applies, the emitted draw.io XML
structure, and how the agent self-checks its output.

There is no code in the loop: no generator, no layout engine and no validator.
The agent reasons from the Markdown rules and reviews its own XML before saving
(SKILL.md step 8).

---

## Overview

```
User request
    │
    ▼
Agent (Kiro) ── reads SKILL.md + references + template ──► gathers requirements
    │
    ▼ reasons about scope, components, placement, flow
    │
    ▼ writes draw.io XML directly (no code, no intermediate spec)
<project>.drawio.xml      ← one Architecture page + one Flow page
    │
    ▼ (optional) rendered preview inspected and corrected
delivered to outputs/<slug>/
```

There is no rendering engine, no layout algorithm, and no routing module. Every
coordinate, container size, and connector waypoint is reasoned out by the agent
from the house-style constants documented in the reference files and applied
directly in the XML it writes.

---

## 1. Agent workflow

The agent follows `.kiro/skills/arch-diagram/SKILL.md`:

1. **Gather** — read the request; ask one focused set of questions only for
   choices that would change the architecture (provider, compute, AZ count, data
   tier, flows). Do not ask about information already supplied.
2. **Model** — choose components at their correct AWS scope (global, region,
   VPC, AZ, subnet). Only include what is needed to explain the system; avoid
   decorative or speculative services.
3. **Summarise** — present the proposed components and main traffic paths in a
   few bullets before generating. This gives the user a chance to correct scope
   or service choices before the diagram is written.
4. **Author XML** — write `outputs/<slug>/<project>.drawio.xml` directly, using
   the geometry constants and placement rules from the references.
5. **Self-check and report** — verify boundary containment, alignment, and edge
   routing against the house-style rules; inspect a rendered preview when one is
   available; then report the output path, page types, and key assumptions.

A supplied `.spec.yaml` is treated as an optional topology **source** describing
what to draw — it is not a required intermediate format and is not consumed by
any generator.

---

## 2. Inputs the agent reads

Rather than running code, the agent grounds its output in these authoritative
sources (most authoritative first):

| Source | Role |
|---|---|
| `.kiro/skills/arch-diagram/references/coords-cheatsheet.md` | **Only source of geometry numbers** — constants, wrap rule, presets, formulas |
| `.kiro/skills/arch-diagram/references/skeleton-3az.drawio.xml` | Starting skeleton (preset D1: 3-AZ three-tier, single lane) — copy it |
| `.kiro/skills/arch-diagram/references/house-style.md` | Hierarchy, container styles, colours, edge rules, visual language (no numbers) |
| `.kiro/skills/arch-diagram/references/shapes-thirdparty.md` | Verified draw.io logos for external systems; placement of the source repo and third-party card |
| `.kiro/skills/arch-diagram/references/flow-design.md` | Flow page design: tracks, pattern library, detail checklist, ports and channels |
| `tools/check_drawio.py`, `tools/place_labels.py` | Overlap checker and Flow label placer (Python 3 stdlib); the agent's only shell commands (SKILL.md step 9); CI runs the checker on the reference files |
| `.kiro/skills/arch-diagram/references/collision-checks.md` | Hand-run overlap checks written as tables in plan.md: node grid, edge paths, labels, callouts, known traps |
| `.kiro/skills/arch-diagram/references/layouts.md` | Shape of both pages: archetype choice, workload row and edges, numbered callouts, Flow layout patterns, distinctiveness check |
| `.kiro/skills/arch-diagram/references/example-flow.drawio.xml` | Worked Flow example (reviewed) — look and density reference, not a topology |
| `.kiro/skills/arch-diagram/references/example-architecture.drawio.xml` | Worked Architecture example (reviewed) — service band, z-order, routing, legend |
| `.kiro/skills/arch-diagram/references/shapes-*.md` | AWS / Azure / GCP stencil catalogs |
| `.kiro/steering/arch-diagram-conventions.md` | Always-on rules (no numbers; points to the cheatsheet) |
| `diagram examples/Comprinno Architecture Template.drawio.xml` | Visual reference only — never copy its coordinates or topology |
| `outputs/<project>/<project>.drawio.xml` | Local, untracked prior outputs — optional reference |

Treat the template's example topology, AZ count, service inventory, and
connections as non-defaults — only its visual structure is reused.

---

## 3. Placement scopes

Where each service renders is decided by its AWS scope. The agent places icons
into the correct container parent:

| Scope | Container | Examples |
|---|---|---|
| Global | Cloud band above the Region box | CloudFront, Route 53, IAM, S3 (static origin), WAF fronting CloudFront |
| Ingress band | Inline IGW/ALB row inside the Cloud | IGW, ALB (Users stay outside the cloud) |
| Region services | Inside Region, outside any VPC | CloudWatch, CloudTrail, KMS, ECR, Lambda, Secrets Manager, WAF fronting an ALB |
| Public subnet | Web/DMZ tier in an AZ | NAT Gateway, Bastion |
| App subnet | App tier band (lanes overlay it) | — |
| DB subnet | Data tier in an AZ | Aurora, ElastiCache, RDS |
| Compute lanes | Vertical lane spanning all AZ rows | Fargate tasks, EC2 workers, EKS/ECS |

Key placement rules the agent enforces (from the conventions file):

- **Lambda is regional** — placed in the `svc-app` card (workload row in the three-tier archetype), not inside a VPC
  subnet (unless a VPC-attached Lambda with a subnet ENI is explicitly modelled).
- **Route 53 is global** (always the `glb-global` card; DNS, not a hop). **WAF follows what it protects:** global card
  when it fronts CloudFront, `svc-ops` card when it fronts an ALB; its association is a Flow-page edge only.
- **Service band and workload row:** regional services are grouped into category cards styled like the Flow
  tracks. Supporting cards (Global, Ops & security, CI/CD) sit above the VPC; in the three-tier archetype the
  workload's cards (Application, Messaging, Data & storage, AI / ML) form a row below the VPC, joined to the lane by
  2–4 workload edges with AWS-style numbered callouts, so each system's main path is visible.
- **CloudFront** sits inline with the IGW/ALB row so the inbound path
  `Users → CloudFront → IGW → ALB` is a straight horizontal line.
- Every compute cluster (ECS, EKS) gets a dashed baseline edge to **ECR** for
  image pulls.

---

## 4. Geometry — reasoned, not computed by code

The agent applies house-style constants and derives positions with the formulas and presets in
`coords-cheatsheet.md`. They are applied by hand in the XML, not produced by a layout engine, and the agent
recomputes them in its self-review. The core ideas:

- **Wrap rule:** containers always wrap their content — `az_w = content_right + 40`, `vpc_w = 520 + az_w + 65`,
  `region_w = 85 + vpc_w + 85`, `cloud_w = 247 + region_w + 85`, `border_w = 260 + cloud_w + 113` — and the regional
  card rows of the service band stay left-aligned at the VPC's left edge. Shipped skeleton (D1): AZ 1110, VPC 1695,
  Region 1865, Cloud 2197, border 2570.
- **Fixed:** Cloud `x=260 y=250 h=2155`; Region `x=247 y=285 h=1785`; VPC `x=85 y=300 h=1405` (+240 per extra card row); AZ rows
  `y=80 / 540 / 1000; h=340; spacing=460`; icons 120×120, y=65 in a 250-high subnet.
- **Subnet columns:** `public x=35 | 40 | app | 40 | db`; width 300 (1 icon) / 380 (2); app with a lane = `lane_w + 55`.
- **Hierarchy:** nested `cloud → region → vpc → az → subnet → icon`; scope is the parent chain. The **Flow page is flat**
  with decorative scope boxes.

Derived positions (users y, CloudFront y, regional icon x spread, lane heights,
cluster→DB exit fractions) are computed from the documented formulas each time
rather than copied from another diagram. Default layout is a 3-AZ three-tier,
single prod environment unless the user specifies otherwise.

---

## 5. draw.io XML structure

The agent emits draw.io's uncompressed format directly:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<mxGraphModel grid="1" ...>
  <root>
    <mxCell id="0" />                    <!-- required root -->
    <mxCell id="1" parent="0" />         <!-- required default layer -->

    <!-- containers (Cloud, Region, VPC, AZ, subnet, lane) -->
    <mxCell id="cloud" parent="1" value="AWS Cloud" style="points=...;..." vertex="1">
      <mxGeometry x="260" y="250" width="2197" height="2155" as="geometry" />
    </mxCell>

    <!-- resource icons -->
    <mxCell id="ecs" parent="vpc" value="ECS Fargate" style="shape=mxgraph.aws4.ecs;..." vertex="1">
      <mxGeometry x="765" y="80" width="120" height="120" as="geometry" />
    </mxCell>

    <!-- edges with explicit connection points -->
    <mxCell edge="1" source="alb" target="ecs"
            style="edgeStyle=orthogonalEdgeStyle;exitX=1;exitY=0.5;entryX=0;entryY=0.5;...">
      <mxGeometry relative="1" as="geometry">
        <Array as="points"><mxPoint x="1190" y="1505" /></Array>
      </mxGeometry>
    </mxCell>
  </root>
</mxGraphModel>
```

**Key XML properties:**

| Property | Purpose |
|---|---|
| `parent` | Container hierarchy — icons are children of their subnet/lane/region |
| `exitX/exitY` | Connection point fraction on source icon border (enforces 90° exit) |
| `entryX/entryY` | Connection point fraction on target icon border (enforces 90° entry) |
| `Array as="points"` | Intermediate waypoints for multi-bend paths |
| `style="..."` | Full draw.io style string including stencil, colour, and label position |

Edge routing rules the agent applies (from the conventions file):

- **Inbound path** `Users → CF → IGW → ALB`: all share the same absolute
  y-centre; `exitX=1 exitY=0.5, entryX=0 entryY=0.5`, no waypoints.
- **Cluster → DB**: `exitY` is a computed fraction so the edge exits at the DB's
  y-centre and runs straight horizontally.
- **Baseline edges** (ECR, Secrets): source the lane border, not a task icon.
- **All edges** use `parent="1"` (root).

---

## 6. Stencils

Stencil names follow the draw.io `mxgraph.aws4.<name>` convention
(`mxgraph.azure.<name>`, `mxgraph.gcp2.<name>` for the other providers). The
agent never guesses a stencil name — it verifies each one against
`references/shapes-*.md` before use. Common corrections to watch for:
`elastic_container_service` → `ecs`, `elastic_kubernetes_service` → `eks`,
`certificate_manager` → `certificate_manager_3`.

To add a service, add a row to the relevant `shapes-*.md` catalog.

---

## 7. Self-checks before delivery

There is no generator and no validator. Before delivering, the agent re-reads the XML it wrote and reviews it
against the house-style rules (SKILL.md step 8):

| Check | What it confirms |
|---|---|
| Boundary containment | Every icon sits fully inside its declared container |
| Column alignment | Subnet widths and the wrap rule hold; rows are centred; columns identical across AZ rows |
| Scope correctness | Lambda regional, Route 53 global, WAF scoped to its target, CloudFront inline with IGW/ALB (checked by position) |
| Edge geometry | Inbound path is a straight horizontal line; no arrows run along borders |
| Stencil validity | Every `shape=` key exists in the shape catalog |
| Visual review | A rendered preview is inspected and corrected when one is available |

Deliverables are one editable `.drawio.xml` with one Architecture page and one
Flow page. The Flow page is organised in tracks (request, async, pipeline, AI/ML,
CI/CD, ops) with numbered steps and a steps panel; the self-review confirms track
membership, the legend, at least 6 numbered steps, a one-to-one match between edge
step pills and panel rows, and no edge ports on the bottom of an icon (labels). On both pages it also confirms
that no edge runs through an icon or its label and no filled container is drawn over earlier content (z-order).
Extra `Flow – <Journey>` pages are added only when requested or clearly needed.
