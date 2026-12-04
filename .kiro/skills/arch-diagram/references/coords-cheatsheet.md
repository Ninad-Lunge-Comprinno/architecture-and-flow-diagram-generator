# Coordinate Cheatsheet

> **Three-tier Architecture page: use `architecture-v2.md` instead.** Its numbers (2560 px page, 72 px icons,
> lanes, right column) replace this file's Architecture numbers. This file stays the source for the Flow page and for
> the other archetypes.
>
> **Flow page: use `flow-v2.md`** (tracks at y 320 + 320·k, columns 120 / 380 / 660 / 1000 + 280·k, 2420 px frame);
> it replaces the "Flow page (v2)" numbers below.

> **Single source of truth** for every geometry number. `house-style.md` holds style strings and rules
> only; steering and SKILL point here. Do not copy numbers into other files.
>
> - **Constants** — fixed dimensions that define the scale. Copy verbatim.
> - **Formulas / presets** — computed from the constants. Never copy another diagram's output; use a
>   preset below or recompute.
> - Recompute every number in the self-review (SKILL.md step 8): wrap rule, left-aligned card rows, subnet columns,
>   lane gaps, straight edges and scope boxes. A wrong number is a visible defect.

## The six rules

1. **Wrap rule (containers always wrap their content — no threshold, no "trim later"):**
   `az_w = content_right + 40`, `vpc_w = 520 + az_w + 65`, `region_w = 85 + vpc_w + 85`,
   `cloud_w = 247 + region_w + 85`, `border_w = 260 + cloud_w + 113`. `content_right` is the right edge of the
   right-most subnet (AZ-relative). Insets 520 / 85 / 247 are fixed. Do **not** scale containers
   proportionally. No rounding of widths.
2. **Service band (titled cards), rows left-aligned:** regional services sit in category cards (`svc-*`, parent
   region), global services in `glb-global` (parent cloud). Each card's **title pill is at the top-left** (never a
   vertical pill on the left). Card `w = 20 + 160·n`, `h = 220`, icons at `x = 30 + 160·k, y = 50`. Rows start at the
   **VPC's left edge** (region-relative `x = 85`), cards 30px apart; the global card is at cloud-relative `x = 332`
   (the same absolute x). Regional rows at `y = 40 + 240·r`, global card at `y = 45`; `vpc.y = 300 + 240·(rows − 1)`.
   See "Service band".
3. **Subnet columns:** `public x=35 | 40 | app | 40 | db`, same in every AZ row. **Optional firewall column**
   (only when AWS Network Firewall is in scope): `fw x=35 w=300 | 40 | public | 40 | app | 40 | db`, subnet ids `fw1..fw3`,
   endpoints are children of the `fw` subnet (never the public subnet); everything right of it shifts by 340 and the wrap
   rule applies unchanged (`content_right` is still the right-most subnet edge). Width by icon count: 1 → 300,
   2 → 380, 3 → 520. **Lane exception:** `app_w = lane_w + 55` (35px left / 20px right gap), single or dual lanes.
