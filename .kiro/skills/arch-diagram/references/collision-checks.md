# Collision checks (do them on paper, record them in plan.md)

Overlapping icons, labels sitting on icons and lines running through icons are the most common defects in
generated diagrams. This file is the procedure that finds them and the reference for fixing what
`tools/check_drawio.py` reports (SKILL.md step 9).

- **Checker available** (the normal case): place nodes and route edges with these rules, run the checker, and use
  the sections below to fix each finding. Its output replaces the C1–C3 tables in `plan.md`; still do C4 and C5
  by hand (the checker does not know Flow step numbers or which lane talks to the database).
- **No shell** (the command is refused or the tool is missing): work every step by hand, write each table in
  `plan.md`, and fix the XML before saving. A check is not done until its table is in `plan.md`.

Run order: **C1 nodes → C2 edge paths → C3 labels (Flow) → C4 callouts (Architecture) → C5 known traps.**
After any fix, redo the table for the cells you moved and every edge that touches them.

All coordinates are **absolute** (page) coordinates. For a cell inside containers, add up the `x` / `y` of every
parent (Architecture page); Flow cells are already absolute (`parent="1"`).

---

## C1 · Node grid (Flow page)

One row per node, sorted by track, then row, then x:

```
| node            | track   | row | column | x    | y    | ok |
|-----------------|---------|-----|--------|------|------|----|
| f-alb           | request | 0   | k=2    | 1560 | 1360 | ✓  |
```

- `x` must be a column x from the cheatsheet "Columns" (actor 120, global `380 + 280·i`, grid
  `region_x + 120 + 280·k`), `y` must be `T_i + 80 + 240·r` for its track and row.
- In one track row, consecutive x differ by **≥ 280**. Two nodes on the same (x, y) is an error.
- A node off the grid is the usual cause of overlapping icons: move it to a free slot, never nudge it.

Obstacles used by C2 and C3, for a node at (x, y):

```
icon box     x … x + 120,        y … y + 120
label zone   x − 55 … x + 175,   y + 120 … y + 185      (Flow; Architecture: x − 20 … x + 140)
```

Also obstacles: track title pills (`x 56 … 56 + w`, `T + 16 … T + 52`), scope box titles (`box x … x + 420`,
`box y … y + 40`), card title pills (Architecture), the legend card.

---

## C2 · Edge paths (both pages)

For every edge write its path as a list of points: **exit point → waypoints → entry point**.

```
exit point   = (src_x + exitX · src_w,  src_y + exitY · src_h)
entry point  = (tgt_x + entryX · tgt_w, tgt_y + entryY · tgt_h)
```

```
| edge | exit (side, port) | path points                                     | checks       |
|------|-------------------|-------------------------------------------------|--------------|
| fe-8 | left, 0.75        | (1840,1450) (1790,1450) (1790,1660) (1840,1660)  | ✓ ✓ ✓ ✓ ✓    |
```

Tick five checks per edge:

1. **Straight segments.** Each pair of consecutive points shares x or y. If not, the first waypoint does not line
   up with the port: recompute it from the exit point (a 30 px jog is a wrong waypoint, not a style).
2. **No bottom port on an icon** (`exitY=1` / `entryY=1` on an icon): its label is there. Containers (lanes, VPC
   box, cards) may use their bottom.
3. **One edge per port.** List every (node, side, port) in a port ledger; each appears once. Two edges into the
   same card or icon need different `entryX` / `entryY`.
4. **No segment through an obstacle.** For each segment, check every icon box and label zone except the edge's own
   source and target:
   - horizontal segment at y from x1 to x2 hits a box when `y` is inside the box's y-range **and** the x-ranges
     overlap;
   - vertical segment at x from y1 to y2 hits a box when `x` is inside the box's x-range **and** the y-ranges
     overlap.
   Also: a channel never runs **on** a border (a card top, a subnet edge): keep ≥ 30 px from it.
5. **No shared segment.** Two horizontal segments on the same y (or vertical on the same x) whose ranges overlap
   are one line on screen. Give the second edge its own channel 30 px away.

Crossings are allowed only where no re-route exists; they hop (`jumpStyle=arc`). Prefer moving a node or swapping
two lanes over a crossing.

---

## C3 · Edge labels (Flow page)

draw.io puts a label at the **middle of the whole path**; `mxGeometry x` (−1 … 1) moves it along the path.

```
L          = sum of segment lengths                         (|dx| + |dy| per segment)
position   = (gx + 1) / 2 · L                               (gx = mxGeometry x, 0 when absent)
           walk the segments from the exit point, subtracting each length, until position falls inside one
label box  w = 48 + 10 · (characters of the phrase after the pill), h = 32, centred on that point
           pill only (no phrase): w = 48
```

