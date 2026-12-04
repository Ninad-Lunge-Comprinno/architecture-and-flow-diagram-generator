# House Style

Conventions derived from reviewed working outputs and the
Comprinno Architecture Template. Follow these rules exactly — do not scale
coordinates or change values unless the rule explicitly permits it.

> **AZ count: ask if not specified, default to 3 AZs. All constants in this
> document assume 3 AZs.**
>
> **For geometry numbers, use `references/coords-cheatsheet.md`. This file
> contains style strings and layout rules only.**

---

## 1. Canvas and page settings

Every diagram page uses these `mxGraphModel` attributes:

```xml
<mxGraphModel grid="1" gridSize="10" guides="1" tooltips="1" connect="1"
              arrows="1" fold="1" page="1" pageScale="1"
              pageWidth="850" pageHeight="1100" math="0" shadow="0">
```

`pageWidth` / `pageHeight` are only the print-page hint — the actual canvas is
much larger. All geometry coordinates are absolute in a coordinate space that
starts at (0,0). Working diagrams span roughly **x: 0–border_w (2570 for the shipped skeleton), y: 0–2500** for
architecture pages; flow pages size from their tracks and columns (cheatsheet "Flow page (v2)").

---

## 2. Page frame, logo, and title block

Paste these three cells verbatim on every page. Replace only the text values.

**Logo source**: Use the base64 blob embedded in the skeleton file at
`references/skeleton-3az.drawio.xml`. Do not re-encode from a local path. Do NOT reuse
an old/truncated blob — a broken blob renders as a blank or missing image. Copy the
`image=` attribute verbatim from the skeleton's `brand` cell.

Set the brand cell style to
`shape=image;aspect=fixed;imageAspect=0;strokeColor=none;image=data:image/png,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;`
Recommended logo geometry on an architecture page: `x=30 y=50 width=240.9 height=50`.
The embedded PNG is 159×33 (~4.8:1); keep that aspect ratio when resizing. A sharper logo needs a vector or ≥482×100 source from the brand owner.

```xml
<!-- outer border — strokeWidth=3, fillColor=none, plain black -->
<mxCell id="border" parent="1"
  style="rounded=0;whiteSpace=wrap;html=1;fillColor=none;strokeColor=#000000;strokeWidth=3;"
  vertex="1">
  <mxGeometry x="0" y="-40" width="2570" height="2525" as="geometry"/> <!-- width = cloud_x + cloud_w + 113; 2570 for the shipped skeleton -->
</mxCell>

<!-- Comprinno logo — real PNG, base64 copied from references/skeleton-3az.drawio.xml -->
<mxCell id="brand" parent="1"
  style="shape=image;aspect=fixed;imageAspect=0;strokeColor=none;image=data:image/png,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;"
  vertex="1">
  <mxGeometry x="30" y="50" width="240.9" height="50" as="geometry"/>
</mxCell>

<!-- title block — replace PROJECT_NAME and metadata values -->
<mxCell id="title" parent="1"
  value="&lt;h1 style='text-align:left'&gt;&lt;b style='font-size:32px'&gt;PROJECT_NAME&lt;/b&gt;&lt;/h1&gt;&lt;div style='text-align:left;font-size:20px'&gt;Version: 1.0&lt;/div&gt;&lt;div style='text-align:left;font-size:20px'&gt;Date: To be filled&lt;/div&gt;&lt;div style='text-align:left;font-size:20px'&gt;Creator: To be filled&lt;/div&gt;&lt;div style='text-align:left;font-size:20px'&gt;Reviewer: To be filled&lt;/div&gt;"
  style="text;html=1;strokeColor=none;fillColor=none;align=left;verticalAlign=middle;whiteSpace=wrap;rounded=0;"
  vertex="1">
  <mxGeometry x="300.9" y="0" width="760" height="200" as="geometry"/>
</mxCell>
```

**Key points:**
- Title: project name (32px bold), then a grey 18px context line (`AWS · <region> · <N> AZ · <environment>`), then the metadata lines. Title cell `w=760`.
- Border: plain black `rounded=0`, `strokeWidth=3`, `fillColor=none`. NOT a `fillColor=default; strokeColor=#0066CC` box.
- Logo: embed the real Comprinno PNG by copying the base64 blob from `references/skeleton-3az.drawio.xml`. Do not re-encode from a local path. A stale or truncated blob will not render.

