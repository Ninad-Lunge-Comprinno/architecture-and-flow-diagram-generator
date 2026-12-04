# Flow page design (v2: tracks, numbered steps, steps panel)

The Flow page explains **how the system behaves**: who calls what, in which order, synchronously or not, with
which protocol and credentials. A Flow page that is one row of icons with five arrows is a failure even when it
looks tidy. Every system has a different set of journeys, so every Flow page should look different.

Geometry (tracks, column grid, scope boxes, routing, panel sizes) lives in `flow-v2.md`; it overrides the cheatsheet's
"Flow page (v2)" section. This file
holds the design rules and the pattern library. The worked example is `example-flow.drawio.xml` (MedLens); start from the Flow page of `skeleton-3az.drawio.xml`. Read it once
before your first Flow page: it is the reference for look, density and routing. Do **not** copy its services.

---

## 1. Anatomy

```
┌ logo ─ title (+ context line) ───────────────────────────────────── legend ┐
│▌Ops    │       │   AWS Cloud ┊ Region ┊   ops nodes (secrets, KMS, logs)    │  ← track strip (tinted band)
│▌CI/CD  │ actor │             ┊        ┊   pipeline → build → registry       │
│▌Async  │       │             ┊  ┌ VPC ───────────┐ queues, topics        │
│▌Request│ actor │ global cols ┊  │ VPC-bound cols │ regional cols         │  ← request path at the bottom
│        │       │             ┊  └────────────────┘                       │
│ ┌ Flow steps ─────────────────────┐ ┌ Flow steps (cont.) ────────────┐ │
│ │ ① Users → Route 53   what · protocol │ │ A1 API → SQS   what · protocol │ │
└──────────────────────────────────────────────────────────────────────────────┘
```

- **Scope boxes, journey columns** (left → right): actors outside the cloud, global services (cloud, outside the
  region), then the region with the VPC box inside it. Within those boxes the columns follow the order the dominant
  journey reaches the nodes; a regional node reached before the VPC sits left of it (`layouts.md` B2).
- **The dominant track has a shape**: request line, hub and spokes, stage columns, two phases or delivery line
  (`layouts.md` B1). Supporting tracks stay one plain row.
- **Rows are tracks**: each track is one journey type, drawn as a full-width tinted strip with a vertical
  coloured label pill on the left. A track has 1 or 2 rows of nodes.
- **Every edge carries a step pill** (`1`, `2` … for the request path; `A1`, `P1`, `M1`, `C1`, `O1` for the
  other tracks) and a short verb phrase.
- **The steps panel** below the cloud repeats every step as a table row: pill · hop · what happens · protocol.
  This is where the detail lives; arrows stay short.
- **The legend** (top right) is the shared legend component (same as the Architecture page): real line samples
  for the tracks used and the three line patterns.

## 2. Tracks: pick the ones the system actually has

| Track id | Name | Colour | Prefix | Include when the system has… |
|---|---|---|---|---|
| `request` | Request path | blue | `1, 2, 3…` | always: the primary user/client journey |
| `async` | Async & events | pink | `A` | queues, topics, event buses, workers, schedulers, webhooks |
| `pipeline` | Data pipeline | violet | `P` | ingestion, streaming, ETL, lake, warehouse, BI |
| `ai` | AI / ML | teal | `M` | Bedrock, SageMaker, RAG, OCR/ASR, embeddings, vector store |
| `delivery` | CI/CD delivery | orange | `C` | pipelines, builds, image registries, IaC deploys (when in scope or asked) |
| `ops` | Ops & security | slate | `O` | secrets, KMS, logs/metrics/traces, audit, backups |

Rules:
- `request` is mandatory. Add a track only when the system has services for it. **Never invent services to
  fill a track.** Two to four tracks is typical; five is the maximum on one page.
- **Fixed order, top → bottom:** `ops` → `delivery` → `pipeline` → `ai` → `async` → `request`. Supporting
  concerns sit on top, the user's journey at the bottom, closest to the steps panel. The VPC box spans from the
  first track with a VPC-bound node down to `request`; a track inside that span keeps its regional nodes in the
  regional columns (right of the VPC).
- **Pick the dominant journey** (the one the system exists for) and its layout pattern before placing nodes
  (`layouts.md` B1). The fixed track order still applies; the pattern decides the rows and columns inside the
  dominant track.
- More than five journeys, or a second journey just as important as the first → add an extra page named
  `Flow – <Journey>` (for example `Flow – Nightly ETL`) with the same structure. Ask before adding one unless
  the user asked for several flows.

## 3. Depth: what a detailed flow contains

Walk the request like a packet and list every hop that a reviewer would ask about. For each track, check:

1. **Entry**: DNS resolution (Route 53), edge (CloudFront / Global Accelerator), WAF/Shield inspection, TLS
   termination point.
