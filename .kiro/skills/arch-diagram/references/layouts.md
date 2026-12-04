# Layouts: make every system look like itself

Two systems with different behaviour must produce visibly different diagrams. Past outputs all looked alike: the
3-AZ grid filled the Architecture page whatever the workload, the services that defined the system sat as
unconnected icons in the card band, and the Flow page was the same striped grid every time. This file chooses
the **shape** of both pages. All numbers that are not here are in `coords-cheatsheet.md`. Worked example:
`example-architecture.drawio.xml` (three-tier archetype with a workload row, workload edges and callouts).

Read it at step 2 (Architecture) and step 7 (Flow) of `SKILL.md`.

---

## Part A: Architecture page

### A1. The archetype is a decision, not a default

Decide from the system's compute, in this order. Write the choice and its reason in `plan.md`.

| If the system has… | Archetype | AZ grid? |
|---|---|---|
| ECS / EKS / EC2 / ASG tiers or a Multi-AZ database in a VPC | Three-tier VPC (skeleton) | yes: AZ placement carries information (tasks per AZ, writer/standby) |
| Lambda / API Gateway / Step Functions / DynamoDB, nothing AZ-replicated | Serverless (stage groups) | no |
| ingestion → processing → lake / warehouse → BI as the main purpose | Data pipeline (stage groups) | no; a VPC box only around VPC-bound stages |
| Both a VPC tier and a serverless or pipeline half of similar weight | Three-tier VPC + workload row (A2) | yes, for the VPC half only |
| On-prem or another account in the main path | Hybrid / Multi-account on top of one of the above | as above |

Do not use the 3-AZ grid to make a serverless or pipeline system look "complete". An empty AZ grid with a few icons
in it is the main reason diagrams look the same.

### A2. Workload row (three-tier archetype)

The card band above the VPC keeps **only supporting services**: `glb-global`, `svc-ops`, `svc-delivery`. The services
the workload itself calls (`svc-app`, `svc-async`, `svc-data`, `svc-ai`, and any other workload category) go in a
**workload row below the VPC**, in the order the main journey reaches them (left → right). In stage-group archetypes
the stage groups already are the workload; this section does not apply.

```
cards        same card style, title pill and icon layout as the band (cheatsheet "Service band"), parent = region
row y        region-relative  wy = vpc.y + vpc_h + 40·(e + 1)        e = number of workload edges (A3), 0 → +40
row x        left-aligned: x_0 = 85, x_(j+1) = x_j + w_j + 30; row_w ≤ region_w − 170, else a 2nd row at wy + 240
heights      region_h = wy + 240·(rows − 1) + 220 + 80    cloud_h = 285 + region_h + 85    border_h = cloud_h + 370
band         with only Global / Ops & security / CI/CD the band usually needs one row: vpc.y = 300 (cheatsheet)
```

The skeleton's band and the VPC do not move when the row is added; only the region, cloud and border grow.

### A3. Workload edges (2–4, three-tier archetype)

With a VPC endpoints bar (A6) the workload edges are straight drops from the bar; the routing below is for designs
without endpoints.

The Architecture page now shows the workload's main path, not only the inbound path. Besides the allowed set
(inbound path, ECR pull, lane → data lane) draw **2–4 workload edges**: one per workload card the
compute calls on the main journey (for example lane → Messaging `enqueue`, lane → AI / ML `invoke`, lane → Data
`search`). Total edges on the page ≤ 12. Everything else (ops calls, secrets, DNS, WAF) stays on the Flow page.

Routing (all `parent="1"`):