---

## 3. Container hierarchy and coordinates

Every container is a **parent cell** (`container=1;pointerEvents=0;collapsible=0;
recursiveResize=0`). Children use **coordinates relative to their parent**.

```
parent=1 (root)
├── border          (absolute coords, large canvas)
├── brand           (absolute)
├── title           (absolute)
├── users           (absolute, outside AWS Cloud)
│
├── cloud           (absolute, x=260 y=250; w from the wrap rule)
│   ├── glb-global  (global services card, y=45) → route53, waf (CloudFront ACL), iam, s3 origin (card children, y=50)
│   │
│   └── region      (relative to cloud, x=247 y=285 — container, parent of everything regional)
│       ├── svc-ops      (service card, y=40) → cloudwatch, cloudtrail, kms, secrets, acm, waf (ALB ACL)
│       ├── svc-delivery / svc-async / svc-data / svc-ai / svc-app  (more cards, rows at y = 40 + 240·r)
│       │
│       └── vpc   (relative to region, x=85 y=300 + 240·(band rows − 1))
│           ├── igw           (relative to vpc)
│           ├── alb           (relative to vpc)
│           │
│           ├── az1           (relative to vpc, x=520 y=80; w = content_right + 40)
│           │   ├── pub1      (relative to az1, x=35 y=50 w=300 h=250)
│           │   │   └── nat1  (relative to pub1)
│           │   ├── app1      (relative to az1, x=pub_right+40, w=300 or lane_w+55)
│           │   └── db1       (relative to az1, x=app_right+40)
│           │       └── rds1  (relative to db1)
│           │
│           ├── az2           (relative to vpc, y=540)  └── ...same subnet structure...
│           │
│           └── lane   (relative to vpc, vertical lane spanning all AZs)
│               ├── task-az1  (relative to lane)
│               └── task-az2  (relative to lane)
│
└── edges           (all edges: parent=1, absolute coordinates for waypoints)
```

**Critical rules:**
- The hierarchy is **nested and scope is the parent chain**: regional services are children of a `svc-*` card
  (card `parent=region`), global services children of the `glb-global` card (card `parent=cloud`); no service icon
  is a direct child of `region` or `cloud` except inline CloudFront. The VPC is a child of the Region. Do not flatten it (scope is also judged by absolute position, so a
  mis-framed child is wrong even with the right parent).
- Compute icons inside subnets have `parent` set to the subnet cell.
- Compute icons (tasks) inside cluster lanes have `parent` set to the lane cell.
- **All edges have `parent="1"`** (root) — never parent an edge to a container.
- **Document order is drawing order** among siblings: a filled container written later covers earlier ones. Write
  the AZ cells (with their filled subnets) **before** cluster lanes, badges and anything else that overlays them.
- The **Flow page is the exception: flat** (every node `parent="1"`, decorative scope boxes) — see §11.

---

## 4. Canonical coordinate values

> **All geometry numbers live in `references/coords-cheatsheet.md`.**
> Do not read numbers from this file. This section is intentionally empty
> to prevent the model from using stale values.
>
> The cheatsheet contains: container x/y/w/h, subnet dimensions, icon
> positions, lane geometry, CloudFront/WAF/Route53 positions, edge formulas,
> N-AZ generalisation formulas, and a common-mistakes table.


## 5. Icon style (copy verbatim, change only resIcon and fill colour)

```xml
style="sketch=0;
  points=[[0,0,0],[0.25,0,0],[0.5,0,0],[0.75,0,0],[1,0,0],
          [0,1,0],[0.25,1,0],[0.5,1,0],[0.75,1,0],[1,1,0],
          [0,0.25,0],[0,0.5,0],[0,0.75,0],[1,0.25,0],[1,0.5,0],[1,0.75,0]];
  outlineConnect=0;
  fontColor=#232F3E;
  fillColor=CATEGORY_COLOR;
  strokeColor=#ffffff;
  dashed=0;
  verticalLabelPosition=bottom;
  verticalAlign=top;
  align=center;
  html=1;
  whiteSpace=wrap;
  labelWidth=160;
  spacingTop=2;
  fontSize=18;
  fontStyle=0;
  aspect=fixed;
  shape=mxgraph.aws4.resourceIcon;
  resIcon=SERVICE_STENCIL;"
```