2. **Identity**: where the user signs in (Cognito / IdP) and where the token is validated (ALB auth action,
   API Gateway authorizer, or the app). Identity validates; it is not a proxy in the request path.
3. **Routing**: load balancer / API Gateway rule → target (service, function, task group).
4. **Business logic**: each service-to-service call that matters, with sync vs async made explicit.
5. **Data**: cache read (hit/miss), database read/write (writer vs reader endpoint), object storage.
6. **Async side effects**: publish → queue/topic/bus → consumer → its own writes / notifications; retries and
   DLQ in the step text.
7. **Response**: one dotted response edge back to the actor (from the outermost hop), when the request returns
   data.
8. **Ops**: secrets fetch, KMS decrypt, logs/metrics/traces, audit (one edge per concern, not one per service).

A typical web system lands at **10–20 steps**. Never fewer than 6 numbered steps.

Each steps-panel row has four parts:
- **Hop**: `Source → Target`, using the node names as they appear on the canvas.
- **What happens**: one line (≤ 56 characters) that says *what* and *why*, e.g. "On a cache miss or write:
  SQL transaction on the writer endpoint."
- **Protocol**: the protocol/port or API call, e.g. `HTTPS 443`, `PostgreSQL 5432`, `SendMessage`,
  `kms:Decrypt`.
- If a fact is not in the requirements (port, protocol), use the service default and do not invent product
  features. Write "assumed" in the summary for anything material.

## 4. Pattern library (compose tracks from these)

Each pattern lists its nodes in track order and the step sequence. Combine patterns; renumber steps per track.

| Pattern | Track | Steps (edge label → panel detail) |
|---|---|---|
| **Web request (edge)** | request | DNS lookup → HTTPS request → WAF inspect (dotted, WAF → target) → origin/forward → route → … → response (dotted) |
| **API (serverless)** | request | DNS → HTTPS → API Gateway (authorizer validates JWT) → invoke Lambda → DynamoDB get/put → response |
| **Sign-in** | request | user → Cognito (hosted UI / SRP) → tokens returned → token sent with API call → validated at ALB/API GW/app |
| **Cache-aside** | request | app → cache GET (hit returns) → on miss: DB query → cache SET (async, optional) |
| **Read/write split** | request | writes → writer endpoint; reads → reader endpoint (two edges, two steps) |
| **Queue worker** | async | producer → SendMessage → consumer long-poll → process → writes → (DLQ after N retries, in text) |
| **Fan-out** | async | producer → SNS/EventBridge → rule/subscription → N consumers (one edge and one step per consumer: `A2`, `A3`, …) |
| **Saga / orchestration** | async | trigger → Step Functions → task 1 → task 2 → compensation on failure (text) |
| **Streaming** | pipeline | producers → Kinesis/MSK → consumer (Lambda/Flink/Firehose) → S3/OpenSearch/Redshift |
| **Batch ETL / lake** | pipeline | source → landing S3 → Glue job → curated S3 → Glue Catalog → Athena/Redshift → QuickSight |
| **RAG** | ai | query → embed (Bedrock embeddings) → vector search (OpenSearch/Aurora pgvector/KB) → prompt + context → Bedrock model → response; ingestion as P-steps |
| **Document AI** | ai | upload to S3 → event → Textract/Transcribe → post-process → store results → notify |
| **CI/CD containers** | delivery | merge → CodePipeline → CodeBuild (test, build) → push to ECR → deploy to ECS/EKS (tasks pull image, in text) |
| **Ops baseline** | ops | VPC workloads → CloudWatch (logs · metrics); VPC workloads → Secrets Manager; Secrets Manager → KMS decrypt |

Ops edges may use the **VPC box as the source** (meaning "every workload in the VPC"): one edge per concern,
leaving the box **top** in a gap channel and entering the ops node from the side (cheatsheet gives the formula).
They cross the CI/CD track; crossings hop (`jumpStyle=arc`).

## 5. Lines, pills, labels

- **Same family as the Architecture page**: 3px lines (2px dotted), rounded corners, block arrows, arc jumps.
- **Colour = track** (table above), **pattern = kind**: solid = synchronous call; dashed `8 6` = async /
  event / deploy; dotted `2 4` with an open arrow = control (DNS, WAF inspect, secret fetch) and responses.
- **Weight = importance**: the dominant journey's happy path is 4 px; branches (cache miss, retry, DLQ, failure,
  optional calls) are 2 px and their phrase starts with the condition (`miss: SQL`, `fail: DLQ`). The legend's
  pattern column lists `Branch / condition` (`layouts.md` B3).
- **Step pill**: the edge value starts with the pill span (cheatsheet), then a non-breaking space and a ≤ 3-word verb
  phrase ("route", "GET cache", "OrderPlaced"). No sentences on the canvas. Inside the XML attribute the space is
  written `&amp;nbsp;` — a bare `&nbsp;` is not an XML entity and makes the whole file invalid.