```
source       the cluster lane, BOTTOM side (exitY = 1; the lane is a container, its bottom is not a label zone).
             No lane: the app subnet of the last AZ row, bottom side.
target       the workload CARD, TOP side (entryY = 0), entryX = (30 + 160·k + 60) / card_w under target icon k
channels     y_k = vpc_abs_bottom + 40·k   (k = 1…e)        vpc_abs_bottom = vpc_abs_y + vpc_h
exit ports   exitX distinct per edge; a target directly below the lane gets a straight vertical drop:
             exitX = (target_x_abs − lane_abs_x) / lane_w (4 decimals), no waypoints, no channel needed
order        edges turning LEFT: the farther target takes the left-most port and the smallest k (highest channel);
             edges turning RIGHT: mirror. Then no two workload edges cross.
             every drop must clear the last AZ's task icon and its label: pick exitX outside the task's x-range
             (the lane's left or right margin), never under the task
waypoints    (port_x, y_k), (target_x_abs, y_k)
style        colour by what the edge carries (cheatsheet "Edge styles"): async pink dashed, AI / ML teal solid,
             data violet solid, application blue solid
label        tag pill (≤ 2 words) on the horizontal run, ≥ 20 px from callouts and other lines (move it with
             mxGeometry x = −0.9 … 0.9); no label on a vertical-only edge
```

### A4. Numbered callouts (AWS style)

AWS reference architectures number the main path with black callouts. Put **3–6 callouts** on the Architecture page,
on the request path and the workload edges.

```
cell       id co-<n>, parent 1, 36×36, written AFTER the edges (on top)
style      ellipse;whiteSpace=wrap;html=1;aspect=fixed;fillColor=#16191F;strokeColor=#FFFFFF;strokeWidth=2;
           fontColor=#FFFFFF;fontStyle=1;fontSize=14;align=center;verticalAlign=middle;
text       the Flow page step token of the same hop ("1", "4", "A1", "M2"), so a reader looks it up in the steps panel
place      centred ON the edge's longest segment, 40 px from that segment's start. A workload edge that drops
           straight out of the VPC: midway between the VPC bottom and the card top. Keep ≥ 20 px from icons,
           label zones, borders and other callouts; move the edge's tag pill (mxGeometry x) if needed
legend     one row "Step (see Flow page)" with a 24×24 callout sample (same style, fontSize=12, strokeWidth=1)
```

Do not change the callout colour, shape or size, and do not mix sizes (AWS icon guidelines). The coloured step pills
on the Flow page stay as they are.

### A5. Show the design, not boilerplate

- A subnet tier the design does not have gets **no column** (no db subnets without a VPC database, no public
  subnets for an internal-only workload). Recompute the wrap rule.
- A subnet tier that exists but holds no icon (public subnets that only hold the ALB's nodes, drawn in the entry
  column) is a **slim column**: `w = 200`, label only. Recompute `app_x`, `lane_x` and the wrap rule from the
  cheatsheet formulas; do not use a preset.
- Never add icons to fill space, and never leave a whole AZ row as empty boxes: if nothing is AZ-placed, the
  archetype is wrong (A1).

### A6. Three-tier presentation (data lanes, endpoints bar, notes)

Worked example: `example-architecture.drawio.xml`. These elements make the three-tier page read as a design rather
than a grid; all of them use the house sizes (120 px icons, 18 px labels).

**Tier headings.** One text cell per subnet column, inside the VPC, above the first AZ row:

```
id tier-public | tier-app | tier-db, parent = vpc, x = az_x + column_x, y = 38, w = column width (≤ 300), h = 30
text PUBLIC SUBNETS · PRIVATE · APP SUBNETS · PRIVATE · DATA SUBNETS
style text;html=1;strokeColor=none;fillColor=none;align=left;verticalAlign=middle;whiteSpace=wrap;fontSize=15;fontStyle=1;
      fontColor=#248814 (public) | #147EBA (app, data);spacingLeft=4;
```

No line may cross a heading: an ECR pull leaves the lane top at `exitX = 0.9` (right of the app heading), never 0.5.

**Data lanes (no replication edges).** A VPC data store with a node in every AZ (Aurora writer + readers, RDS
Multi-AZ writer + standby, ElastiCache primary + replicas, OpenSearch in VPC mode) is drawn like a cluster lane over
the db column: one icon per AZ inside it, the role in the sub-line (`writer`, `reader`, `standby`, `primary`,
`replica`). The lane already says "replicated across AZs", so **no replication edges** are drawn.

