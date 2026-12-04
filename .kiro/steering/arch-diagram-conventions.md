# Architecture diagram conventions

For architecture requests, use `.kiro/skills/arch-diagram/SKILL.md`. Let Kiro reason about the requirements, ask
only topology-changing questions, and keep the user-facing workflow prompt based. The normal deliverable is one
editable Draw.io file with one architecture page and one primary flow page; do not add extra flows unless requested.

**Source precedence (most authoritative first):**
1. `references/coords-cheatsheet.md` — **the source for geometry numbers** (constants, formulas, presets), except the
   three-tier Architecture page (`references/architecture-v2.md`) and the Flow page (`references/flow-v2.md`).
   This file deliberately contains no coordinates: if a number here ever disagrees with the cheatsheet, the
   cheatsheet wins and this file has a bug.
2. `references/skeleton-3az.drawio.xml` — ready-made blank 3-AZ architecture (preset D1). Copy it; fill in the
   topology. Never build containers from scratch.
3. `references/house-style.md` — style strings and layout rules.
4. `references/flow-design.md` + `references/example-flow.drawio.xml` — Flow page design (tracks, pattern library,
   detail checklist, routing) and its worked example; `references/example-architecture.drawio.xml` — worked
   Architecture page (service band, z-order, routing, legend). Copy the look and density, never the services.
5. `references/layouts.md` — the shape of both pages: archetype choice, workload row, workload edges, numbered
   callouts, Flow layout patterns, journey-ordered columns, main path, distinctiveness check.
6. `references/collision-checks.md` — the hand-run checks for overlaps (node grid, edge paths, labels, callouts,
   known traps), written as tables in `plan.md` before saving.
7. `diagram examples/Comprinno Architecture Template.drawio.xml` — visual style reference only. Do not copy its
   coordinates, topology, AZ count, service inventory or metadata.

Any recent reviewed output in `outputs/` can serve as a local reference (untracked, not in the repo).

## Non-negotiables

`SKILL.md` lists eleven non-negotiables: service band cards (titles at the top-left, rows left-aligned), shared
legend with line samples, one edge family, fixed Flow track order with request at the bottom, explicit Flow ports,
no overlaps / hidden content, steps panels sized to content, real draw.io logos for external systems (source repo
connected to CI/CD), place-before-route with an edge-trace table, one output file written by you (no part files or
scripts), and each system looking like itself (`references/layouts.md`). Build them in from the start; copy the look from
`references/example-architecture.drawio.xml` and `references/example-flow.drawio.xml`.

## Quality gate — you are the reviewer

There is no script or validator: diagrams are steered by these Markdown files and checked by your own reasoning.
Before saving, re-read the XML you wrote and run the self-review in `SKILL.md` step 8 (inventory, geometry,
z-order, edges, legend, Flow, checklist). Recompute every number from the cheatsheet formulas rather than trusting
what you wrote, trace each edge's absolute points against the icon boxes, and fix every finding. Report in the
delivery summary what you checked and anything you could not verify.

## Layout rules that commonly fail

- **Numbers come from formulas and presets, never from memory or another diagram.** Containers always wrap their
  content (wrap rule), card rows stay left-aligned at the VPC's left edge, subnet columns are `public | app | db` with 40px
  gaps, and a cluster lane sits inside the app-subnet column (35px left / 20px right, `app_w = lane_w + 55`). All
  of it is in the cheatsheet; the skeleton already satisfies it for its layout.
- **Hierarchy is nested; scope is the parent chain:** `cloud → region → vpc → az → subnet → icon`. Regional
  services are children of their `svc-*` card (card `parent=region`), global services children of the
  `glb-global` card (card `parent=cloud`), VPC-bound resources live in subnets. No service icon is a direct child of
  `region` or `cloud` (inline CloudFront excepted). Do not
  flatten it. Every edge is `parent="1"`.
- **Stencil names — always verify in `references/shapes-aws.md`.** Never guess. Known blank-box traps:
  `elastic_container_service` → `ecs`, `elastic_kubernetes_service` → `eks`, `certificate_manager` →
  `certificate_manager_3`, `cloudwatch` → `cloudwatch_2`.