- **Node labels are two lines**: bold service or component name (≤ 18 characters), then a grey sub-line with
  the role or tech ("ECS Fargate", "writer endpoint", "orders queue + DLQ"). Use component names on the Flow page
  ("Orders API", "Order Worker"); keep the service in the sub-line so the Architecture page names map across.
- External systems (GitHub, Stripe, an on-prem ERP, a SaaS API) are drawn with **their logo from the draw.io
  library** (`shapes-thirdparty.md`), never an empty or dashed box and never an AWS icon. Place them in the actor
  column of the track they start, or in the external column right of the cloud. A source repo always starts the
  CI/CD track: step `C1` runs from it (`push · webhook`) to the pipeline.

## 6. Routing: place first, then route

Most overlaps come from **where the nodes sit**, not from the edge. Previous outputs had three failures: a
straight edge running over a node between its two ends, three edges leaving one port and sharing a line, and
labels printed on top of icons. The rules below rule all three out. Apply them in order.

**Box of a node** (for every check below): the icon `x … x+120, y … y+120` **plus its label zone**
`x−25 … x+145, y+120 … y+170`. Keep every edge segment and every edge label **≥ 20 px** outside every box
except the edge's own source and target.

### 6a. Placement (before drawing any edge)

1. **Neighbour rule.** A straight horizontal edge joins two nodes in the same row **only if no node sits between
   them**. If A calls B and C, and B sits between A and C in that row, C may not stay there: move C to the
   track's second row (in B's column or the next one) or reorder the columns. *Wrong:* `Clinical API → OpenSearch`
   drawn straight through `ElastiCache`.
2. **Fan-out stack.** A node with three or more outgoing edges gets its targets in a **vertical stack**: the first
   target on the same row in the next column, the next ones on the rows below in that column (give the track 2
   rows), or in the next columns of row 1. Each edge leaves a different port (rule 6b.2).
3. **Callers left of callees.** Order columns so that most edges point right. An edge that has to come back
   left goes through a gap channel on a free row, never back across its own source.
4. **Two-row tracks.** Any track where one node calls two or more others needs 2 rows. Plan the rows before
   drawing.

### 6b. Edges

1. **Never exit or enter through the bottom of an icon** (`exitY=1` / `entryY=1` on an icon is never allowed).
   Use left, right or top. The VPC box is exempt.
2. **One port, one edge.** No two edges share an exit point or an entry point, **incoming or outgoing**, and no two
   edges share any segment (two collinear runs on top of each other). Parallel runs stay ≥ 30 px apart. Each icon
   has 9 usable connection points: left, right and top sides × `0.25 / 0.5 / 0.75` (the bottom is reserved for the
   label). Assign them with the **port ledger** (§6e). *Wrong:* `A1 SQS → Worker` enters the Worker's right side at
   0.5 while `A2 Worker → Textract` leaves the same point; the two labels pile up on one spot.
3. **Horizontal edges between neighbours are straight**: equal y-centres, `exitY` = `entryY`, no waypoints.
4. **Every bent edge has explicit waypoints.** Its vertical travel sits in a gap channel (near `x+170`, far
   `x+230`). Its horizontal travel sits on a row's y-centre or in the 60 px gap between rows. Never leave a bend
   to draw.io's auto-routing: it cuts through nodes.
5. **Several edges leaving one side** use distinct ports. The edge that leaves lower takes the nearer channel when
   both turn down, so the two never cross. Mirror the rule when they turn up. Two vertical edges in the same gap
   use the near and the far channel, never the same x.
6. **Request and response between the same pair** run as two parallel lines (ports 0.25 and 0.75, recorded in the
   port ledger like any other edge).
7. Edges stay ≥ 30 px from container borders except where they cross them. If two edges must cross, move a node
   first. A crossing that remains hops (`jumpStyle=arc`).

### 6c. Labels

1. **Label width** ≈ `30 + 8 × characters of the verb phrase` (pill included), height 24.
2. Put the label on the edge's **longest horizontal segment** (`mxGeometry x` = −0.5 … 0.5 moves it along the
   edge). The label box must stay ≥ 20 px from every node box and from every other label.
3. **Between neighbours** the free gap is 160 px minus 2 × 20 clearance = 120 px, so the phrase is **≤ 10
   characters** ("route", "GET cache", "SQL write"). Longer wording goes in the steps panel.
4. Labels of edges that run side by side (same channel pair, same row gap) are **staggered**: different `x`
   offsets, so no two labels overlap or touch.
