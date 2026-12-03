# Flow page design (v2: tracks, numbered steps, steps panel)

The Flow page explains **how the system behaves**: who calls what, in which order, synchronously or not, with
which protocol and credentials. A Flow page that is one row of icons with five arrows is a failure even when it
validates. Every system has a different set of journeys, so every Flow page should look different.

Geometry (grid, slots, channels, panel sizes) lives in `coords-cheatsheet.md`, "Flow page (v2)". This file
holds the design rules and the pattern library. The worked example is `example-flow.drawio.xml`. Read it once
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

- **Columns are scope** (left → right): actors outside the cloud, global services (cloud, outside the region),
  VPC-bound services (inside the VPC box), regional services (inside the region, right of the VPC).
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

A typical web system lands at **10–20 steps**. The validator requires at least 6 numbered steps.

Each steps-panel row has four parts:
- **Hop**: `Source → Target`, using the node names as they appear on the canvas.
- **What happens**: one line (≤ 80 characters, validator-enforced) that says *what* and *why*, e.g. "On a cache miss or write:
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
- **Step pill**: the edge value starts with the pill span (cheatsheet), then `&nbsp;` and a ≤ 3-word verb
  phrase ("route", "GET cache", "OrderPlaced"). No sentences on the canvas.
- **Node labels are two lines**: bold service or component name (≤ 18 characters), then a grey sub-line with
  the role or tech ("ECS Fargate", "writer endpoint", "orders queue + DLQ"). Use component names on the Flow page
  ("Orders API", "Order Worker"); keep the service in the sub-line so the Architecture page names map across.
- External systems (GitHub, Stripe, an on-prem ERP, a SaaS API) are **external cards** (dashed rounded box,
  cheatsheet), never an AWS icon. Place them in the actor column or the external column right of the cloud.

## 6. Routing: ports and channels

Labels sit under icons, so the bottom of an icon is off-limits.

1. **Never exit or enter through the bottom of an icon** (`exitY=1` / `entryY=1` on an icon fails the validator).
   Use left, right or top. The VPC box and the actor/external cards are exempt.
2. **Horizontal edges between nodes in the same row are straight**: equal y-centres, `exitY` = `entryY`.
3. **Vertical travel happens in gap channels**: each 160 px column gap has a near channel and a far channel
   (cheatsheet). Give every bent edge explicit waypoints at channel x-positions and at a node-row y-centre.
4. **Several edges leaving one side** use distinct ports (0.25 / 0.5 / 0.75 / 0.9). The edge that leaves
   lower takes the nearer channel when both turn down, so they never cross; mirror the rule when they turn up.
5. **Request and response between the same pair** run as two parallel lines (ports 0.3 and 0.75) with the
   labels pushed apart (`mxGeometry x="-0.35"` and `x="0.35"`).
6. **Keep a column clear** in any row a vertical channel or edge passes through. **No edge may run through an
   icon or the label under it** (validator: `runs through`). If two edges must cross, move a node first; a
   remaining crossing hops (`jumpStyle=arc`).
7. Edges stay ≥ 30 px from container borders except where they cross them.

## 7. Before you save (Flow)

- [ ] Tracks chosen from the system's real services; VPC tracks contiguous; ≤ 5 tracks.
- [ ] Every node is in the scope box of its AWS scope **and** inside its track strip.
- [ ] Every edge has a unique step pill and explicit ports; every step has a panel row; panel tokens = edge tokens.
- [ ] Panels sized exactly to their rows (`60 + 32·headers + 29·steps`), border 40px below them.
- [ ] Detail checklist (§3) walked for each track: entry, identity, routing, logic, data, async, response, ops.
- [ ] Tracks in the fixed order (ops … request at the bottom).
- [ ] No bottom ports on icons; bent edges have channel waypoints; no edge crosses an icon or a label.
- [ ] Shared legend component lists exactly the tracks used. Title has the context line.
- [ ] Names match the Architecture page (component name on Flow, service in its sub-line).