4. **Hierarchy (nested, scope = parent chain):** `cloud → region → vpc → az → subnet → icon`. Regional services
   are children of their `svc-*` card (the card's parent is `region`); global services are children of the
   `glb-global` card (its parent is `cloud`); no service icon is a direct child of `region` or `cloud` (inline
   CloudFront is the only exception). The VPC is a child of the Region. All edges `parent="1"`.
5. **Scope is checked by position, not only by parent:** VPC box inside Region box; VPC-bound icons inside the VPC;
   regional-only services inside the Region and outside the VPC; global services inside the Cloud and outside
   the Region.
6. **Flow page is flat and organised in tracks** (all nodes `parent="1"`, absolute coordinates, decorative scope boxes,
   tinted track strips, numbered steps, steps panel) — see "Flow page (v2)" and `flow-design.md`.

## ⚡ Presets (3-AZ, copy directly; for other layouts apply rules 1–3)

| Preset | public / app / db w | content_right | AZ | VPC | Region | Cloud | Border |
|---|---|---|---|---|---|---|---|
| **D1 (shipped skeleton)** single lane, 1-icon public | 300 / 355 / 300 | 1070 | 1110 | 1695 | 1865 | 2197 | 2570 |
| D2 dual lanes, 1-icon public | 300 / 555 / 300 | 1270 | 1310 | 1895 | 2065 | 2397 | 2770 |
| D3 NAT+Bastion (2-icon public), single lane | 380 / 355 / 300 | 1150 | 1190 | 1775 | 1945 | 2277 | 2650 |

Card rows never depend on the preset: regional rows start at region-relative x = 85, the global card at
cloud-relative x = 332. Card x within a row: `x_0 = 85`, `x_(j+1) = x_j + w_j + 30`.

**Lane values (vpc-relative; `lane_x = az_x + app_x + 35`):**

| Element | D1 / D2 (app_x=375) | D3 (app_x=455) |
|---|---|---|
| single lane x / y / w / h | **930** / 170 / 300 / 1110 | **1010** / 170 / 300 / 1110 |
| single-lane badge (45×45) | x=938 y=178 | x=1018 y=178 |
| single-lane app_w / db_x (az-rel) | 355 / **770** | 355 / **850** |
| dual lanes (w=240) x1 / x2 | 930 / 1190 | 1010 / 1270 |
| dual app_w / db_x (az-rel) | 555 / **970** | 555 / **1050** |
| task_x (lane-relative) single / dual | 90 / 60 | 90 / 60 |
| task_y (lane-relative) AZ-1/2/3 | 25 / 485 / 945 (dual with a wrapping label: 85 / 545 / 1005) | same |
| lane→DB `exitY` AZ-1 / AZ-2 / AZ-3 | **0.077 / 0.491 / 0.905** (3 decimals — see "Straight edges") | same |
| no lane, 1 direct app icon: app_w / db_x | 300 / 715 (pub 300) or 795 (pub 380) | |

N-AZ values: `igw_y = 190 + 230×(N−1)`, `users_y = 835 + igw_y + B`, `cf_cloud_y = 585 + igw_y + B`,
`lane_h = 190 + 460×(N−1)` with `B = 240·(band rows − 1)` (N=3, one band row: 650 / 1485 / 1235 / 1110). Region, VPC
and Cloud heights each grow by 460 per extra AZ and by 240 per extra band row.

---

## Canvas & frame (constants)

| Cell | x | y | w | h | Notes |
|------|---|---|---|---|-------|
| border | 0 | -40 | `cloud_x + cloud_w + 113` (2570 for D1) | `cloud_h + 370` (2525) | `strokeWidth=3; fillColor=#FFFFFF; strokeColor=#000000` (white, first cell: nothing is hidden) |
| brand (logo) | 30 | 50 | 240.9 | 50 | copy the cell from the skeleton (embedded blob, `strokeColor=none`) |
| title block | 300.9 | 0 | 760 | 200 | text cell, parent=1: `<Project> Architecture Diagram` (Flow page: `<Project> Flow Diagram`), grey context line, Version / Date / Creator / Reviewer |

## Container hierarchy (x/y/h constants; widths from the wrap rule)

| Cell | parent | x | y | w | h |
|------|--------|---|---|---|---|
| cloud | root(1) | 260 | 250 | wrap (D1 2197) | 2155 (+240 per extra band row) |
| region | cloud | 247 | 285 | wrap (D1 1865) | 1785 (+240 per extra band row) |
| vpc | region | 85 | 300 (+240 per extra band row) | wrap (D1 1695) | 1405 |
| az1 | vpc | 520 | 80 | wrap (D1 1110) | 340 |
| az2 | vpc | 520 | 540 | same | 340 |
| az3 | vpc | 520 | 1000 | same | 340 |

AZ height = **340**, AZ y-spacing = **460**. Absolute origins (3-AZ, one band row): vpc_abs = (592, 835); region_abs = (507, 535).

## Entry column (constants, N=3)

| Cell | parent | x | y | w | h |
|------|--------|---|---|---|---|
| igw | vpc | -60 | 650 | 120 | 120 |
| alb | vpc | 160 | 650 | 120 | 120 |

For other AZ counts use `igw_y = 190 + 230×(N−1)`.

## Subnets inside each AZ

| Subnet | parent | x | y | w | h | style |
|--------|--------|---|---|---|---|-------|
| public | azN | 35 | 50 | 300 (1 icon) / 380 (2) | 250 | fill `#E9F3E6` stroke `#248814` |
| app | azN | pub_x + pub_w + 40 | 50 | 300 (1 icon) / lane_w+55 (lane) | 250 | fill `#E6F2F8` stroke `#147EBA` |
| fw (optional, Network Firewall endpoints) | azN | 35 | 50 | 300 | 250 | fill `#FCE9EB` stroke `#DD344C`; public/app/db x shift by 340 |
| db | azN | app_x + app_w + 40 | 50 | 300 (1) / 380 (2) | 250 | fill `#CCE5FF` stroke `#147EBA` |

**Consistency:** if public, app and db each hold one icon, all three are w=300. Never widen app "because it's
compute" (the old w=650 default is wrong). Gaps between subnet columns are 40.

Icons inside subnets: 120×120, **y=65**, `x = (subnet_w − n×120 − (n−1)×40) / 2` (w=300, n=1 → 90; w=380, n=2 → 40 / 200).

## Service band (regional + global services in cards)

The band replaces the old flat icon rows. Cards share the Flow page's track palette and pill, so both pages read
as one design. **Three-tier archetype:** the band holds only `glb-global`, `svc-ops` and `svc-delivery`; the
workload's own cards (`svc-app`, `svc-async`, `svc-data`, `svc-ai`) go in the **workload row below the VPC**
(`layouts.md` A2), in the order the main journey reaches them. Stage-group archetypes: the workload is in the stage
groups and the band holds only supporting services too. Card `id` prefix `svc-` (regional, parent `region`) or `glb-` (global, parent `cloud`). The layout
follows the reference Tevico diagram: group names at the top, everything aligned to one left edge.

| Card (id) | Title (pill w) | Pill / tint | Services |
|---|---|---|---|
| `glb-global` | Global (84) | `#2563EB` / `#EFF6FF` | Route 53, IAM, a WAF fronting CloudFront, S3 static origin, IAM Identity Center |
| `svc-ops` (baseline) | Ops &amp; security (152) | `#475569` / `#F1F5F9` | CloudWatch, CloudTrail, KMS (always), Secrets Manager, ACM, Cognito, GuardDuty, Config, a WAF fronting an ALB / API Gateway |
| `svc-app` | Application (126) | `#2563EB` / `#EFF6FF` | regional compute and APIs: Lambda, API Gateway, App Runner, AppSync |
| `svc-async` | Messaging (110) | `#DB2777` / `#FDF2F8` | SQS, SNS, EventBridge, Step Functions, Kinesis |
| `svc-data` | Data &amp; storage (152) | `#7C3AED` / `#F5F3FF` | S3, DynamoDB, OpenSearch Serverless, Glue, Athena |
| `svc-ai` | AI / ML (92) | `#0D9488` / `#F0FDFA` | Bedrock, SageMaker, Textract, Transcribe, Comprehend, Rekognition |
| `svc-delivery` | CI/CD (76) | `#EA580C` / `#FFF7ED` | ECR, CodePipeline, CodeBuild, CodeDeploy |

```
card        w = 20 + 160·n  (n = 1…5 icons: 180 / 340 / 500 / 660 / 820),  h = 220
            style rounded=1;arcSize=6;whiteSpace=wrap;html=1;container=1;pointerEvents=0;collapsible=0;recursiveResize=0;fillColor=<tint>;strokeColor=none;verticalAlign=top;align=left;
title pill  id <card>-label, child of the card, TOP-LEFT, horizontal: x=16 y=12 w=<pill w from the table> h=28
            style rounded=1;arcSize=50;whiteSpace=wrap;html=1;fillColor=<pill>;strokeColor=none;fontColor=#FFFFFF;fontStyle=1;fontSize=14;align=center;verticalAlign=middle;
            (other titles: pill w = 32 + 8.5·characters, rounded up to an even number; never horizontal=0)
icons       children of the card: x = 30 + 160·k, y = 50 (k = 0…n−1), 120×120; labels ≤ 2 lines (name ≤ 16 chars)
row         left-aligned: x_0 = 85 (region-relative, = the VPC's left edge), x_(j+1) = x_j + w_j + 30;
            row_w = Σ w + 30·(cards − 1) ≤ region_w − 170, else start a new row
global      glb-global at cloud-relative x = 332 (= region x 247 + 85: same left edge as the regional rows), y = 45
rows        regional rows at region-relative y = 40 + 240·r; global card at cloud-relative y = 45 (one row)
shift       vpc.y = 300 + 240·(rows − 1); region h, cloud h, border h, users_y, CloudFront y, vpc_abs_top all + 240 per extra row
```

Row order: fill row 0 with `svc-ops` and the largest cards, and start the next row (again at x = 85) when a card does
not fit. **`svc-delivery` is the first (left-most) card of the last row**, the row nearest the VPC. From there, the
repo's edge enters from the left and the ECR pull comes up from the lane, and neither crosses another card. More than 5 services in one category → split it (e.g. "Ops" and
"Security"). Empty categories have no card. Inside `svc-delivery`, the pipeline service is icon k = 0
(CodePipeline, or CodeBuild when there is no pipeline), then CodeBuild / CodeDeploy, then ECR last.

