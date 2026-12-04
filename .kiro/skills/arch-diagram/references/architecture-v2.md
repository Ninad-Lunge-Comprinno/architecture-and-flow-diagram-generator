# Architecture page v2: geometry (three-tier archetype)

The Architecture page layout. Its numbers win over every older Architecture number in
`coords-cheatsheet.md`, `house-style.md` and the SKILL.md checklist. Reference: `example-architecture.drawio.xml`
(MedLens, 3 AZ). Starting point: the Architecture page of `skeleton-3az.drawio.xml`: copy it, rename, add or
remove lanes and cards, recompute with the formulas below.

All x / y are relative to the parent named in the first column. N = number of AZs (default 3).

---

## 1. Page frame and header

| Cell | Parent | x, y, w, h | Notes |
|---|---|---|---|
| `frame` | 1 | 0, 0, frame_w, frame_h | white, `strokeColor=#111827;strokeWidth=2` |
| `arch-brand` | 1 | 40, 46, 240.9, 50 | logo blob from the skeleton |
| `arch-title` | 1 | 310, 30, 1000, 120 | `<Project> — Solution Architecture` 32px bold, then a 17px grey context line: description · AWS region · N Availability Zones · environment |
| `arch-meta` | 1 | right_x, 52, 450, 76 | Version / Date / Creator / Reviewer table card |
| `users` | 1 | 60, row_abs − 36, 72, 72 | on the request row |
| `github` | 1 | 60, 350, 72, 72 | level with the band icons; `C1` into CodePipeline |

`mxGraphModel pageWidth = frame_w, pageHeight = frame_h`.

## 2. Cloud, edge & global card, region

```
cloud     parent 1      x 220, y 200, w = region.x + region_w + 30,  h = region.y + region_h + 40
glb       parent cloud  x 30,  y = row_abs − 200 − 342,  w 180, h 900        title pill "Edge & global"
          icons (72×72, x 54): Route 53 y 56 · CloudFront y 306 (on the request row) · WAF y 556 · IAM y 774
region    parent cloud  x 240, y 50, w = vpc.x + vpc_w + 40,  h = row_y + 175 + 55
```

`row_abs` = absolute y-centre of the request row (section 4). With the defaults: glb.y = 430.

## 3. Service band (supporting services) and workload row

```
card      parent region, h 175, w = 20 + 150·n   (n = icons, ≤ 5)
          title pill (14, 12, w = 20 + 10·characters, 26), 13px bold white on the category colour
          icons (72×72) x = 49 + 150·k, y 50; label 14px bold + 11px grey sub-line, labelWidth 160
band      y 50; x = 60, then previous x + w + 40:  CI/CD (#EA580C) · Security & identity (#DC2626) · Observability (#475569)
workload  y = row_y = vpc.y + vpc_h + 50; x = vpc.x + vpce.x (156), then previous x + w + 40, in journey order:
          Data & storage (#7C3AED) · Messaging (#DB2777) · AI / ML (#0D9488) · Application (#2563EB)
```

Card tints: CI/CD `#FFF7ED`, Security `#FEF2F2`, Observability `#F1F5F9`, Data `#F5F3FF`, Messaging `#FDF2F8`,
AI / ML `#F0FDFA`, Edge & global `#EFF6FF`.

## 4. VPC, tiers, AZ rows

```
vpc        parent region  x 60, y 300, w = 50 + az_w + 20,  h = 250·N + 200
tier-*     parent vpc     y 10, h 24, w 160: PUBLIC SUBNETS x 96 · APP SUBNETS x 50+app_x · DATA SUBNETS x 50+db_x
           12px bold, letter-spacing 1px, colour #7AA116 (public) / #00A4A6 (app, data). Keep them to two words:
           image-pull lines must enter the lanes to the right of the text.
az<k>      parent vpc     x 50, y = 80 + 250·(k − 1), w = az_w, h 220     dashed #9CA3AF rounded, no fill
az<k>-lbl  parent az<k>   x 0, y 104, w 36, h 116   "Availability Zone k", vertical, 12px, fill #F3F4F6
           (below the request row, which crosses AZ 2 at y 92)
subnets    parent az<k>, y 10, h 200, rounded, 1px stroke:
           public  x 46,                w 260   fill #F2F6E8 stroke #7AA116
           app     x 330,               w app_w fill #E6F6F7 stroke #00A4A6
           db      x app_x + app_w + 24, w db_w fill #D9F0F1 stroke #00A4A6
           name chip (text, 11px, right-aligned) at (x + w − 104, 184, 100, 22) inside the AZ
app_w = max(500, 196·n_app + 16)   db_w = max(500, 196·n_data + 16)   az_w = db_x + db_w + 16   (defaults 500 / 500 / 1370)
NAT        48×48 in each public subnet at (192, 102), label 12px "NAT Gateway" + sub-line
IGW        parent vpc  x −36, y = row_vpc − 36   (straddles the VPC's left border)
```

**Request row:** the icon row of AZ 2 (N ≥ 2): `row_vpc = 80 + 250 + 92 = 422` (vpc-relative), `row_abs =
200 + 50 + 300 + 422 = 972`. Users, CloudFront, IGW and ALB share this y-centre, so the request path is one
straight line.