- **Common wrong values** are listed in the cheatsheet ("Common mistakes"); consult it instead of memory.
- **Pick the archetype that fits** (`references/layouts.md` A1, reason written in `plan.md`): three-tier VPC
  (skeleton, 3 AZ by default; other N: cheatsheet N-AZ formulas) only when AZ placement carries information
  (ECS/EKS/EC2 tiers, Multi-AZ databases); stage groups for serverless, managed-service and data-pipeline systems.
  Do not force a serverless or pipeline system into empty AZ rows.
- **Show the workload:** in the three-tier archetype the workload's own cards (Application, Messaging, Data &
  storage, AI / ML) form a workload row below the VPC, in journey order, joined to the lane by 2–4 workload edges;
  3–6 black numbered callouts (Flow step tokens) mark the main path (`layouts.md` A2–A4). Subnet tiers the design
  does not have get no column; tiers that exist but hold no icon are slim (`layouts.md` A5).
- **Baseline services are always included:** CloudWatch, CloudTrail, KMS (`svc-ops` card) and IAM (`glb-global` card), even
  if the user doesn't ask. Other security services (WAF, Secrets Manager, GuardDuty) are optional — only if
  requested or required by the architecture.
- **Size each subnet to its content** and keep dimensions identical across AZ rows. Lane as only content:
  `w = lane_w + 55`. Direct icons: by icon count. Never use the old fixed w=650.
- **Logo:** copy the `brand` cell from the skeleton verbatim. Never re-encode a logo from a local path or reuse a
  stale/truncated blob; keep `strokeColor=none` on the logo cell.
- **Cluster lanes:** lane label style, badge and task rules are in the cheatsheet. Tasks are children of the lane.
  Dual-lane `task_y` gets the +60 label-clearance offset only when the lane label wraps (cheatsheet).
- **Lambda is regional:** place it in the `svc-app` card (workload row in the three-tier archetype). Only a VPC-attached Lambda
  (explicitly modelled, with its subnet ENI) belongs in a subnet.
- **No orphan compute icons:** every EC2/ECS/EKS icon sits inside a subnet or lane, never floating as a VPC child.
- **Title and frame:** the title is `<Project> Architecture Diagram` on the Architecture page and `<Project> Flow Diagram` on the Flow
  page (page tabs stay `Architecture` and `Flow`). The saved file is `outputs/<project>/<project>-architecture-diagram.drawio.xml`, **one file** written by you (create, then append sections to the same file when it is long). Never part files, never `.sh`/`.py` assembly scripts, never ask the user to assemble anything. Escape quotes, `<` and `&` inside every `value="…"` (a raw `"` in panel text breaks the whole file). The outer border is filled white (`fillColor=#FFFFFF`) and is the first cell on the page, so nothing sits
  behind it and nothing is hidden by it.
- **Network Firewall** endpoints live in dedicated **firewall subnets** (`fw1..fw3`), the left-most column
  (`fw | public | app | db`, cheatsheet rule 3), never in a public subnet. The public subnet holds NAT only.
- **Egress:** private compute that pulls images or calls AWS / internet APIs needs NAT (one per AZ, public subnets)
  or VPC endpoints — ask; default NAT per AZ as a stated assumption. With a NAT in AZ 2, the ALB → lane edge runs
  through the AZ 1 / AZ 2 gap (cheatsheet).
- **External systems and other accounts:** drawn with their **draw.io logo** (`shapes-thirdparty.md`), never an
  empty box. A source repo (GitHub/GitLab/Bitbucket) sits left of the AWS Cloud, level with the CI/CD card, with an
  edge into the pipeline. SaaS / on-prem go in a `Third-party` card, and other AWS accounts in `group_account` boxes,
  both right of the AWS Cloud; the border widens to cover them (cheatsheet). Every external system has an edge.
- **Node groups:** separate node groups in one EKS/ECS lane (for example general and GPU) are dashed Auto Scaling
  group boxes nested in the lane, one stripe per group spanning every AZ the group uses; tasks are children of
  their group (cheatsheet "Cluster lanes").
- **Databases are Multi-AZ by default for production:** Aurora = Writer in AZ1 + Readers in AZ2/AZ3; ElastiCache =
  Primary + Replicas; each drawn as one **data lane** over the db column, no replication edges (`layouts.md` A6).
  When the source estimate lists fewer instances,
  say so in the summary: the extra instances are not costed.
