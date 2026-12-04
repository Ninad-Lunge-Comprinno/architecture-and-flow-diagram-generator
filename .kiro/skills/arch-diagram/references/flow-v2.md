# Flow page v2: geometry (tracks × column grid)

The Flow page layout. Its numbers win over the older "Flow page (v2)" numbers in `coords-cheatsheet.md` and over
`flow-design.md` wherever they differ; `flow-design.md` still decides **what** goes on the page (tracks, depth, steps).
Reference: `example-flow.drawio.xml` (MedLens). Starting point: the Flow page of `skeleton-3az.drawio.xml`.

The Flow page is **flat**: every cell `parent="1"`, absolute coordinates; the cloud, Region and VPC are decorative
boxes drawn behind the nodes (`container=0`). Icons 120×120, name 22 px bold, sub-line 17 px grey, `labelWidth=230`.

---

## 1. Frame, header, legend

| Cell | x, y, w, h | Notes |
|---|---|---|
| `f-frame` | 0, 0, 2420, frame_h | white, black 3 px |
| `f-brand` | 40, 30, 240.9, 50 | logo blob from the skeleton |
| `f-title` | 300.9, 0, 760, 200 | `<Project> Flow Diagram` 32 px, grey context line (description · Region · AZs · environment · **dominant journey**), Version / Date / Creator / Reviewer |
| `f-legend` | 1748, 20, 632, 184 | heading 20 px bold at (+16, +12). Two columns of 4 rows, y = 78 + 32·i: **left** one row per track used (track colour, 3 px solid, sample x 1764–1818, text x 1828); **right** line styles (synchronous 3 px, async / event / deploy dashed `8 6`, control / DNS / response 2 px dotted `2 4`, branch 2 px solid; sample x 2064–2118, text x 2128) |

`pageWidth = 2420`, `pageHeight = frame_h`. Nothing may sit at a negative or offset origin.

## 2. Tracks (full-width tinted strips)

```
track      x 40, w 2340, fill = track tint, no stroke
           y: first track 320, next = previous y + h + 10
           h: 310 for a one-row track, 550 for a two-row track (main row + support row)
pill       (56, track_y + 16, w = 20 + 10·characters, 36), 18 px bold white on the track colour
order      top to bottom: Ops & security (#475569 / #F8FAFC) · CI/CD delivery (#EA580C / #FFF7ED) ·
           Async & events (#DB2777 / #FDF2F8) · Request path (#2563EB / #EFF6FF), dominant journey last
icon rows  main row y = track_y + 80;  support row y = track_y + 320 (two-row tracks)
```

Use only the tracks the system has; when one is dropped, every track below moves up by its h + 10. The dominant
journey's track is the two-row track: the main path runs along its main row; services the main path calls (DNS,
security controls, identity, caches, databases, retrieval) sit in the support row below their caller's column.

## 3. Column grid

```
external column   x 120                          users, GitHub, third parties (left of the cloud)
edge columns      x 380, 660                     Route 53 / CloudFront / WAF (in the cloud, left of the Region)
region columns    x = 1000 + 280·k  (k = 0 … 4)  1000, 1280, 1560, 1840, 2120
```

Centres are 280 apart, so 230-wide labels keep 50 px between them. A node keeps its column in every track: a
service drawn in two tracks would be two nodes, so draw it once, in the track of its first step. Columns follow the
order the dominant journey reaches the nodes (`layouts.md` B2). More than 5 region columns: frame_w and every box
right edge grow by 280 per extra column.

## 4. Scope boxes (decorative, behind the nodes)

```
f-cloud    x 320, y 230,  right = region right + 60, bottom = region bottom + 40
f-region   x = first region column − 120 (880), y 290, right = last column + 180 (2300),
           bottom = last track bottom + 30
f-vpc      x = first VPC column − 60, w = 280·n − 40 (n = VPC columns), y = top track holding a VPC node + 30,
           bottom = last track bottom − 10
```

The VPC box covers whole columns: a non-VPC node (S3, SQS, Bedrock) never sits inside it, so put VPC services
(ALB, ECS tasks, caches, databases) in adjacent columns. Group styles as in the example (AWS Cloud `group_aws_cloud_alt`,
Region `group_region` dashed #147EBA, VPC `group_vpc` #248814), 22 px titles.

## 5. Edges and step labels

| Kind | Style |
|---|---|
| main path (dominant journey) | track colour, 4 px solid, `endArrow=block;endSize=7` |
| branch | 2 px solid (e.g. cache miss → database) |
| async / CI/CD / event | 3 px dashed `8 6` |
| DNS / security control / ops | 2 px dotted `2 4`, `endArrow=open` |

Label: step pill (16 px bold white on the track colour, `padding:2px 9px;border-radius:14px`) + `&nbsp;` + ≤ 2-word
phrase, 17 px, `labelBackgroundColor=#FFFFFF`. Numbers: request path 1, 2, …; async A1…; CI/CD C1…; ops O1…. The
same hop on the Architecture page carries the same number.

Routing (all straight or one-bend orthogonal, waypoints in the 50 px gaps between label columns):

- **Along a row:** right 0.5 → left 0.5, straight.
- **Two edges leaving one node to the right** (ALB → service on the main row while the main path also arrives at
  0.5): use 0.25 for the second edge on both ends.
- **Down to the support row:** leave the caller's left side (0.5 or 0.75), drop in the gap left of the caller
  (x = caller_x − 110 or − 50), enter the target's side at 0.5. Two drops from one caller take different exits
  (0.5 / 0.75) and different gap x (−110 / −50) so they never share a line.
- **Control into the main row from the support row** (WAF → CloudFront): leave the right side, rise in the gap
  right of the column (x = node_x + 170), enter the node's right side at 0.8.
- **DNS:** Users right 0.9 → gap x 280 → Route 53 left 0.5.
- **From a scope box** (VPC → Secrets Manager): leave the box top at a column gap, enter the target's side at 0.25
  so the target's 0.5 port stays free for its own row edge.

## 6. Flow steps panels

```
f-steps    (40,   cloud bottom + 40, 1150, h)    "Flow steps": the dominant journey's section
f-steps2   (1230, cloud bottom + 40, 1150, h)    "Flow steps (cont.)": the other tracks' sections
h          = 74 + 40·sections + 30.5·rows (≥ 520, both panels the same height); frame_h = panel bottom + 40
```

One HTML table per panel (see the example): section heading 17 px bold uppercase in the track colour, then one row
per step: pill · **source → target** (bold, no wrap) · one sentence · protocol / API in grey. Every pill on the page
has a row; no row without a pill.

Run `tools/check_drawio.py` afterwards (SKILL.md step 9).