```
┌ AWS Cloud ──────────────────────────────────────────────┐
│         ┌[Global]──────────────────┐                     │
│         │ Route 53   WAF    IAM    │                     │
│         └──────────────────────────┘                     │
│  ┌ Region ─────────────────────────────────────────────┐ │
│  │      ┌[CI/CD]─────────┐ ┌[Ops & security]────────┐  │ │
│ GH ───────▶ Pipeline  ECR │ │ CloudWatch Trail  KMS  │  │ │
│  │      └────────────────┘ └────────────────────────┘  │ │
│  │      ┌ VPC ───────────────────────────────────────┐ │ │
│  │      │ ...                                         │ │ │
```


## Users, CloudFront and the global card

```
users_abs_y_centre = vpc_abs_y + igw_y + 60 = 835 + 650 + 60 = 1545   [N=3, one band row]
users_y = 1485   users_x = 60  (any x ≤ cloud_abs_x − 160 = 100 passes)
```

| Cell | parent | x | y |
|---|---|---|---|
| users | root(1) | 60 | igw_abs_y_centre − 60 |
| CloudFront (only if requested) | cloud | 72 | 1235 [N=3, one band row] — inline with IGW, `Users → CF → IGW → ALB` straight, `exitX=1 exitY=0.5 entryX=0 entryY=0.5`, no waypoints |
| Route 53, IAM, S3 (CloudFront origin), CloudFront WAF | `glb-global` card | 30 + 160·k (left→right: Route 53, WAF, IAM, S3) | 50 |

- **Route 53 is DNS, not a network hop:** always the global card, never inline, **no Route 53 edges on the Architecture page**.
- **WAF follows what it protects** (AWS WAF is regional except when attached to CloudFront): fronting CloudFront →
  `glb-global` card; fronting an ALB / API Gateway → `svc-ops` card. Never root, never in
  the VPC. **No WAF edge on the Architecture page** (the association is a Flow-page edge).
- Inbound path without CloudFront: `Users → IGW → ALB`, one straight horizontal line.

## External systems and other accounts

External systems are drawn with **their real logo** from the draw.io library (`shapes-thirdparty.md`), never an
empty or dashed box. Every external system has an edge.

**Source repo (GitHub / GitLab / Bitbucket / external CI), left of the cloud, like the reference Tevico diagram:**

```
icon         id ext-<name> (e.g. ext-github), parent 1, 100×100, logo style from shapes-thirdparty.md
x            70                       (centre 120 = the Users column; cloud starts at 260)
y            635 + 240·r              (r = svc-delivery's row = the last band row; centre = the pipeline icon's 685 + 240·r)
edge e-src   ext-<name> → the pipeline icon (k = 0 of svc-delivery), exitX=1 exitY=0.5 entryX=0 entryY=0.5,
             straight, no waypoints; delivery colour #EA580C, dashed 8 6 (event), tag "push · webhook"
```

The edge runs straight right, crossing only the cloud and region borders and the card's left padding. That is
why `svc-delivery` is the first card of its row and the pipeline is its first icon. With one band row, r = 0 and
y = 635; with two, y = 875.

**Other external systems (SaaS, payments, chat, partner APIs, on-prem), right of the cloud:**

```
column x     ext_x = cloud_x + cloud_w + 80         (parent 1, absolute)
ext card     id ext-<group>, w = 20 + 160·n, h = 220, fillColor=#F3F4F6, title pill "Third-party" (w 126) #6B7280,
             same card style and title pill as the service band (top-left)
  item       logo icon (shapes-thirdparty.md), child of the card: x = 40 + 160·k, y = 55, 100×100
             (label: bold name + grey sub-line); AWS icons only for other AWS accounts' services
account box  group_account container (grIcon=mxgraph.aws4.group_account), parent 1, below the ext cards, 40px apart
y            align a card's y-centre with the card / service it connects to, so the edge is straight
border       border_w = max(cloud_x + cloud_w + 113, right-most ext item + 60, notes_x + 640 with a notes panel);
             legend re-placed
edges        from the logo icon (exitX=0 exitY=0.5) to the target card's or icon's side, straight
```

## Baseline services

Always drawn: CloudWatch, CloudTrail, KMS in `svc-ops`; IAM in `glb-global`. Everything else only when requested or
required, each in the card of its category (Service band table).

---

## Cluster lanes (children of vpc)

