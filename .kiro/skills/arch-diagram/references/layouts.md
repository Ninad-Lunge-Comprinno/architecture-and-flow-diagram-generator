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

### A6. Three-tier presentation (v2 layout)

**Geometry: `references/architecture-v2.md`. Template: the Architecture page of `skeleton-3az.drawio.xml`. Worked
example: `example-architecture.drawio.xml` (MedLens).** The three-tier Architecture page uses this layout and its
numbers (2560 px page, 72 px icons, 14 / 11 px labels); the older 120 px Architecture numbers in
`coords-cheatsheet.md` and `house-style.md` do not apply to it. What the layout consists of:

- **Header:** brand, `<Project> — Solution Architecture` plus a grey context line (description · Region · AZs ·
  environment), metadata card top right.
- **Right column outside the cloud:** legend (one column, edge samples then subnet swatches, lane swatch, step pill)
  and the **architecture-notes panel** below it: 4–6 facts from the design (data residency, private by default, edge
  protection, resilience, encryption, identity), never generic advice.
- **Edge & global card:** a vertical card on the left inside the cloud: Route 53, CloudFront (on the request row),
  WAF, IAM.
- **Service band** across the Region top: CI/CD, Security & identity, Observability cards.
- **VPC:** tier headings (PUBLIC / APP / DATA SUBNETS, two words each); one dashed AZ row per AZ with a vertical
  label; subnets with a name chip bottom right; IGW on the VPC's left border on the request row; small NATs.
- **Lanes:** every service that spans the AZs is a dashed lane with a coloured name pill on its top border: the ALB
  (public column), each ECS / EKS service (app column), each multi-AZ store (db column). One icon per AZ, the role in
  the sub-line. A store's lane replaces replication edges.
- **VPC endpoints bar** at the VPC bottom when the workloads reach AWS APIs privately; compute lanes drop into it, and
  it drops straight into the **workload row** (Data & storage, Messaging, AI / ML, Application) below the VPC.
- **Step pills on every edge:** the Flow step number of the hop plus a ≤ 2-word phrase in the edge colour. They
  replace the black callouts (A4) on this layout.

**Lane order.** The compute lane the ALB routes to is the one nearest the ALB, so the request row stays short; its
edges to the data lanes run straight across an AZ gap (gap 1 to the nearer data lane, gap 2 to the farther one) and
pass other lanes only inside the gap, where they hold no icon or label. Without endpoints, workload edges leave the
lane bottom (A3).

---

## Part B: Flow page

Geometry: `flow-v2.md` (tracks, column grid, two-row dominant track, steps panels). Example: `example-flow.drawio.xml`.
The rules below decide the shape of the dominant track and the column order inside that grid.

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
