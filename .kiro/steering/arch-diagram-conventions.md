# Architecture diagram conventions

For architecture requests, use `.kiro/skills/arch-diagram/SKILL.md`. Let Kiro reason about the requirements, ask
only topology-changing questions, and keep the user-facing workflow prompt based. The normal deliverable is one
editable Draw.io file with one architecture page and one primary flow page; do not add extra flows unless requested.

**Source precedence (most authoritative first):**
1. `references/coords-cheatsheet.md` — **the only source for geometry numbers** (constants, formulas, presets).
   This file deliberately contains no coordinates: if a number here ever disagrees with the cheatsheet, the
   cheatsheet wins and this file has a bug.
2. `references/skeleton-3az.drawio.xml` — ready-made blank 3-AZ architecture (preset D1). Copy it; fill in the
   topology. Never build containers from scratch.
3. `references/house-style.md` — style strings and layout rules.
4. `references/flow-design.md` + `references/example-flow.drawio.xml` — Flow page design (tracks, pattern library,
   detail checklist, routing) and its worked example; `references/example-architecture.drawio.xml` — worked
   Architecture page (service band, z-order, routing, legend). Copy the look and density, never the services.
5. `diagram examples/Comprinno Architecture Template.drawio.xml` — visual style reference only. Do not copy its
   coordinates, topology, AZ count, service inventory or metadata.

Any recent validated output in `outputs/` can serve as a local reference (untracked, not in the repo).

## Non-negotiables

`SKILL.md` lists seven rules the validator enforces (service band cards, shared legend with line samples, one edge
family, fixed Flow track order with request at the bottom, explicit Flow ports, no overlaps / hidden content,
steps panels sized to content). Build them in from the start; copy the look from
`references/example-architecture.drawio.xml` and `references/example-flow.drawio.xml`.

## Quality gate

After saving a diagram run `python3 .kiro/scripts/validate-drawio.py outputs/<project>/<file>.drawio.xml`, fix
every issue and re-run until it prints `PASS`, and paste the **raw output** in the delivery summary. The validator
enforces the wrap rule, centred rows, subnet columns, lane gaps, straight edges, scope boxes, stencil names and the
flat Flow layout. Use `--allow scenario-b` only for a known false positive (Scenario B-VPC with Public IPv4 /
Data Transfer lines the validator cannot see) and name the reason in the summary. Never edit the validator to
make a diagram pass.

## Layout rules that commonly fail

- **Numbers come from formulas and presets, never from memory or another diagram.** Containers always wrap their
  content (wrap rule), rows are re-centred after every add/delete, subnet columns are `public | app | db` with 40px
  gaps, and a cluster lane sits inside the app-subnet column (35px left / 20px right, `app_w = lane_w + 55`). All
  of it is in the cheatsheet; the skeleton already satisfies it for its layout.
- **Hierarchy is nested; scope is the parent chain:** `cloud → region → vpc → az → subnet → icon`. Regional
  services are `parent=region`, global services `parent=cloud`, VPC-bound resources live in subnets. Do not
  flatten it. Every edge is `parent="1"`.
- **Stencil names — always verify in `references/shapes-aws.md`.** Never guess. Known blank-box traps:
  `elastic_container_service` → `ecs`, `elastic_kubernetes_service` → `eks`, `certificate_manager` →
  `certificate_manager_3`, `cloudwatch` → `cloudwatch_2`.
- **Common wrong values** are listed in the cheatsheet ("Common mistakes"); consult it instead of memory.
- **Pick the archetype that fits** (SKILL.md): three-tier VPC (skeleton, 3 AZ by default; other N: cheatsheet N-AZ
  formulas) for AZ-replicated compute; stage groups for serverless, managed-service and data-pipeline systems. Do
  not force a serverless or pipeline system into empty AZ rows.
- **Baseline services are always included:** CloudWatch, CloudTrail, KMS (`svc-ops` card) and IAM (`glb-global` card), even
  if the user doesn't ask. Other security services (WAF, Secrets Manager, GuardDuty) are optional — only if
  requested or required by the architecture.
- **Size each subnet to its content** and keep dimensions identical across AZ rows. Lane as only content:
  `w = lane_w + 55`. Direct icons: by icon count. Never use the old fixed w=650.
- **Logo:** copy the `brand` cell from the skeleton verbatim. Never re-encode a logo from a local path or reuse a
  stale/truncated blob; keep `strokeColor=none` on the logo cell.
- **Cluster lanes:** lane label style, badge and task rules are in the cheatsheet. Tasks are children of the lane.
  Dual-lane `task_y` gets the +60 label-clearance offset only when the lane label wraps (cheatsheet).
- **Lambda is regional:** place it in the `svc-app` card of the service band. Only a VPC-attached Lambda
  (explicitly modelled, with its subnet ENI) belongs in a subnet.
- **No orphan compute icons:** every EC2/ECS/EKS icon sits inside a subnet or lane, never floating as a VPC child.
- **Title and frame:** the title is `<Project> Architecture Diagram` on the Architecture page and `<Project> Flow Diagram` on the Flow
  page (page tabs stay `Architecture` and `Flow`). The saved file is `outputs/<project>/<project>-architecture-diagram.drawio.xml`. The outer border is filled white (`fillColor=#FFFFFF`) and is the first cell on the page, so nothing sits
  behind it and nothing is hidden by it.