## 5. Lanes (a service across all AZs)

```
lane       parent vpc, y 58, h = 250·N + 2 (752), dashed outline, no fill, strokeWidth 2, dashPattern 7 4
           ALB lane:      x 116, w 130, stroke #8C4FFF   (inside the public column)
           compute lanes: x = 50 + 330 + 16 + 196·i, w 180, stroke #ED7100
           data lanes:    x = 50 + db_x + 16 + 196·i, w 180, stroke #C925D1
pill       parent vpc, (lane_x + 8, 46, w = 30 + 7.6·characters, 24), 12px bold white on the lane colour.
           Name only ("Clinical API", "Aurora PostgreSQL"); w ≤ lane_w − 50 so an image pull can enter at 0.889.
icons      children of the lane: x = (lane_w − 72) / 2, y = 78 + 250·(k − 1)   (one per AZ)
           compute: "Fargate task"; data: role in the sub-line (writer / reader / primary / replica / standby)
           ALB: one icon on the request row, y = 328, sub-line "spans N AZs"
order      the lane the ALB routes to is the first compute lane (nearest the ALB); data edges pass other lanes
           only in the AZ gaps, where they hold no icon or label. No replication edges: the data lane shows it.
```

## 6. VPC endpoints bar

```
vpce       parent vpc, x 96, y = 80 + 250·N + 10 (840), w = vpc_w − 132, h 80, container
           fill #F8FAFC, stroke #475569 strokeWidth 1.5, dashed 4 3, rounded
vpce-icon  56×56 at (20, 12), resIcon endpoints, no label
vpce-txt   (92, 6, w − 108, 68), 13px: "<b>VPC endpoints</b> private path … — no traffic over the internet" then
           "Interface: <services the workloads call> · Gateway: S3 / DynamoDB"
```

## 7. Right column: legend and notes

```
right_x   = cloud.x + cloud_w + 40          frame_w = right_x + 450 + 40          frame_h = cloud.y + cloud_h + 50
legend    (right_x, 200, 450, 52 + 30·rows); heading 16px bold at (+16, +10); rows at y + 62 + 30·i:
          line sample 50 px (or a 42×20 swatch, or a step pill) at x + 16, text 13px at x + 76, w 354
          rows: one per edge kind drawn, then Public / Private app / Private data subnet, Service spanning N AZs,
          Step number (see Flow page)
notes     (right_x, legend bottom + 24, 450, ≥ 640): "Architecture notes" 16px bold; 4–6 notes, heading 13px bold
          #2563EB, body 13px / 18px #374151; facts from the design only (data residency, private by default,
          edge protection, resilience, encryption, identity), ≤ 160 characters each
```

## 8. Edges (all `parent="1"`, ≤ 18 on the page)

Each edge carries the **Flow step pill** of the same hop plus a ≤ 2-word phrase in the edge colour
(`<span …pill…>7</span>&nbsp;<span style="color:#7C3AED;font-weight:600;">Redis 6379</span>`, pill 12px). Styles:
request `#2563EB` 3px solid; DNS / security control `#2563EB` 2px dotted `2 4` with an open arrow; data `#7C3AED`
2.5px; AI / ML `#0D9488` 2.5px; async `#DB2777` 2.5px dashed `8 5`; CI/CD and image pull `#EA580C` 2.5px dashed
`8 5`; private AWS API `#475569` 2px dashed `4 3`.

| Edge | From → to | Ports and waypoints |
|---|---|---|
| 1 DNS | Users top → Route 53 left | exit (0.5, 0), point (96, route53_y_centre), entry (0, 0.5) |
| 2 HTTPS | Users → CloudFront | right 0.5 → left 0.5, straight |
| 3 inspect | WAF → CloudFront | WAF left 0.5, points (278, waf_y_centre), (278, cf_top + 0.8·72), entry CloudFront left 0.8 |
| 4 origin | CloudFront → IGW | right 0.5 → left 0.5, straight |
| (no pill) | IGW → ALB | right 0.5 → left 0.5, straight |
| 6 route | ALB → first compute lane | ALB right 0.5 → lane left, entryY = (row_vpc − 58) / lane_h (0.484) |
| 7, 8 data | compute lane → data lane | lane right → data lane left, exitY = entryY = gap: (315 − 58) / lane_h = 0.3418 (AZ1/AZ2), (565 − 58) / lane_h = 0.6742 (AZ2/AZ3); nearer data lane on gap 1 |
| (no pill) | compute lane → vpce | lane bottom 0.5 → bar top at the lane's x |
| A1, A3, 9 … | vpce → workload card | bar bottom at the card's centre x → card top 0.5: a straight drop |
| 10 retrieve | AI card → Data card | bottom → bottom, points at y = card_bottom_abs + 32 |
| C1 source | GitHub → CodePipeline | right 0.5 → left 0.5, straight |
| C5 image pull | CI/CD card → each compute lane | card bottom: one exit per lane (0.75, 0.9, …), one channel per lane between the card bottom and the VPC top (y 492, 522, …; the farther lane takes the higher channel and the exit further right), entry lane top 0.889 |

Run `tools/check_drawio.py` afterwards (SKILL.md step 9).