5. **A vertical line never runs through a label.** A gap that carries a labelled horizontal edge (for example
   `C2 build` between CodePipeline and CodeBuild) is closed to vertical channels in that row. Send long verticals,
   such as the ops edges from the VPC box, through a gap whose edges in that row are unlabelled or are a long edge
   with its label placed elsewhere (see `O1`/`O2` in `example-flow.drawio.xml`).

### 6e. Port ledger (assign connection points before writing edges)

For every node with more than one edge, list in `plan.md` each side it uses and the edges on it:

| node | side | 0.25 | 0.5 | 0.75 |
|---|---|---|---|---|
| Ingest Worker | right | A1 in (from SQS) | A2 out (→ Textract) | A4 out (→ Aurora) |
| Clinical API | right | 6 out (→ Bedrock) | — | 5 out (→ Aurora) |

How to fill a side:
1. **Pick the side facing the other end**: right if the other node is to the right, left if it is to the left, top if
   it is above and in the same column. More than three edges on a side → move one to the top side.
2. **Order by where each edge goes**: the edge whose other end is highest takes 0.25, the lowest takes 0.75. Edges
   that leave the side and turn **down** in a channel: the one that turns first (nearest channel) takes the
   **lowest** free port. Edges that turn **up**: the one that turns first takes the **highest** port. This keeps
   them from crossing (example: Worker → Textract turns down at x 1620 and takes 0.5, Worker → Aurora turns down
   earlier at x 1230 and takes 0.75).
3. **Straight edges stay straight**: when both ends of a horizontal edge are free to choose, use the same value on
   both (`exitY = entryY`, e.g. SQS left 0.25 → Worker right 0.25).
4. A side used by an incoming and an outgoing edge gives them **different** values, never the same point.
5. Copy each `exitX/exitY/entryX/entryY` from the ledger into the edge style. After writing, read the edges back and
   check that no `(node, side, value)` appears twice.

### 6d. Edge trace (write it down, in `plan.md`)

Before saving, add a table to `outputs/<project>/plan.md` with one row per Flow edge:

| step | source → target | exit port · entry port | points (absolute: exit, waypoints…, entry) | label box | boxes within 20 px |
|---|---|---|---|---|---|

The last column must read **none** on every row. A row that names a node means the layout is wrong. Fix the
**placement** (6a), not just the waypoints, then trace that edge again. Do the same for every Architecture-page edge
that has waypoints.

## 7. Before you save (Flow)

- [ ] Tracks chosen from the system's real services; VPC tracks contiguous; ≤ 5 tracks.
- [ ] Dominant journey named; its track uses its layout pattern (R / E / S / T / D); columns in journey order;
      happy path 4 px, branches 2 px with a condition prefix (`layouts.md` B1–B3).
- [ ] Distinctiveness check written in `plan.md` (`layouts.md` B4): this page would not look the same for another
      system.
- [ ] Every node is in the scope box of its AWS scope **and** inside its track strip.
- [ ] Every edge has a unique step pill and explicit ports; every step has a panel row; panel tokens = edge tokens.
- [ ] Both panels take the taller panel's height (`80 + 40·headers + 40·steps`), tracks balanced between them,
      border 40px below them; rows one line each (hop ≤ 26, what ≤ 56, protocol ≤ 16 chars).
- [ ] `collision-checks.md` C1–C3 tables in `plan.md`, every row ✓.
- [ ] Node table: every node on an exact grid slot, no two in one slot, ≥ 280 apart in a row.
- [ ] Label table: every edge label box on a horizontal segment ≥ w + 60 long, ≥ 12 px from icons, label zones,
      other labels, track title pills and scope titles (cheatsheet "Flow collision checks").
- [ ] Track titles are horizontal pills at the strip's top-left; type sizes as in the cheatsheet (22 / 17 / 16 / 18).
- [ ] Detail checklist (§3) walked for each track: entry, identity, routing, logic, data, async, response, ops.
- [ ] Tracks in the fixed order (ops … request at the bottom).
- [ ] Compact: every grid column and every second track row holds at least one node (drop empty ones and
      recompute the boxes); no track strip with a row of empty space; the legend is 2–3 columns, not one tall block.
- [ ] No bottom ports on icons; bent edges have channel waypoints; no edge crosses an icon or a label.
- [ ] Neighbour rule and fan-out stack applied; no shared ports or shared segments; labels ≤ 10 characters
      between neighbours and clear of every node box and every other label.
- [ ] Port ledger in `plan.md`: no `(node, side, value)` used twice, in or out; down-turning edges ordered so they
      never cross.
- [ ] Edge-trace table written in `plan.md`; every row says "none".
- [ ] External systems use their draw.io logo (`shapes-thirdparty.md`); a source repo starts the CI/CD track (`C1`).
- [ ] Shared legend component lists exactly the tracks used. Title has the context line.
- [ ] Names match the Architecture page (component name on Flow, service in its sub-line).