```
lane-<store>  parent = vpc, x = az_x + db_x + 30, y = lane_y (170), w = 240, h = lane_h (1110 for 3 AZ)
              style = the cluster-lane style with strokeColor / fontColor #C925D1, value "<b>Aurora PostgreSQL</b>"
badge         as the ECS badge, resIcon of the store, fillColor=#C925D1, at (lane_x + 8, lane_y + 8)
icons         children of the lane: x = 60, y = 25 / 485 / 945 (same rows as the tasks)
two stores    db subnet w = 600; the second lane at az_x + db_x + 330
```

Compute lane → data lane: straight across an AZ gap. Leave the compute lane's right side and enter the data lane's
left side at the same `exitY = entryY = (gap_y − lane_y) / lane_h` (gap 1 = AZ1/AZ2: vpc-rel y 480 → 0.2793). With
two data lanes, the main-path store is the nearer lane (gap 1); the edge to the farther lane uses gap 2 and passes
the nearer lane only inside that gap, where it has no icon or label. The compute lane that calls the data lanes sits
next to the db column (two compute lanes: the other one goes further left).

**VPC endpoints bar.** When private workloads reach AWS APIs through VPC endpoints (stated, or no internet egress for
them), draw the bar and route all workload edges through it. Without endpoints, use A3.

```
vpce        parent = vpc, x = 40, y = last_az_bottom + 40, w = vpc_w − 80, h = 120, container
            style rounded=1;arcSize=10;fillColor=#F8FAFC;strokeColor=#475569;strokeWidth=2;dashed=1;dashPattern=4 3;
vpce-icon   resIcon=mxgraph.aws4.endpoints, 80×80 at (24, 20), no label
vpce-text   text cell at (124, 10, w − 140, 100), 17 px: "<b>VPC endpoints</b> private path … ", then
            "Interface: <the services the workloads call> · Gateway: S3 / DynamoDB"
vpc_h       = bar_y + 120 + 40                                    (3 AZ: 1380 + 160 = 1540)
row y       = vpc.y + vpc_h + 80   (workload row: straight drops need no channels)
```

Edges (≤ 16 on the page with the bar):

- compute lane bottom → bar top, slate `#475569` dashed `4 3` ("Private AWS API" in the legend). `exitX` in the
  lane's left or right margin (clear of the last task's label), `entryX = (x_abs − bar_abs_x) / bar_w`.
- bar bottom → each workload card top, a **straight drop** at the card's centre: `exitX = (card_centre_abs −
  bar_abs_x) / bar_w`, `entryX = 0.5`, `entryY = 0`, colour by what it carries (async pink dashed, AI teal, data
  violet). No waypoints. Each drop carries its numbered callout midway between bar and card (A4).

**Architecture notes panel.** A card right of the cloud with 4–6 short notes that a reviewer needs and the
diagram cannot show: data residency, private networking, edge protection, resilience, encryption, identity. Only facts
stated or decided in the design; each note ≤ 130 characters; no generic advice.

```
notes   parent = 1, x = cloud_abs_right + 60, y = cloud_abs_top, w = 600, h = 76 + 114 · notes
        title 22 px bold, note heading 18 px bold #2563EB, body 16 px / 22 px #374151
        style rounded=1;arcSize=2;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#D1D5DB;align=left;verticalAlign=top;spacing=16;