One tall, transparent lane (orange outline) shows one logical ECS/EKS service replicated across AZs. It overlays
the app subnets and crosses the inter-AZ gaps on purpose; do not split it per AZ or convert a subnet into a
service container. The lane renders **inside the app-subnet column**.

```
lane_x = az_x + app_x + 35                 (35px left gap; D1: 930, D3: 1010)
lane_y = az1_y + 50 + 40 = 170             (40px for the subnet label)
lane_w = app_w − 55                        (single 300; dual lanes 240 each, 20px apart)
lane_h = (az3_y + 50 + 250 − 20) − lane_y = 1110   [N=3]
```

- **Width:** `lane_w = 120 + 2×pad`, pad ≥ 60. Short label → 300 (single); label > 20 characters → 480 (then
  `app_w = 535`); dual lanes 240 each (`app_w = 2×240 + 20 + 55 = 555`).
- **Node groups:** to separate node groups in one EKS/ECS lane, add dashed Auto Scaling group boxes
  (`group_auto_scaling_group`, house-style §6) as children of the lane, one stripe per group, and parent the task icons to
  the group (a node group nested in a lane is a valid task parent). Leave ~40px under the group header.
- **Tasks are children of the lane (or of a node group inside it)** (`parent=<lane id>`): `task_x = (lane_w − 120)/2` (single 90, dual 60),
  `task_y = az_y + 175 − 60 − lane_y` → 25 / 485 / 945. Keep the AWS Fargate stencil; do not draw arrows between replicas.
- **Dual-lane label clearance:** add +60 to `task_y` (85 / 545 / 1005) **only when the lane label wraps** (label
  > ~20 characters at fontSize 14 in a 240-wide lane). Short labels ("Amazon EKS") keep 25 / 485 / 945.
- **Badge** 45×45, `parent=vpc`, at `x = lane_x + 8`, `y = lane_y + 8 = 178`.
- The main request path connects to the **lane border** at the middle AZ row, not to each task.

## Lane label style (constant)

Always use these to prevent label overlapping the badge icon:
```
fontSize=14; spacingLeft=55; align=left; strokeWidth=3
```

---

### Straight edges (lane → database, |dy| ≤ 2px)

```
exitY = (db_abs_y_centre − lane_abs_top) / lane_h          # use 3 DECIMALS: 0.077, 0.491, 0.905
db_abs_y_centre = vpc_abs_y + az_y + 50 + 65 + 60 ; lane_abs_top = vpc_abs_y + lane_y   (vpc_abs_y = 835, one band row)
```

`0.08` is a ~4px jog and `0.91` for AZ-3 a ~5px jog — always three decimals. Recompute whenever the DB's AZ row or
the lane y changes. Two edges into the same db subnet must leave at different `exitY` (or the second enters from the
top with waypoints); never route two edges from one exit point to adjacent icons.

### Architecture page edges — allowed set

1. Inbound path: Users → (CloudFront →) IGW → ALB → cluster lane (solid).
2. ECR: lane → ECR (dashed, "pull image") for **every** ECS/EKS lane.
3. Database: compute lane → **data lane** (solid, straight across an AZ gap; `layouts.md` A6). A store with a node in
   every AZ is a data lane with writer / readers inside: **no replication edges**. The replication routing below is
   only for a cross-Region replica or a store drawn without a lane.
4. **Workload edges (2–4):** lane bottom → each workload card the main journey calls (`layouts.md` A3), plus 3–6
   black numbered callouts on the request path and the workload edges (`layouts.md` A4). Total ≤ 12 edges.

**ALB → lane with a NAT in AZ 2:** the straight line at the IGW/ALB row would cross the AZ 2 public subnet. Leave the
ALB right, turn at `x = alb_abs_right + 40`, run along the AZ 1 / AZ 2 gap (`y = vpc_abs_y + (az1_y + 340 + az2_y)/2`),
enter the lane at `entryY = (gap_y_vpc − lane_y) / lane_h` (3 decimals; 0.279 for N=3).

**Replication routing (cross-Region or no data lane only):** leave the primary's **right** side, run down a channel right of the DB icons (still inside
the db subnet column), enter each replica's **right** side (`entryX=1 entryY=0.5`). Never through the bottom of an
icon: its label is there. **One replica:** `exitY=0.5`, channel `x = icon_abs_right + 30`. **Two replicas:** each edge
gets its own exit port and channel so they share no port or segment: the nearer replica takes `exitY=0.75` and the
near channel (`+30`), the farther replica takes `exitY=0.25` and the far channel (`+60`); the near edge then never
crosses the far one.

Everything else (calls between workload services, Secrets Manager, CloudWatch, KMS, Route 53, WAF, a second call
to the same workload card) is a **Flow-page** edge. All edges `parent="1"`.

### ECR / baseline edge waypoints

Source the **lane border** (`exitX=0.5 exitY=0`), never a task icon. The target is the **card** that holds ECR
(`svc-delivery`), entering its bottom border under the ECR icon — never ECR's own bottom (its label is there).
Route the horizontal run through the gap between the band (card bottoms) and the VPC top, 12px above the VPC:

```
vpc_abs_top = cloud_y + region_y + vpc_y = 250 + 285 + 300 = 835        (+240 per extra band row)
waypoint_y  = vpc_abs_top − 12 = 823
lane_abs_xc = vpc_abs_x + lane_x + lane_w/2                              (vpc_abs_x = 260 + 247 + 85 = 592)
icon_abs_xc = region_abs_x + card_x + 30 + 160·k + 60                    (region_abs_x = 507)
target      = svc-delivery, entryX = (30 + 160·k + 60) / card_w (3 decimals), entryY = 1
waypoints: (lane_abs_xc, 823), (icon_abs_xc, 823)
```

Label it with a short tag ("pull"). Task icons inside a lane keep a **one-line** label ("Fargate Task"): the lane
label names the service, and a second line would hit the lane border.

## Icon style (copy verbatim — change only resIcon and fillColor)