- **Network Firewall** endpoints live in dedicated **firewall subnets** (`fw1..fw3`), the left-most column
  (`fw | public | app | db`, cheatsheet rule 3), never in a public subnet. The public subnet holds NAT only.
- **Egress:** private compute that pulls images or calls AWS / internet APIs needs NAT (one per AZ, public subnets)
  or VPC endpoints — ask; default NAT per AZ as a stated assumption. With a NAT in AZ 2, the ALB → lane edge runs
  through the AZ 1 / AZ 2 gap (cheatsheet).
- **External systems and other accounts:** `ext-*` cards (grey, "External") and `group_account` boxes in a column
  right of the AWS Cloud; the border widens to cover them (cheatsheet).
- **Node groups:** separate node groups in one EKS/ECS lane (for example general and GPU) are dashed Auto Scaling
  group boxes nested in the lane, one stripe per group spanning every AZ the group uses; tasks are children of
  their group (cheatsheet "Cluster lanes").
- **Databases are Multi-AZ by default for production:** Aurora = Writer in db1 + Readers in db2/db3; ElastiCache =
  Primary in db1 + Replicas in db2/db3 (dashed async replication). When the source estimate lists fewer instances,
  say so in the summary: the extra instances are not costed.
- **OpenSearch** is drawn as a regional service (`svc-data` card) unless the user says it runs in VPC mode, in which
  case it goes in the db subnets.
- **Service band, not a flat row:** regional services are grouped in category cards (Ops & security, CI/CD,
  Messaging, Data & storage, AI / ML, Application; ≤ 5 icons each) with the Flow-track palette and pill; global
  services in the `glb-global` card. Cards 30px apart, each row centred; a new row moves the VPC down 240
  (cheatsheet "Service band"). Never drop services to save space.
- **Z-order:** siblings paint in file order. Write the AZ cells before cluster lanes, badges and anything else that
  overlays them; the validator fails a filled container that covers earlier content.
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

- **Architecture page — minimal set only:** inbound path (Users → [CloudFront →] IGW → ALB → lane), ECR (dashed,
  lane → ECR), database (lane → primary DB, dashed replication). **Nothing else:** SQS, SNS, MSK, S3, Bedrock,
  Transcribe, Secrets Manager, CloudWatch, KMS and all service-to-service calls go on the Flow page. The
  Architecture page shows where services are deployed, not how they communicate.
- Connect the load balancer to the **lane border**, not to each task, and the cluster to the **primary database only**.
- **Straight edges:** nodes joined by a horizontal edge share the identical y-centre; lane → DB `exitY` uses three
  decimals (the validator fails any jog over 2px).
- **Inbound path without CloudFront:** `Users → IGW → ALB`, straight, no waypoints. No global-band icon may sit on
  that line; keep global icons in the band.
- Baseline edges (ECR, Secrets) source the **lane border**, never a task icon, and end on the **card** that holds
  the target (never through its label); waypoints per the cheatsheet. Replication: primary right side → channel →
  replica right side.
- **Semantic edge styles** (cheatsheet "Edge styles"): request path blue, data access violet, image pull orange
  dashed, replication magenta dashed; rounded corners; a legend listing the kinds drawn.
- Few essential arrows, short routes, no overlaps, no arrows along container borders. Inspect a rendered preview
  when one is available (CI uploads a skeleton render); otherwise state that no rendering was performed.

## Flow page

The Flow page is the detailed explanation of behaviour: design it with `references/flow-design.md`, geometry
from the cheatsheet "Flow page (v2)".

- **Tracks, not a spine:** one tinted strip per journey type the system really has — `request` always, plus
  `async`, `pipeline`, `ai`, `delivery`, `ops` when their services exist — in the fixed order top → bottom: ops,
  delivery, pipeline, ai, async, request (bottom). Columns are scope (actors | global |
  VPC | regional); the VPC box spans only the VPC tracks.
- **Flat layout:** every node and edge is `parent="1"`; the Cloud / Region / VPC boxes are decorative
  (`container=0`); each node sits in the box of its AWS scope and inside its track strip.
- **Numbered and explained:** every edge starts with a step pill (`1…`, `A1…`, `P1…`, `M1…`, `C1…`, `O1…`); the
  steps panel has one row per pill: hop · what happens · protocol. 10–20 steps for a typical system; never
  fewer than 6.
- **Depth checklist per track:** entry (DNS, edge, WAF, TLS), identity, routing, service calls, data (cache
  hit/miss, writer/reader), async side effects (retries, DLQ), response, ops (secrets, KMS, logs/metrics).
- **Routing:** never through the bottom of an icon (the label is there) and never through another icon or label;
  vertical travel in the gap channels; unavoidable crossings hop (`jumpStyle=arc`).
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
  IPv4 / Data Transfer as billing-only lines). Omission produces no validator error — this diff is the only guard.
- Model the **AWS target** service (the `Service Name` field), not the Azure/external name in a description; map a
  non-AWS line (e.g. "OpenAI/GPT") to its AWS-native stand-in (Amazon Bedrock) and note the substitution.

## Workflow

For the prompt-based workflow, use Kiro's reasoning to create editable Draw.io XML directly from the requirements
and references. There is no generator: the only script is `validate-drawio.py` (plus its regression test). A
supplied YAML spec is a topology source, not a required intermediate format. Use MCP tools only when already
configured and useful for AWS fact checks or native Draw.io editing; never assume an MCP is available.