- Icon size: **120×120** always.
- Font: `fontSize=18; fontStyle=0` (not bold — the bold is in the label HTML).
- Label HTML: `<font style="font-size:18px"><b>Service Name</b></font>`.
- `labelWidth=160` ensures the label wraps cleanly below the icon.
- Do NOT use `fontSize=14; fontStyle=1` — that produces small, clipped labels.

---

## 6. Container styles (copy verbatim)

**AWS Cloud**
```
style="sketch=0;outlineConnect=0;gradientColor=none;html=1;whiteSpace=wrap;
  fontSize=18;fontStyle=0;container=1;pointerEvents=0;collapsible=0;
  recursiveResize=0;shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_aws_cloud_alt;
  strokeColor=#232F3E;fillColor=none;verticalAlign=top;align=left;spacingLeft=30;
  fontColor=#232F3E;dashed=0;strokeWidth=2;"
```

**Region** (dashed blue)
```
style="sketch=0;outlineConnect=0;gradientColor=none;html=1;whiteSpace=wrap;
  fontSize=18;fontStyle=0;container=1;pointerEvents=0;collapsible=0;
  recursiveResize=0;shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_region;
  strokeColor=#147EBA;fillColor=none;verticalAlign=top;align=left;spacingLeft=30;
  fontColor=#147EBA;dashed=1;strokeWidth=2;"
```

**VPC** (solid green)
```
style="sketch=0;outlineConnect=0;gradientColor=none;html=1;whiteSpace=wrap;
  fontSize=18;fontStyle=0;container=1;pointerEvents=0;collapsible=0;
  recursiveResize=0;shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_vpc;
  strokeColor=#248814;fillColor=none;verticalAlign=top;align=left;spacingLeft=30;
  fontColor=#232F3E;dashed=0;strokeWidth=2;"
```

**Availability Zone** (dashed grey)
```
style="sketch=0;outlineConnect=0;gradientColor=none;html=1;whiteSpace=wrap;
  fontSize=18;fontStyle=0;container=1;pointerEvents=0;collapsible=0;
  recursiveResize=0;shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_availability_zone;
  strokeColor=#545B64;fillColor=none;verticalAlign=top;align=left;spacingLeft=30;
  fontColor=#545B64;dashed=1;strokeWidth=2;"
```

**Public subnet** (green fill)
```
style="sketch=0;outlineConnect=0;gradientColor=none;html=1;whiteSpace=wrap;
  fontSize=18;fontStyle=0;container=1;pointerEvents=0;collapsible=0;
  recursiveResize=0;shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_security_group;
  strokeColor=#248814;fillColor=#E9F3E6;verticalAlign=top;align=left;spacingLeft=30;
  fontColor=#248814;dashed=0;strokeWidth=2;"
```

**App subnet** (light blue fill)
```
style="sketch=0;outlineConnect=0;gradientColor=none;html=1;whiteSpace=wrap;
  fontSize=18;fontStyle=0;container=1;pointerEvents=0;collapsible=0;
  recursiveResize=0;shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_security_group;
  strokeColor=#147EBA;fillColor=#E6F2F8;verticalAlign=top;align=left;spacingLeft=30;
  fontColor=#147EBA;dashed=0;strokeWidth=2;"
```

**DB subnet** (blue fill)
```
style="sketch=0;outlineConnect=0;gradientColor=none;html=1;whiteSpace=wrap;
  fontSize=18;fontStyle=0;container=1;pointerEvents=0;collapsible=0;
  recursiveResize=0;shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_security_group;
  strokeColor=#147EBA;fillColor=#CCE5FF;verticalAlign=top;align=left;spacingLeft=30;
  fontColor=#147EBA;dashed=0;strokeWidth=2;"
```

**Auto Scaling Group lane** (dashed orange)
```
style="sketch=0;outlineConnect=0;gradientColor=none;html=1;whiteSpace=wrap;
  fontSize=18;fontStyle=0;container=1;pointerEvents=0;collapsible=0;
  recursiveResize=0;shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_auto_scaling_group;
  strokeColor=#D86613;fillColor=none;verticalAlign=top;align=left;spacingLeft=30;
  fontColor=#D86613;dashed=1;strokeWidth=2;"
```