```
sketch=0;points=[[0,0,0],[0.25,0,0],[0.5,0,0],[0.75,0,0],[1,0,0],[0,1,0],[0.25,1,0],[0.5,1,0],[0.75,1,0],[1,1,0],[0,0.25,0],[0,0.5,0],[0,0.75,0],[1,0.25,0],[1,0.5,0],[1,0.75,0]];outlineConnect=0;fontColor=#232F3E;fillColor=FILL;strokeColor=#ffffff;dashed=0;verticalLabelPosition=bottom;verticalAlign=top;align=center;html=1;whiteSpace=wrap;labelWidth=160;spacingTop=2;fontSize=18;fontStyle=0;aspect=fixed;shape=mxgraph.aws4.resourceIcon;resIcon=STENCIL;
```

Label HTML: `<font style="font-size:18px"><b>Service Name</b></font>`

---

---

## ⚠️ Stencil names — always verify in shapes-aws.md

Never guess. Look the key up in `references/shapes-aws.md` before writing `resIcon=`.

| Wrong (blank box) | Correct |
|-------------------|---------|
| `elastic_container_service` | `ecs` |
| `elastic_kubernetes_service` | `eks` |
| `certificate_manager` | `certificate_manager_3` |
| `cloudwatch` | `cloudwatch_2` |

---

## Category fill colours (constants)

| Category | fillColor | Examples |
|----------|-----------|---------|
| compute/containers | `#ED7100` | EC2, ECS, EKS, Fargate, ECR |
| database | `#C925D1` | RDS, Aurora, ElastiCache, DynamoDB |
| networking | `#8C4FFF` | ALB, NLB, NAT GW, IGW, CloudFront, Route53 |
| storage | `#7AA116` | S3, EFS |
| security | `#DD344C` | WAF, KMS, IAM, ACM, Secrets Manager |
| management | `#E7157B` | CloudWatch, CloudTrail, SNS |
| ml | `#01A88D` | Bedrock, SageMaker |
| users/external | `#232F3E` | Users icon |

---

---

## Edge styles (constants — copy verbatim, same family on both pages)

Colour says what the edge carries (same palette as the Flow tracks), the pattern says how. Every edge:
`rounded=1;arcSize=16`, `jumpStyle=arc;jumpSize=12` (crossings hop), `endArrow=block;endFill=1;endSize=7`, width 3
(2 for dotted control lines).

```
base     edgeStyle=orthogonalEdgeStyle;rounded=1;arcSize=16;orthogonalLoop=1;jettySize=auto;html=1;jumpStyle=arc;jumpSize=12;strokeWidth=3;strokeColor={C};endArrow=block;endFill=1;endSize=7;fontSize=13;fontColor=#1F2937;labelBackgroundColor=none;
dashed   base + dashed=1;dashPattern=8 6;
dotted   base with strokeWidth=2;endArrow=open;dashed=1;dashPattern=2 4;
```

| Architecture edge | Colour `{C}` | Pattern |
|---|---|---|
| Request path (Users → [CloudFront →] IGW → ALB → lane) | `#2563EB` | solid |
| Data access (lane → primary DB, stage → data store) | `#7C3AED` | solid |
| Async / events (stage groups, workload edges) | `#DB2777` | dashed |
| Private AWS API (compute lane → VPC endpoints bar) | `#475569` | dashed `4 3` |
| AI / ML call (stage groups, workload edges) | `#0D9488` | solid |
| Application call (lane → API / function card) | `#2563EB` | solid |
| Image pull (lane → `svc-delivery` card) | `#EA580C` | dashed |
| Replication (primary → replica / standby) | `#C925D1` | dashed |

**Edge label = tag pill** (outline, same family as the Flow step pills), ≤ 2 words, e.g. `HTTPS`, `/api`, `SQL`, `pull`:

```html
<span style="display:inline-block;padding:1px 8px;border-radius:12px;border:1px solid {C};background:#FFFFFF;color:{C};font-weight:600;font-size:13px;">HTTPS</span>
```

All edges: `parent="1"` (root). No `whiteSpace=wrap` on edges.

---

## Flow page (v2 — tracks × scope columns, flat)

Design rules and patterns: `flow-design.md`. Worked example: `example-flow.drawio.xml`. Every cell is
`parent="1"` with absolute coordinates; the Cloud / Region / VPC boxes are decorative (`container=0`) and never
parents. In the self-review, check scope by position, track membership, the steps panel and the step pills.

**Inputs:** `g` = number of global columns (0–2), `nl` = regional columns left of the VPC (nodes the journey reaches
before the VPC: API Gateway, an upload bucket, an ingest queue; usually 0), `nv` = VPC columns, `nr` = regional
columns right of the VPC, the ordered tracks with their row count (1–3), and the contiguous VPC tracks `a..b`.
Within those ranges, columns follow the order the dominant journey reaches the nodes (`layouts.md` B2), and the
dominant track takes the shape of its layout pattern (`layouts.md` B1).

**Track order (top → bottom, fixed):** `ops` → `delivery` → `pipeline` → `ai` → `async` → `request` (skip the ones the
system does not have). The request path is always the bottom track; the VPC box spans from the first track holding a
VPC-bound node down to `request`. A track inside that span keeps its regional nodes in the regional columns.

**Columns (x of the 120×120 node):**

```
actor column          x = 120                          (outside the cloud, below its track's title pill)
cloud box             x = 320, y = 230
global column i       gx_i = 380 + 280·i               (i < g; inside the cloud, left of the region)
region box            region_x = 320 + 280·g   (g = 0 → 380),  y = 290
grid column k         x_k = region_x + 120 + 280·k     (k < nl: regional-left; nl ≤ k < nl+nv: VPC; then regional-right)
VPC box               vpc_x = x_nl − 60                  (nl = 0 → region_x + 60, as before)
vpc_r = x_(nl+nv-1) + 180   region_r = x_(nl+nv+nr-1) + 180   cloud_r = region_r + 60
external column       ext_x = cloud_r + 80             (optional, third-party systems on the right)
border_w = max(2400, cloud_r + 60, ext_x + 180 if used)   (2400: two steps panels at 20px text)
```