border  border_w = notes_x + 600 + 40; the legend moves with it (x0 = border_w − 40 − w)
```

**Legend additions.** A third column of swatches: public subnet, private app subnet, private data subnet (54×20
rounded cells in the subnet fill/stroke) and "Service across AZs" (white, lane stroke). The edge columns list
"Private AWS API" when the bar is drawn; there is no replication row.

---

## Part B: Flow page

### B1. Pick the layout pattern from the dominant journey

The **dominant journey** is the one the system exists for (the most steps, or the user's stated purpose). Its track
uses one of these patterns; supporting tracks keep the plain one-row layout. Write the pattern in `plan.md`.

| Pattern | Dominant journey | Shape of the dominant track |
|---|---|---|
| **R · Request line** | web / API request | row 0 = the main call chain, one column per hop in call order; row 1 = branches under their caller (cache, identity, secrets) |
| **E · Hub and spokes** | events, queues, fan-out | 3 rows: producer(s) left on the middle row, the bus / topic / queue in the next column on the middle row, consumers stacked in the column after it (rows 0–2), each consumer's own writes to its right |
| **S · Stage columns** | ingestion → processing → storage → serving | one column per stage with a grey stage header in the strip (`Ingest`, `Process`, `Store`, `Catalog & query`, `Consume`); parallel sources stacked in the first column |
| **T · Two phases** | RAG, document AI, ML (offline build + online use) | ingest phase on the upper track (`pipeline` or `ai`), query phase on the `request` track below; the shared store (vector index, results bucket, model) sits on the upper track one column right of the node that reads it |
| **D · Delivery line** | CI/CD is the subject | repo → pipeline → build → registry → deploy target on one straight row |

Pattern details:

- **Stage header (S):** text cell `f-stage-<k>`, x = column x − 40, y = track top + 20, w = 200, h = 28 (right of the track title pill),
  `text;html=1;align=center;fontSize=17;fontStyle=1;fontColor=#6B7280;`. Give the track 2 rows if any stage has two
  nodes.
- **Shared store (T):** the reader on the request track leaves its **top** (or right) side, rises in the near channel
  and enters the store's **left** side. Never into the store's bottom (its label).
- **Hub (E):** the hub's right side carries one edge per consumer at 0.25 / 0.5 / 0.75 (port ledger); a fourth
  consumer moves to the next column.
- A system can use one pattern only for its dominant track. If two journeys are equally dominant and do not fit on
  one page, use a second page `Flow – <Journey>` (ask first, `SKILL.md`).

### B2. Columns follow the journey

Columns are ordered by **the order the dominant journey first reaches each node**, within the scope boxes:

- Global nodes (Route 53, CloudFront, a CloudFront WAF) in the global columns, left of the region.
- Inside the region, a regional node the journey reaches **before** the VPC (API Gateway, an S3 upload bucket, an
  ingest queue) goes in a **left regional column** (`nl`, cheatsheet "Flow page"); one reached after the VPC goes
  right of it. VPC-bound nodes stay one contiguous block inside the VPC box.
- In a track that holds no VPC-bound node, any column may be used: put each node under the column of the step it
  belongs to, so a reader can follow the story top to bottom as well as left to right.

### B3. One clear main path

- The dominant journey's happy-path edges are **4 px** (`strokeWidth=4`); every other edge keeps its width.
- A **branch** (cache miss, retry, DLQ, failure, optional call) is 2 px and its verb phrase starts with the condition:
  `miss: SQL`, `fail: DLQ`, `retry`. Keep it ≤ 8 characters between neighbours; when even that does not fit
  (label table, cheatsheet "Flow collision checks"), keep only the pill: the 2 px line and the panel row carry the
  condition.
- The legend's pattern column gets a fourth row `Branch / condition` (2 px sample in `#374151`).

### B4. Distinctiveness check (self-review)

Write three lines in `plan.md` before saving:

1. **Archetype** and why (A1), **Flow pattern** and the dominant journey (B1).
2. **What the reader sees first** on each page, in one sentence. It must name the system's purpose (for example
   "documents go through OCR and Bedrock into a vector index"), not "users reach an ALB".
3. **Swap test**: would either page look the same for a different system with the same compute? On the Architecture
   page: is the workload row (or the stage groups) with its workload edges present? On the Flow page: is the
   dominant track laid out with its pattern, not the plain grid? If the answer is "same", change the layout.