**ECS / EKS cluster lane** (solid orange rectangle, no grIcon)
```
style="fillColor=none;strokeColor=#ED7100;verticalAlign=top;fontStyle=1;
  fontColor=#ED7100;whiteSpace=wrap;html=1;strokeWidth=2;align=center;spacingTop=8;"
```

---

## 7. Label convention

Both pages use the same **two-line label**: bold primary name, then a grey 14px sub-line.

```html
<b>Amazon Aurora</b><br><font style="font-size:14px;" color="#6B7280">writer</font>
```

| Page | Bold line | Grey sub-line |
|---|---|---|
| Architecture | the service (`Amazon Aurora`, `CloudWatch`, `Fargate Task`) | its role (`writer`, `logs · metrics`) — optional; omit for tasks in a lane |
| Flow | the component (`Orders API`) | the service as named on the Architecture page (`ECS Fargate`) |

Avoid instance sizes and numbering in names (`EC2 (m6a.2xlarge)`, `Availability Zone 1`, `Project VPC`); sizes may
go in a Flow sub-line. Keep the bold line ≤ 18 characters so labels at 160px pitch never touch.

---

## 8. Edge style

All edges have `parent="1"` (root). Edges are **semantic** and identical in form on both pages: the colour says what
the edge carries, the line pattern says how (style strings in the cheatsheet, "Edge styles" and "Flow page (v2)"):

| Carries | Colour | Pattern |
|---|---|---|
| Request path (user traffic, routing) | `#2563EB` | solid |
| Data access (service → data store) | `#7C3AED` | solid |
| Async / events | `#DB2777` | dashed `8 6` |
| Image pull / CI/CD delivery | `#EA580C` | dashed `8 6` |
| Replication | `#C925D1` | dashed `8 6` |
| Control, DNS, responses (Flow page) | track colour | dotted `2 4`, open arrow |

Every edge: `strokeWidth=3` (dotted 2), `rounded=1;arcSize=16`, `endArrow=block`, `jumpStyle=arc` so crossings hop.
Labels are pills: an **outline tag** on the Architecture page (`HTTPS`, `SQL`, `pull`) and a **filled step pill** plus
a verb phrase on the Flow page. No edge leaves or enters an icon through its bottom (its label is there); no edge runs
through another icon or label. Use `<Array as="points">` with absolute coordinates.

---

## 9. Placement scopes

| Scope | Container parent | Examples |
|-------|-----------------|----------|
| CloudFront (inline with IGW/ALB) | `cloud` | CloudFront |
| Global card (above Region) | `glb-global` | Route 53, IAM, S3 (CloudFront static-site origin), WAF fronting CloudFront |
| Service band (regional cards, above the VPC) | `svc-<category>` in `region` | Ops & security (CloudWatch, CloudTrail, KMS, Secrets Manager, ACM, WAF fronting an ALB), CI/CD (ECR) |
| Workload row (regional cards, below the VPC; three-tier archetype — `layouts.md` A2) | `svc-<category>` in `region` | Application (Lambda, API Gateway), Messaging (SQS, SNS), Data & storage (S3 app bucket, DynamoDB), AI / ML (Bedrock) |
| VPC entry column | `vpc` | IGW, ALB |
| Firewall subnet (optional) | inside AZ `fw` subnet container, left of the public subnet | Network Firewall endpoint |
| Public subnet | inside AZ public-subnet container | NAT Gateway |
| App subnet | inside AZ app-subnet container | (compute lives in the cluster/ASG lane over this column) |
| DB subnet | inside AZ db-subnet container | RDS, Aurora, ElastiCache |
| Compute lane × AZ | inside lane container | EC2, Fargate |
| Outside AWS | root (parent=1) | Users (left of the cloud) |
| Source repo / external CI | `ext-<name>` logo icon (`shapes-thirdparty.md`), parent 1, **left of the cloud**, level with the CI/CD card, edge into the pipeline | GitHub, GitLab, Bitbucket, Jenkins |
| Other external systems / other accounts | `Third-party` card of logo icons and `group_account` boxes, parent 1, right of the cloud | SaaS, payments, chat, on-prem, customer accounts |