Pitch 280 = 120 icon + 160 gap. Channels for vertical travel (right of a node at x): **near** `x + 170`,
**far** `x + 230`, and a **middle** `x + 200` when a third line needs the gap (30 px apart). The actor channel is at
`x = 280`. Channels never touch an icon or a box border, and never cross a row where that gap carries an edge label
(`flow-design.md` §6c.5).

**Tracks (y):**

```
T_0 = 320      H(rows) = 320 + 240·(rows − 1)      (rows 1–3; 3 only for the hub pattern E)      T_(i+1) = T_i + H_i      end = T_last + H_last
node top (row r)  = T_i + 80 + 240·r                 (centre = top + 60)
track strip       x = 40, y = T_i, w = border_w − 80, h = H_i − 10        id f-track-<track>
track title pill  x = 56, y = T_i + 16, h = 36, w = 40 + 11·chars (≤ 15 chars, so w ≤ 205)   id f-tracklabel-<track>
                  HORIZONTAL, top-left of the strip like a service card's title pill (never a vertical pill on the
                  left edge: actors and GitHub sit there). Its right end (≤ 261) stays left of the actor channel (280).
                  style rounded=1;arcSize=50;whiteSpace=wrap;html=1;fillColor={C};strokeColor=none;fontColor=#FFFFFF;
                        fontStyle=1;fontSize=18;align=center;verticalAlign=middle;
VPC box           y = T_a + 30, h = (T_b + H_b − 20) − y                  (spans only the VPC tracks a..b)
region box        y = 290, h = end − 270   (bottom = end + 20)
cloud box         y = 230, h = end − 170   (bottom = end + 60: 40 px below the region; the two bottoms never touch)
```

**Below and above the cloud:**

```
steps panels  y = end + 100, two panels: w = (border_w − 120) / 2, x = 40 and 80 + w     ids f-steps-1, f-steps-2
              h = max over the two panels of (80 + 40·tracks_in_panel + 40·steps_in_panel)  — exact, both panels;
              count the rows you actually wrote in each panel (a panel with 13 steps sized for 10 overflows)
              (fill panels by balancing rows; a track's rows stay together). One line per row:
              hop ≤ 26 chars, "what happens" ≤ 56 chars, protocol ≤ 16 chars
              panel HTML: copy f-steps-1 from example-flow.drawio.xml VERBATIM and change only the rows. Its sizes are
              part of the formula: title 26px/32px, rows 20px/26px line-height, track headers 17px, pills 16px. Never
              smaller (the page is viewed zoomed out); w ≥ 1140
legend        shared component (see "Legend (both pages)"), id f-legend
title         x = 300.9, y = 0, w = 760, h = 200 (adds a grey context line under the name)
border        x = 0, y = 0, w = border_w, h = end + 100 + steps_h + 40   (panel bottom + 40: no empty band)
```

**Z-order:** border → track strips + pills → logo, title → scope boxes → nodes → edges → steps panels, legend.
Self-review: no filled cell covering earlier content, no edge running through an icon or its label, no port on the
bottom of an icon.

**Preset F1 (shipped skeleton):** g = 1, nv = 3, nr = 2, tracks `ops` (1 row) over `request` (2 rows, VPC).
region_x 600, vpc_x 660, x_k = 720 / 1000 / 1280 | 1560 / 1840, gx_0 = 380. Boxes: cloud 320,230,1760×1030;
region 600,290,1420×930; VPC 660,670,800×510. Rows: ops y = 400, request y = 720 / 960; end 1200;
steps y 1300 (w 1140, x 40 / 1220); border 2400 × (1340 + steps_h).

**Worked example (example-flow.drawio.xml):** g = 2, nv = 3, nr = 1, tracks ops(1) · delivery(1) · async(2, VPC) ·
request(2, VPC): gx = 380 / 660, region_x 880, x_k = 1000 / 1280 / 1560 | 1840.

**Slot rules:**
- Actors (Users, Developer, devices) → actor column, in the track of the journey they start.
- Route 53, CloudFront, a WAF fronting CloudFront, IAM Identity Center → global columns. CloudFront sits on the
  request row (row 0); Route 53 and the CloudFront WAF go on row 1 under/next to it.
- VPC-bound services (ALB/NLB, ECS/EKS/EC2/Fargate, RDS/Aurora, ElastiCache, MSK, OpenSearch in VPC, VPC Lambda)
  → VPC columns in a VPC track. Two rows let a data store sit under the service that uses it.
- Regional services (S3, SQS, SNS, EventBridge, DynamoDB, Lambda, Bedrock, Secrets Manager, KMS, CloudWatch,
  ECR, CodePipeline, a WAF fronting an ALB) → regional columns in any track, or **any** grid column in a non-VPC
  track (outside the VPC box vertically).
- **VPC box as an edge source** ("every workload in the VPC", ops track above): leave the box **top** in a gap
  channel and enter the ops node from the **side**: `exitX = (channel_x − vpc_x) / vpc_w` (4 decimals), `exitY = 0`,
  one waypoint `(channel_x, ops node y-centre)`, `entryX = 1` (node left of the channel) or `0` (right of it),
  `entryY = 0.5`. The lines cross the CI/CD track; crossings hop (`jumpStyle=arc`).

**Step pill (edge value starts with it; colour = track colour):**

```html
<span style="display:inline-block;min-width:20px;padding:2px 9px;border-radius:14px;background:#2563EB;color:#FFFFFF;font-weight:700;font-size:16px;text-align:center;">3</span>&nbsp;route
```

(escape it in the XML attribute: `&lt;span style=&quot;…&quot;&gt;3&lt;/span&gt;&amp;nbsp;route`). The steps panel
uses the same pill in its first column, so edges and rows match one-to-one.