```
| edge | phrase | w   | gx   | segment          | box (x1,y1 → x2,y2)        | ok |
|------|--------|-----|------|------------------|----------------------------|----|
| fe-6 | route  | 98  | 0    | (1680,1390)→(1840,1390) | 1711,1374 → 1809,1406 | ✓  |
```

A label is **ok** when:

- the box lies inside **one** segment (never across a bend; vertical segments are fine);
- the box is **≥ 12 px** from every icon box, label zone, other label box, track title pill and scope title.

If it fails, in this order:

1. **Move it:** try `gx` = 0.1, −0.1, 0.2, −0.2 … 0.9, −0.9 and take the first that is ok.
2. **Shorten the phrase.** Between two neighbouring columns the gap is 160 px, so the phrase there is
   **≤ 8 characters** (`cache`, `push`, `poll`, `decrypt`).
3. **Pill only.** A channel beside icons fits no phrase; the steps panel row carries the meaning.

---

## C4 · Callouts and workload edges (Architecture page)

```
| callout | edge          | token | centre      | box (36×36)        | ok |
```

- Centre on the edge's longest segment, 40 px from its start (`layouts.md` A4). The box is ≥ 20 px from icons,
  label zones, borders, other callouts and the edge's own tag pill; move the tag pill (`mxGeometry x`) if needed.
- The token is the Flow step of the same hop. Check it against the Flow steps panel: a callout whose step is not
  on the Flow page is removed.
- Workload channels: `y_k = vpc_abs_bottom + 40·k`, and the workload row top is `vpc_abs_bottom + 40·(e + 1)`.
  The last channel is 40 px above the cards, never on the card top.

---

## C5 · Known traps (seen in real outputs)

| Trap | Fix |
|---|---|
| Two lanes side by side; one lane's edge to the database crosses the other lane's task icons | run the edge across an AZ gap (`exitY = entryY` at the gap), never on an icon row (`architecture-v2.md` §8) |
| Replication lines between AZ copies of a store run through the icon next to them | draw the store as a data lane (`layouts.md` A6): no replication edges |
| A line runs through a tier heading, a lane or card pill, or an AZ label | move the port or channel (ECR pull: enter the lane top at 0.889, right of a short pill; two-word tier headings; AZ labels start below the request row) |
| Two compute lanes and two data lanes; the far lanes' edges cross the near lanes' icons | the routed-to compute lane sits next to the ALB; data edges use the AZ gaps (nearer data lane gap 1, farther gap 2) |
| Two lanes pull from ECR along the same line in the band gap | each lane gets its own channel (30 px apart, move the VPC down if the gap is too small) and its own entry point; the farther lane takes the higher channel and the entry further right |
| An edge leaves an icon's bottom to reach the node under it | leave from a side, run in the gap channel, enter the target's side or top |
| Two edges leave the same side of a node at 0.5 | port ledger: 0.25 / 0.5 / 0.75, ordered so the edges do not cross |
| Waypoint y differs from the port y (a jog at the start of the line) | the first waypoint repeats the exit point's x or y exactly |
| A label sits on a 160 px gap with a long phrase | ≤ 8 characters or pill only |
| A callout whose step number is not on the Flow page | remove it, or add the step to the Flow page |
| A drop from a lane bottom starts under a task's label | pick an `exitX` outside the task icon's x-range |
| Request-track edges in their own data / AI colour | on the Flow page colour = track colour |

---

## Worked example (one edge, all checks)

`fe-8`: Clinical API (1840, 1360, 120×120) → Aurora (1840, 1600), branch, `exitX=0 exitY=0.75`,
`entryX=0 entryY=0.5`, waypoints (1790,1450) (1790,1660).

- **C2.** Exit (1840, 1450), entry (1840, 1660). Path: (1840,1450) → (1790,1450) → (1790,1660) → (1840,1660):
  every pair shares x or y ✓. No bottom port ✓. Ledger: API left 0.75 and Aurora left 0.5 are unused elsewhere ✓.
  Segments vs obstacles: x = 1790 runs between ElastiCache (1560 … 1680) and Aurora (1840 …) ✓; the horizontals
  at 1450 and 1660 only touch the source and target ✓. No other line on x = 1790 ✓.
- **C3.** L = 50 + 210 + 50 = 310. Phrase `miss: SQL` (9 chars) needs w = 138; the vertical at x = 1790 is
  50 px from Aurora (1840), so a centred box there must be ≤ 2 · (50 − 12) = 76 wide; the 50 px horizontals are
  too short. Pill only
  (w = 48): try gx = 0.125 → position 174 → 124 px down the vertical → centre (1790, 1574), box 1766 … 1814 ✓
  (≥ 12 px from 1680 and 1840, clear of the label zones above 1545 and below 1720).