- **OpenSearch** is drawn as a regional service (`svc-data` card) unless the user says it runs in VPC mode, in which
  case it goes in the db subnets.
- **Service band, not a flat row:** supporting regional services (and, outside the three-tier archetype, all
  regional services) are grouped in category cards (Ops & security, CI/CD,
  Messaging, Data & storage, AI / ML, Application; ≤ 5 icons each) with the Flow-track palette; the card name is a
  horizontal pill at the card's **top-left**. Global services in the `glb-global` card. Cards 30px apart, rows
  **left-aligned** at the VPC's left edge (the global card too), as in the Tevico reference; a new row moves the VPC down 240
  (cheatsheet "Service band"). Never drop services to save space.
- **Z-order:** siblings paint in file order. Write the AZ cells before cluster lanes, badges and anything else that
  overlays them; a filled container written later covers earlier content.
- **One designer, two pages:** same title block and context line, same legend component (real line samples,
  top right), same palette, same two-line labels, same 3px rounded lines with arc jumps and pill labels.
- **S3 placement:** S3 as a CloudFront static-site origin goes in the `glb-global` card. S3 as the primary
  object/document store goes in the `svc-data` card. The `svc-ops` card is for monitoring/security services only.
- **ECR:** every ECS/EKS lane has a dashed `pull image` edge to ECR.
- **Bastion / jump boxes:** AZ1 (preferred) or AZ3 public subnets, never AZ2 (its public subnet shares the y-level of
  the ALB→cluster edge).
- **Internal ALB:** the external ALB stays inline with the IGW row; an internal ALB goes in the AZ1 or AZ2 public
  subnet (not AZ3) and connects from the cluster to backend services, not from the IGW.
- **CloudFront** only if the user explicitly asks; never infer it from S3 or a load balancer. It is a network hop:
  inline with the IGW/ALB row so `Users → CloudFront → IGW → ALB` is one straight horizontal line.
- **Route 53** is DNS, not a hop: always the `glb-global` card, never inline, never an edge on the Architecture page.
- **WAF follows what it protects** (AWS WAF is regional except when attached to CloudFront): fronting CloudFront →
  `glb-global` card; fronting an ALB / API Gateway → `svc-ops` card. No WAF edge on the Architecture page; the association is a
  dashed "inspect" edge on the Flow page.
- **Environment scope:** a single environment (prod only) unless the user explicitly asks for more.

## Edges

- **Architecture page — the allowed set:** inbound path (Users → [CloudFront →] IGW → ALB → lane), ECR (dashed,
  lane → ECR), database (compute lane → data lane), and 2–4 workload edges: through the VPC endpoints bar when
  the design uses endpoints (straight drops to the cards, `layouts.md` A6), otherwise from the lane bottom (A3);
  ≤ 12 edges in all, ≤ 18 on the v2 three-tier layout (`architecture-v2.md` §8). Route 53, Secrets Manager, CloudWatch, KMS, WAF and calls
  between workload services go on the Flow page. The Architecture page shows where services are deployed and the
  workload's main path; the Flow page shows every hop.
- Connect the load balancer to the **lane border**, not to each task, and the compute lane to the **data lane**.
- **Three-tier presentation** (`layouts.md` A6, geometry `architecture-v2.md`): Edge & global card on the left,
  service band, tier headings, AZ rows with vertical labels, lanes for every multi-AZ service, the VPC endpoints bar
  when endpoints are used, the workload row, legend and notes in a right column outside the cloud, step pills on edges.
- **Straight edges:** nodes joined by a horizontal edge share the identical y-centre; lane → DB `exitY` uses three
  decimals (a jog over 2px is a visible kink).
- **Inbound path without CloudFront:** `Users → IGW → ALB`, straight, no waypoints. No global-band icon may sit on
  that line; keep global icons in the band.
- Baseline edges (ECR, Secrets) source the **lane border**, never a task icon, and end on the **card** that holds
  the target (never through its label); waypoints per the cheatsheet. No line through a tier heading, pill or AZ label.