**Node label (two lines):** `<b>Orders API</b><br><font style="font-size:17px;" color="#6B7280">ECS Fargate</font>`;
icon style as usual with `labelWidth=230;spacingTop=4;fontSize=22;`. Name ≤ 18 chars, sub-line ≤ 22 chars (one line
each). **Label zone** of a node at (x, y): `x − 55 … x + 175`, `y + 120 … y + 185`: nothing else may touch it.

**External system** (GitHub, SaaS, on-prem): a 120×120 node with its **logo** from `shapes-thirdparty.md`
(never an empty or dashed box), in the actor column of the track it starts (GitHub → CI/CD track, step `C1` into
the pipeline) or in the external column right of the cloud.

**Track palette (constants):**

| Track | stroke / pill / label | strip tint | prefix |
|---|---|---|---|
| request | `#2563EB` | `#EFF6FF` | 1, 2, 3 |
| async | `#DB2777` | `#FDF2F8` | A |
| pipeline | `#7C3AED` | `#F5F3FF` | P |
| ai | `#0D9488` | `#F0FDFA` | M |
| delivery | `#EA580C` | `#FFF7ED` | C |
| ops | `#475569` | `#F8FAFC` | O |

**Flow edge styles** (`{C}` = track colour; add the port string `exitX=…;exitY=…;entryX=…;entryY=…;` with Dx/Dy 0):

```
sync    edgeStyle=orthogonalEdgeStyle;rounded=1;arcSize=16;orthogonalLoop=1;jettySize=auto;html=1;jumpStyle=arc;jumpSize=12;strokeWidth=3;strokeColor={C};endArrow=block;endFill=1;endSize=7;fontSize=17;fontColor=#1F2937;labelBackgroundColor=#FFFFFF;spacing=4;
async   …same…;dashed=1;dashPattern=8 6;
control …same…;strokeWidth=2;endArrow=open;dashed=1;dashPattern=2 4;      (DNS, WAF inspect, secrets/KMS, responses)
main    the dominant journey's happy path: sync/async style with strokeWidth=4   (layouts.md B3)
branch  cache miss, retry, DLQ, failure, optional: sync/async style with strokeWidth=2, phrase starts with the condition
```

No `whiteSpace=wrap` on edges: it wraps labels word by word.

**Scope box labels** (`f-cloud`, `f-region`, `f-vpc`): `fontSize=22`.

### Flow collision checks (write both tables in `plan.md` before saving)

Full procedure, worked example and known traps: `collision-checks.md` (C1–C5). The summary:

```
node table    one line per node: id · track · row · column · x · y. x must be a column x from "Columns", y a
              row top from "Tracks" (node top = T_i + 80 + 240·r). No two nodes share an (x, y); within a row,
              consecutive x differ by ≥ 280. A node that is not on the grid is the usual cause of overlapping icons.
label table   one line per edge label: edge · label point · box. Box: w = 48 + 10·phrase_chars, h = 32, centred on
              the label point (draw.io puts it at the middle of the whole path; mxGeometry x = −1 … 1 moves it
              along the path). The box must lie inside ONE segment (never across a bend; a vertical segment is
              fine, the white label background hides the line) and stay ≥ 12 px from every icon box
              (x … x+120, y … y+120), every label zone, every other label box, the track title pills and the
              scope box titles. Between two neighbouring columns the gap is 160 px, so the phrase there is ≤ 8
              characters (w ≤ 128). Channels next to icons fit no phrase. No room: shorten the phrase, move the
              label along the path, or keep only the pill (the panel row still carries the detail).
```

---

## Legend (both pages — one component)

A white card with **real line samples** (short edges with the exact style of the kinds drawn) and text, top right
on both pages. Ids: `legend*` on the Architecture page, `f-legend*` on Flow pages (legend parts are decoration, not
architecture edges).

```
card     id legend | f-legend, x0 = border_w − 40 − w, y0 = 20, w = 32 + 300·columns, h = 88 + 32·(rows − 1)
         rows = the tallest column (≤ 4 rows per column, so h ≤ 184 and the bottom ≤ 204, above the cloud at y 230)
         style rounded=1;arcSize=4;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#D1D5DB;align=left;verticalAlign=top;
heading  id <card>-head, text "Legend" at (x0 + 16, y0 + 12), 200×30,
         style text;html=1;strokeColor=none;fillColor=none;align=left;verticalAlign=middle;fontSize=20;fontStyle=1;fontColor=#111827;
row i, column c   y = y0 + 58 + 32·i,  x = x0 + 16 + 300·c   (≤ 4 rows per column)
  sample edge  id <card>-s<c><i>, sourcePoint (x, y) → targetPoint (x + 54, y), style endArrow=none;html=1;rounded=0;strokeWidth=…;strokeColor=…;(dashed…)
  text         id <card>-t<c><i>, at (x + 64, y − 15), 230×30, style text;html=1;strokeColor=none;fillColor=none;align=left;verticalAlign=middle;fontSize=18;fontColor=#374151;
```

Architecture page: one row per edge kind drawn (request path, data access, async, AI / ML call, image pull,
private AWS API; replication only for cross-Region), one row "Step (see Flow page)" with a 24×24 callout sample
(`layouts.md` A4), and a swatch column: public / private app / private data subnet and "Service across AZs"
(54×20 rounded cells, `layouts.md` A6).
Flow page: one row per track used (track colour, solid), at most 4 per column (5 tracks → 4 + 1, in two columns),
then one more column with the patterns in `#374151` (Synchronous call · Async / event / deploy · Control,
DNS, response · Branch / condition, 2 px). So the Flow legend is 2 or 3 columns wide, never one tall column. Build it from separate cells
(card, heading, sample edges, texts) copied from `example-flow.drawio.xml`, **never one HTML text block**.
Self-check: legend bottom (`y0 + h`) ≤ 206, and it overlaps neither the cloud box nor the title. Re-place the card after the wrap rule
changes `border_w`.

**Title context line**: a grey 18px line under the title name, e.g. `AWS · ap-south-1 (Mumbai) · 3 AZ ·
Production`. Title cell `w = 760`.