**Placement rules:**
- Users render **outside** the AWS Cloud container — parent=1, to the left.
- **CloudFront is the entry point for web traffic**: place it in the `cloud`
  band inline with the IGW/ALB row (same y-centre), left of the VPC entry
  column. This keeps the inbound path a straight horizontal line
  (Users → CloudFront → IGW → ALB).
- When there is NO CloudFront, the ALB is the entry point inside `vpc`.
- **WAF follows what it protects** (regional unless attached to CloudFront): CloudFront web ACL → `glb-global`; ALB
  web ACL → `svc-ops`. No WAF edge on the Architecture page; draw the dashed "inspect" edge on the Flow page.
- IGW sits at the **left VPC border**: negative x (e.g. x=-60) relative to the
  vpc container so it straddles the VPC left edge.
- **S3 as a CloudFront static-site origin** sits in `glb-global` (house decision: treat the static origin as edge).
- **S3 as an application data bucket** (not a CloudFront origin) sits in the `svc-data` card.
- ACM is regional for ALB certificates: `svc-ops`.
- IAM and Route 53 are global: `glb-global`. CloudFront is global but drawn inline with the IGW/ALB row.

---

## 10. Category colours (AWS 2020 palette)

| Category | Fill | Examples |
|----------|------|----------|
| compute / containers | `#ED7100` | EC2, ECS, EKS, Fargate, Lambda, ECR |
| database | `#C925D1` | RDS, Aurora, ElastiCache, DynamoDB |
| networking | `#8C4FFF` | ALB, NLB, NAT Gateway, IGW, CloudFront, Route 53 |
| storage | `#7AA116` | S3, EFS, Backup |
| security | `#DD344C` | WAF, KMS, IAM, ACM, Secrets Manager, GuardDuty |
| management | `#E7157B` | CloudWatch, CloudTrail, Config, SNS |
| ml | `#01A88D` | Bedrock, SageMaker, Transcribe, Rekognition |

---

## 11. Flow page layout

The Flow page is designed in `flow-design.md` (tracks, pattern library, detail checklist, routing) with all
numbers in the cheatsheet, "Flow page (v2)". In short:

- **Flat**: every node and edge is `parent="1"` with absolute coordinates; the `f-cloud`, `f-region`, `f-vpc` scope
  boxes are decorative (`container=0`). Each node sits in the box of its AWS scope (judge it by position).
- **Tracks**: tinted full-width strips (`f-track-<name>`) with a horizontal title pill at the top-left (like a
  service card), one per journey type, in a
  fixed order top → bottom: ops, delivery, pipeline, ai, async, **request (bottom)**. Rows are tracks; columns
  follow the dominant journey inside the scope boxes, and the dominant track takes its layout pattern
  (`layouts.md` B1–B3). The VPC box spans only the tracks that hold VPC-bound nodes (down to request).
- **Numbered steps**: each edge starts with a coloured step pill (`1…`, `A1…`, `P1…`, `M1…`, `C1…`, `O1…`) and a
  ≤ 3-word verb phrase.
- **Steps panel** (`f-steps-1`, `f-steps-2`) below the cloud: one row per step (pill · hop · what happens ·
  protocol). **Legend** (`f-legend`): the shared legend component, top right, same as the Architecture page.
- **Ports and channels**: never use the bottom of an icon (its label is there); vertical travel runs in the gap
  channels with explicit waypoints.
- Route 53: one dotted `Users → Route 53` "DNS lookup" step; the alias target is in the panel text. WAF: dotted
  "inspect" step from the WAF to the resource it protects.
- Logo and title as on the architecture page; the title carries a grey context line and Version / Date / Creator /
  Reviewer.

---

## 12. What the architecture page must NOT do

- Do not leave containers at stale default widths — they always wrap their content (wrap rule in the cheatsheet,
  `az_w = content_right + 40` and the fixed insets), and every service-band card row stays left-aligned at the
  VPC's left edge. No proportional scaling.
- Do not lay regional services out as one long flat row: group them in category cards (service band).
- Do not leave the workload's own services as unconnected icons in the band: in the three-tier archetype they form
  the workload row below the VPC with 2–4 workload edges and numbered callouts (`layouts.md` A2–A4).