- **Semantic edge styles** (cheatsheet "Edge styles"): request path blue, data access violet, image pull orange
  dashed, private AWS API slate dashed, replication (cross-Region only) magenta dashed; rounded corners; a legend
  listing the kinds drawn.
- Few essential arrows, short routes, no overlaps, no arrows along container borders. Inspect a rendered preview
  when one is available (CI uploads a skeleton render); otherwise state that no rendering was performed.

## Flow page

The Flow page is the detailed explanation of behaviour: design it with `references/flow-design.md`, geometry
from `references/flow-v2.md`.

- **Tracks, not a spine:** one tinted strip per journey type the system really has — `request` always, plus
  `async`, `pipeline`, `ai`, `delivery`, `ops` when their services exist — in the fixed order top → bottom: ops,
  delivery, pipeline, ai, async, request (bottom). Scope boxes stay (actors | global | region with the VPC box
  inside), but within them **columns follow the order the dominant journey reaches the nodes**, and the dominant
  track takes its **layout pattern** (R request line, E hub and spokes, S stage columns, T two phases, D delivery
  line). Its happy path is 4 px; branches are 2 px with a condition prefix (`layouts.md` B1–B3).
- **Flat layout:** every node and edge is `parent="1"`; the Cloud / Region / VPC boxes are decorative
  (`container=0`); each node sits in the box of its AWS scope and inside its track strip.
- **Numbered and explained:** every edge starts with a step pill (`1…`, `A1…`, `P1…`, `M1…`, `C1…`, `O1…`); the
  steps panel has one row per pill: hop · what happens · protocol. 10–20 steps for a typical system; never
  fewer than 6.
- **Depth checklist per track:** entry (DNS, edge, WAF, TLS), identity, routing, service calls, data (cache
  hit/miss, writer/reader), async side effects (retries, DLQ), response, ops (secrets, KMS, logs/metrics).
- **Routing — place first, then route** (`flow-design.md` §6): a straight edge only joins neighbours (no node
  between them); a node calling three or more others gets its targets stacked in a second row; one connection point per edge (port
  ledger: side × 0.25/0.5/0.75, never shared by an incoming and an outgoing edge),
  no shared segments; never through the bottom of an icon, another icon or a label; vertical travel in the gap
  channels with explicit waypoints; labels ≤ 10 characters between neighbours, kept clear of icons and other labels;
  unavoidable crossings hop (`jumpStyle=arc`). Write the edge-trace table in `plan.md`, with every row reading "none".
- **External systems:** logos from `shapes-thirdparty.md`; a source repo sits in the actor column of the CI/CD track
  and starts step `C1` into the pipeline.
- **Route 53:** a dotted `Users → Route 53` "DNS lookup" step; the record's target (CloudFront or the ALB, never
  the IGW) is named in the panel text.
- Extra journeys that do not fit: a page `Flow – <Journey>`, only when asked or clearly needed (ask first).

## Sources: cost estimates and migration sheets

- A cost estimate or service inventory is **not a wiring diagram**. State the inferred data/request path as an
  assumption; if load balancers are ambiguous (e.g. ALB and NLB, no routing description) write the assumption
  ("Assumed ALB → app tier, NLB → data tier") and ask the user to confirm before drawing the edges.
- **Read every group before building.** One workload can be split across several top-level groups; AI/ML,
  monitoring and networking lines often live only in a secondary group. Enumerate the union of services, then diff
  the final icon set against it: every service is drawn or skipped with a stated reason (EBS via its host; Public
  IPv4 / Data Transfer as billing-only lines). Omission is easy to miss — this diff is the only guard.
- Model the **AWS target** service (the `Service Name` field), not the Azure/external name in a description; map a
  non-AWS line (e.g. "OpenAI/GPT") to its AWS-native stand-in (Amazon Bedrock) and note the substitution.

## Workflow

For the prompt-based workflow, use Kiro's reasoning to create editable Draw.io XML directly from the requirements
and references. There is no generator and no script of any kind: Kiro reasons, writes the XML and reviews it itself. A
supplied YAML spec is a topology source, not a required intermediate format. Use MCP tools only when already
configured and useful for AWS fact checks or native Draw.io editing; never assume an MCP is available.