## Architecture archetypes without AZ rows (stage groups)

Use when the design has no AZ-replicated VPC tier (serverless, managed services, data pipelines). The wrap and lane rules only apply when there are AZ rows; scope rules still apply. The service band stays on top (cards).

```
stage group   parent = region, x_0 = 85, y = 300 + 240·(band rows − 1), gap 100 between groups (arrows and labels live there)
              w = 260 (one icon column) or 480 (two)       h = 60 + 220·m   (m = icons stacked in the tallest group)
icon in group x = 70 (one column) or 70 / 290 (two), y = 60 + 220·j        (parent = the group)
region_w = max(85 + Σ w + 100·(n − 1) + 85, widest band row + 80)        region_h = stage_y + max_h + 85
cloud_w  = 247 + region_w + 85                cloud_h  = 285 + region_h + 85
border_w = 260 + cloud_w + 113                border_h = cloud_h + 370   (border y = −40)
users    x = 60, y-centre = the entry service's absolute y-centre
```

Stage group style: `rounded=1;arcSize=3;container=1;pointerEvents=0;collapsible=0;recursiveResize=0;whiteSpace=wrap;html=1;fillColor=#F8FAFC;strokeColor=#94A3B8;dashed=1;dashPattern=6 4;strokeWidth=2;verticalAlign=top;align=left;spacingLeft=16;spacingTop=10;fontSize=16;fontStyle=1;fontColor=#334155;`

Baseline and edge-security services stay in the service band: CloudWatch / CloudTrail / KMS in `svc-ops`, IAM and
Route 53 in `glb-global`, a WAF in `svc-ops` (ALB / API Gateway) or `glb-global` (CloudFront) — never inside a stage
group. Stage groups hold the workload's own pipeline (API, compute, data, integration).

When some stages are VPC-bound (MSK, Redshift, OpenSearch in VPC), wrap **those groups** in a VPC container
(`parent = region`, 40px padding around the groups it holds, groups become children of the VPC) and keep the
others in the region.

## Common mistakes

| Wrong | Correct |
|-------|---------|
| containers left at the old 1640/2225/2395/2727 widths | wrap rule (rule 1); D1 = 1110/1695/1865/2197 |
| card rows centred in the region | left-aligned at the VPC's left edge (region x 85; global card cloud x 332) |
| card title as a vertical pill on the card's left | horizontal title pill at the card's top-left (x 16, y 12, h 28) |
| regional services as one long flat icon row | category cards in the service band, ≤ 5 icons per card |
| workload services (SQS, Bedrock, S3…) as unconnected icons in the band above the VPC | workload row below the VPC with 2–4 workload edges and callouts (`layouts.md` A2–A4) |
| 3-AZ grid for a serverless or pipeline system | stage groups (`layouts.md` A1) |
| cluster lane placed before the AZ cells | lane block **after** az1..azN (filled subnets drawn later hide it) |
| replication edge leaving the writer's bottom | right side → channel 30px right → replica's right side (two replicas: ports 0.75 / 0.25, channels +30 / +60) |
| ECR edge entering ECR's bottom (its label) | end on the `svc-delivery` card's bottom border under ECR |
| legend made of Unicode line glyphs | shared legend component with real line samples |
| Flow tracks with request on top | fixed order: ops → delivery → pipeline → ai → async → request (bottom) |
| steps panel taller than its rows / long step sentences / small panel text | `h = 80 + 40·headers + 40·steps`, 20px rows, ≤ 56 chars per step |
| vertical track label pill on the strip's left edge (actors and GitHub overlap it) | horizontal title pill at the strip's top-left (x 56, y T + 16, h 36) |
| icons or step labels overlapping on the Flow page | node table + label table (cheatsheet "Flow collision checks") |
| empty public subnets while tasks call AWS APIs | NAT Gateway per AZ (or VPC endpoints), asked; ALB → lane via the AZ 1/2 gap |
| GitHub / SaaS drawn inside the AWS Cloud, as AWS icons or as empty dashed boxes | real logo from `shapes-thirdparty.md`; repo left of the cloud → pipeline, SaaS in a `Third-party` card on the right |
| GitHub drawn but not connected | `e-src`: repo → pipeline icon (Architecture) and step `C1` (Flow) |
| Flow edge passing over a node between its ends, or two edges sharing a port | neighbour rule and one-port-one-edge (`flow-design.md` §6) |
| AZ height 720 / spacing 820 | **340** / **460** |
| subnet height 580 | **250** |
| public w=300 holding 2 icons | **380** |
| app w=650 with a single lane | **lane_w + 55** (355 for lane_w=300) |
| lane x copied from another layout | `az_x + app_x + 35` (D1 930, D3 1010) |
| tasks parented to the subnet | children of the lane |
| `exitY` rounded to 2 decimals | 3 decimals (0.077 / 0.491 / 0.905) |
| lane label fontSize=20, align=center | **14, align=left, spacingLeft=55** |
| icon size 60×60 | **120×120** |
| border strokeWidth=2 | **3** |
| fontSize=14 on icons | **18** |
| WAF with parent=1, or a WAF edge on the Architecture page | scope rule above; Flow-page edge only |
| Route 53 inline / Route 53 → IGW | `glb-global` card; Flow: `Users → Route 53` DNS step |
| Flow nodes parented to the scope boxes | parent `1`, absolute coordinates |
| Flow page as one spine row with 5–8 arrows | tracks + numbered steps + steps panel (`flow-design.md`) |
| Flow edge leaving an icon through its bottom | left/right/top port + gap channel waypoints |
| `whiteSpace=wrap` on a Flow edge | omit it (labels wrap word by word) |
| Route 53 → CloudFront edge next to the actor | one dotted `DNS lookup` step; the alias answer goes in the panel text |
| `elastic_container_service` / `elastic_kubernetes_service` / `certificate_manager` stencils | `ecs` / `eks` / `certificate_manager_3` |