- Do not draw a 3-AZ grid for a system with nothing AZ-placed, and do not draw subnet tiers the design does not
  have (`layouts.md` A1, A5).
- Do not centre card rows or put a card's name in a vertical pill on its left: the name is a horizontal pill at the
  top-left and the rows share the VPC's left edge (reference: Tevico diagram).
- Do not draw an external system as an empty or dashed box: use its draw.io logo (`shapes-thirdparty.md`), and
  connect it (a source repo → the pipeline).
- Do not write a cluster lane (or anything that overlays the AZ rows) before the AZ cells: the filled subnets
  drawn later hide it.
- Do not set `container=0` on subnets or AZ cells.
- Do not use `fillColor=default` on the outer border; use `fillColor=none` + black stroke, `strokeWidth=3`.
- Do not reuse a stale/truncated logo blob — copy a fresh base64 blob from `references/skeleton-3az.drawio.xml`.
- Do not place icons as siblings of their enclosing container — they must be children.
- Do not put `parent="1"` on icons that belong inside a subnet or lane.
- Do not use `fontSize=14; fontStyle=1` on icons (use 18/20; 0 + bold HTML).
- Do not create arrows that run along container borders or take long diagonal routes.
- Do not connect the ALB to each task — connect it to the cluster lane border.
- Do not draw replication edges between AZ copies of a store: draw the store as a data lane (`layouts.md` A6) and
  connect the compute lane to it.
- Do not run a line through a tier heading, a lane or card pill, or an AZ label (`tools/check_drawio.py` reports it).
- Do not leave a subnet long and empty — size each subnet to its content and centre the icons.
- Do not omit `labelWidth=160` from icon styles — labels will overflow.
- Do not default to fewer than 3 AZs unless the user asks for a different count.

---

## 13. Scaling the canvas for different diagram sizes

> **See `references/coords-cheatsheet.md`** for the N-AZ scaling formulas.
> Key: AZ height=340, spacing=460px constant. Use `igw_y = 190 + 230*(N-1)`.


## 14. ECS / EKS / cluster lane — correct pattern

> **See `references/coords-cheatsheet.md`** — "Cluster lanes" section — for
> all lane geometry numbers and task icon positions.

**Lane style (solid orange rectangle, no grIcon — copy verbatim):**
```
style="fillColor=none;strokeColor=#ED7100;verticalAlign=top;fontStyle=1;
  fontColor=#ED7100;whiteSpace=wrap;html=1;strokeWidth=3;align=left;
  spacingTop=8;spacingLeft=55;fontSize=14;"
```

**Cluster badge style (45×45, parent=vpc):**
```
style="sketch=0;...shape=mxgraph.aws4.resourceIcon;resIcon=mxgraph.aws4.ecs;"
```
Use `resIcon=mxgraph.aws4.ecs` for ECS, `resIcon=mxgraph.aws4.eks` for EKS.
Never use `elastic_container_service` or `elastic_kubernetes_service` — those produce blank boxes.

**Checklist before saving:**
- [ ] Lane parent is `vpc` (not `az` or `subnet`)
- [ ] Badge resIcon is `ecs` or `eks` (NOT `elastic_container_service` / `elastic_kubernetes_service`)
- [ ] Task icon parent is the lane cell; lane inside the app column with 35px left / 20px right gap
- [ ] Lane label: `fontSize=14; spacingLeft=55; align=left; strokeWidth=3`
- [ ] Two lanes side by side: w=240 each (not 480 each — overflows app column)


## 15. Edge (connection) quality checks

All edges must pass these checks before the file is saved:

**Routing:**
- [ ] No arrow runs along or inside a container border
- [ ] All waypoints use absolute coordinates (matching the large canvas scale)
- [ ] Cross-boundary arrows use explicit `exitX/exitY` and `entryX/entryY`
- [ ] Arrow bends only to avoid an icon, cross a boundary, or express a branch
- [ ] Return arrows (responses, Flow page) use the dotted control style
- [ ] Replication edges: primary right side → channel 30px right of the DB icons → replica right side
- [ ] **Baseline edges (ECR pull-image, Secrets Manager) source the LANE border,
      not a task icon inside the lane.** Sourcing a nested icon with `exitY=0`
      creates a tall vertical line cutting through everything above. Use
      `source="ecslane"` / `source="ekslane"` and add explicit horizontal
      waypoints to route below the service band, then end on the **card** that holds the target
      (e.g. `svc-delivery` for ECR), never through the target icon's label.
      **Every baseline edge that exits a lane top MUST use horizontal waypoints**
      at `y = vpc_abs_top − 12` (823 with one band row) — no exceptions. This applies to ECR, Secrets
      Manager, Bedrock, Transcribe, MSK, S3, and any other service above the VPC.
      **Prefer removing non-essential baseline edges.** Only ECR (image pull) and
      optionally Secrets Manager are required on the architecture page. Bedrock,
      Transcribe, MSK, and S3 connections belong on the flow page, not as
      baseline arrows on the architecture page.
      **Remove or keep very short any label** on baseline dashed edges —
      verbose labels on diagonal/vertical segments overlap icons and borders.
- [ ] **CloudFront→IGW: straight horizontal. CF is inline with the IGW/ALB row
      (same y-centre), so exit CF right (`exitX=1 exitY=0.5`) and enter IGW left
      (`entryX=0 entryY=0.5`) with NO waypoints.** Do not exit CF bottom (exitY=1)
      or detour around the cloud boundary — the inbound path is a clean horizontal line.

**Label placement:**
- [ ] Edge labels are short (≤4 words) and placed on a straight segment
- [ ] No label overlaps a node icon or container border
- [ ] Labels are tag pills (Architecture) or step pills (Flow) from the cheatsheet

**Scope — reduce the number of connections:**
- [ ] All edges have `parent="1"` (root) — never parent an edge to a container
- [ ] Do NOT draw all-to-all arrows (e.g. every Fargate task → every DB node)
- [ ] **Connect the load balancer to the CLUSTER LANE BORDER, not to each task.**
      One ALB→cluster edge replaces N ALB→task edges.
- [ ] **Connect the compute lane to the data lane** (writer / readers inside it, no replication edges).
- [ ] Keep baseline service connections (Fargate → Secrets Manager, ECR) as dashed
- [ ] Inbound path reads cleanly: Users → CloudFront → IGW → ALB → cluster.
      CloudFront is inline with the IGW/ALB row — inbound path is a straight horizontal line.

**Edge styles:** copy from the cheatsheet ("Edge styles" for the Architecture page, "Flow page (v2)" for the
Flow page). Do not use the old black `strokeWidth=4` / grey `#999999` styles.

## 16. Visual language (one designer, both pages)

The Architecture and Flow pages must look like they were drawn by the same person:

- **Same frame**: logo, title with grey context line, metadata, and the **same legend component** top right.
- **Same palette**: AWS category colours on icons; one semantic palette for lines (§8), Flow tracks and service
  cards (ops slate, delivery orange, async pink, pipeline/data violet, AI teal, request/global blue).
- **Same shapes**: tinted rounded bands and cards with a colour pill: Flow tracks on the Flow page (a horizontal title pill at the strip's top-left,
  since the strip is full width), service cards on the Architecture page (a title pill at the top-left). AWS group containers for Cloud / Region / VPC on both.
- **Same type**: Architecture icon labels 18px bold + 14px grey sub-line, tag pills 13px; Flow nodes 22px bold + 17px
  sub-line, edge labels 17px, step pills 16px, track title pills 18px, steps panel rows 20px; legend 18px on both
  pages; 3px lines with block arrows and arc jumps.
- **Air**: 160px icon pitch in cards, 280px column pitch on Flow pages, 30px between cards, nothing touching a border.
- No decorative colour, gradients or shadows.
- **Pick the archetype that fits the system** (SKILL.md "Choose the layout archetype"): the 3-AZ three-tier
  skeleton is for AZ-replicated VPC workloads only. Serverless, managed-service and data-pipeline systems use
  stage groups (cheatsheet), so different systems produce visibly different diagrams.
- **Numbered callouts**: black 36px circles with white bold text (AWS icon guidelines) on the Architecture page's
  main path, carrying the Flow step token of the same hop; the Flow page keeps its coloured step pills
  (`layouts.md` A4).
