#!/usr/bin/env python3
"""Invariant checker for house-style draw.io architecture files.

Usage: python3 .kiro/scripts/validate-drawio.py <file.drawio.xml>
Exit 0 = PASS, 1 = failures found.
"""
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote

SHAPES_MD = Path(__file__).resolve().parents[1] / "skills/arch-diagram/references/shapes-aws.md"

# ─────────────────────────────────────────────────────────────────────────────
# VALIDATOR THRESHOLDS  (change here, not scattered through the functions)
# ─────────────────────────────────────────────────────────────────────────────
MAX_EDGES = 15                      # check_edge_density: warn above this total
MAX_EDGE_LABEL_CHARS = 30           # check_edge_labels: warn above this length
ICON_MIN_GAP_PX = 20                # check_icon_overlaps: minimum gap between icons
ROW_CENTRE_TOLERANCE_PX = 1.5       # check_container_wrap: row-centre deviation limit
MIN_FLOW_STEPS = 6                  # check_flow_detail: a Flow page with edges needs at least this many numbered steps
MAX_STEP_TEXT = 80                  # check_flow_layout: "what happens" column, one line in a steps panel
PANEL_SLACK_PX = 80                 # check_flow_layout: allowed empty space in a steps panel / below it
EDGE_PALETTE = {"#2563EB", "#7C3AED", "#DB2777", "#EA580C", "#C925D1", "#0D9488", "#475569"}
TRACK_ORDER = ("ops", "delivery", "pipeline", "ai", "async", "request")
FLOW_PAGE_RE = re.compile(r"^Flow(\s+[-–]\s+\S.*)?$")   # "Flow" or an extra journey page "Flow – <name>"
EDGE_STRAIGHT_TOLERANCE_PX = 2.0    # check_straight_edges: maximum jog before warning
MIN_LOGO_BLOB_LEN = 100             # check_canvas_and_frame: truncated blob detection

# Compute stencil substrings that must always be children of a lane
TASK_STENCILS = (
    "mxgraph.aws4.fargate",
    "mxgraph.aws4.ec2",
    "mxgraph.aws4.eks",
    "mxgraph.aws4.ecs",
)


def load_valid_stencils():
    """Collect stencil names from the shapes-aws.md 'stencil' column."""
    stencils = set()
    for line in SHAPES_MD.read_text(encoding="utf-8").splitlines():
        for m in re.findall(r"mxgraph\.aws4\.(\w+)", line):
            stencils.add(m)
    return stencils


# ─────────────────────────────────────────────────────────────────────────────
# HELPER: decode mxGraphModel from diagram element
# ─────────────────────────────────────────────────────────────────────────────

def get_graph_model(diagram):
    """Extract mxGraphModel from diagram, handling both compressed and uncompressed formats."""
    # Try uncompressed first (direct child)
    model = diagram.find("mxGraphModel")
    if model is not None:
        return model

    # Try compressed (base64+deflate in text content)
    text = diagram.text
    if text and text.strip():
        import base64
        import zlib
        try:
            decoded = base64.b64decode(text.strip())
            decompressed = zlib.decompress(decoded, -zlib.MAX_WBITS)
            xml_str = unquote(decompressed.decode('utf-8'))
            return ET.fromstring(xml_str)
        except Exception:
            pass
    return None


# ─────────────────────────────────────────────────────────────────────────────
# CHECK FUNCTIONS
# ─────────────────────────────────────────────────────────────────────────────

CATEGORY_COLOURS = {
    '#ED7100': ['ec2', 'ecs', 'eks', 'fargate', 'ecr', 'lambda', 'app_runner'],
    '#C925D1': ['rds', 'aurora', 'elasticache', 'dynamodb', 'documentdb', 'docdb'],
    '#8C4FFF': ['alb', 'nlb', 'nat_gateway', 'internet_gateway', 'cloudfront', 'route_53'],
    '#DD344C': ['waf', 'key_management_service', 'identity_and_access_management',
                'acm', 'certificate_manager_3', 'secrets_manager', 'guardduty'],
    '#7AA116': ['s3', 'efs', 'backup'],
    '#E7157B': ['cloudwatch_2', 'cloudtrail', 'managed_streaming_for_kafka', 'sns', 'sqs'],
    '#01A88D': ['bedrock', 'sagemaker', 'transcribe', 'comprehend'],
}


def _is_legend(c):
    """Legend parts (card, heading, line samples, texts) are decoration, not architecture."""
    return (c.get('id') or '').startswith(('legend', 'f-legend'))


def check_canvas_and_frame(model, issues, page_name="Architecture"):
    """Checklist A: Canvas and frame."""
    if model is None:
        issues.append(f"[{page_name}] Could not parse mxGraphModel")
        return

    cells = list(model.iter('mxCell'))
    if len(cells) == 0:
        issues.append(f"[{page_name}] Page has zero mxCell elements — empty or incorrectly parsed")
        return

    # Check border cell
    border = next((c for c in cells if c.get('id', '') == 'border' or c.get('id', '') == 'f-border' or
                   ('strokeWidth=3' in c.get('style', '') and 'fillColor=none' in c.get('style', '') and
                    c.get('parent') == '1' and 'container' not in c.get('style', ''))), None)
    if border is not None:
        style = border.get('style', '')
        if 'strokeColor=#0066CC' in style:
            issues.append(f"[{page_name}] Border cell uses strokeColor=#0066CC (template chrome); use strokeColor=#000000")
        if 'fillColor=default' in style:
            issues.append(f"[{page_name}] Border cell uses fillColor=default; use fillColor=#FFFFFF")
        elif 'fillcolor=#ffffff' not in style.lower():
            issues.append(f"[{page_name}] Border cell must be filled white (fillColor=#FFFFFF)")
        first_id = next((c.get('id') for c in cells if c.get('id') not in ('0', '1')), None)
        if first_id != border.get('id'):
            issues.append(f"[{page_name}] Border cell must be the first cell on the page (z-order), "
                          f"found '{first_id}' before it - it would hide content")
    for tc in [c for c in cells if c.get('id') in ('title', 'f-title')]:
        want = 'Flow Diagram' if tc.get('id') == 'f-title' else 'Architecture Diagram'
        if want not in tc.get('value', ''):
            issues.append(f"[{page_name}] title '{tc.get('id')}' must read '<Project> {want}'")

    # Check logo blob is not a truncated placeholder
    for cell in cells:
        style = cell.get('style', '')
        cid = cell.get('id', '').lower()
        if 'shape=image' in style and ('brand' in cid or 'logo' in cid):
            m = re.search(r'image=data:image/png,([^;]+)', style)
            if m:
                blob = m.group(1)
                if len(blob) < MIN_LOGO_BLOB_LEN:
                    issues.append(f"[{page_name}] Logo cell '{cell.get('id')}' has a truncated base64 blob "
                                  f"(len={len(blob)}) — copy from skeleton-3az.drawio.xml")
            if 'strokeColor=none' not in style:
                issues.append(f"[{page_name}] Logo cell '{cell.get('id')}' missing strokeColor=none "
                              f"(will render with underline border)")


def check_icon_colours(model, issues, page_name="Architecture"):
    """Checklist B: Category colour consistency."""
    if model is None:
        return
    for cell in model.iter('mxCell'):
        style = cell.get('style', '')
        if 'resourceIcon' not in style:
            continue
        m_res = re.search(r'resIcon=mxgraph\.aws4\.(\S+?)(?:;|")', style)
        m_fill = re.search(r'fillColor=(#[0-9A-Fa-f]{6})', style)
        if not m_res or not m_fill:
            continue
        stencil = m_res.group(1)
        fill = m_fill.group(1).upper()
        expected_fills = [cat_fill for cat_fill, stencils in CATEGORY_COLOURS.items()
                          if any(s in stencil for s in stencils)]
        if expected_fills and fill not in [f.upper() for f in expected_fills]:
            issues.append(f"[{page_name}] Icon '{cell.get('id')}' stencil '{stencil}' has fill {fill}; "
                          f"expected {expected_fills[0]}")


def check_edge_density(model, issues, page_name="Architecture"):
    """Checklist F30: Edge density — warn if > 12 edges on architecture page."""
    if model is None:
        return
    edges = [c for c in model.iter('mxCell') if c.get('edge') == '1' and not _is_legend(c)]
    solid = [e for e in edges if 'dashed=1' not in e.get('style', '')]
    if len(edges) > MAX_EDGES:
        issues.append(f"[{page_name}] High edge count: {len(edges)} edges ({len(solid)} solid, "
                      f"{len(edges)-len(solid)} dashed). Consider removing decorative edges.")


def check_edge_labels(model, issues, page_name="Architecture"):
    """Checklist F31: Edge labels — warn on very long labels."""
    if model is None:
        return
    for cell in model.iter('mxCell'):
        if cell.get('edge') != '1' or _is_legend(cell):
            continue
        val = cell.get('value', '')
        # Strip HTML
        text = re.sub(r'<[^>]+>', '', val).strip()
        if len(text) > MAX_EDGE_LABEL_CHARS:
            issues.append(f"[{page_name}] Edge '{cell.get('id')}' label is long ({len(text)} chars): "
                          f"'{text[:40]}…' — keep ≤4 words")


def check_alb_connects_to_lane(model, issues, page_name="Architecture"):
    """Checklist F24: ALB must connect to the cluster lane, not to individual tasks."""
    if model is None:
        return
    cells = {c.get('id'): c for c in model.iter('mxCell')}
    for cell in model.iter('mxCell'):
        if cell.get('edge') != '1':
            continue
        src = cell.get('source', '')
        tgt = cell.get('target', '')
        src_cell = cells.get(src)
        tgt_cell = cells.get(tgt)
        if src_cell is not None and 'application_load_balancer' in src_cell.get('style', ''):
            if tgt_cell is not None:
                tgt_style = tgt_cell.get('style', '')
                if any(s in tgt_style for s in ['fargate', 'mxgraph.aws4.ec2', 'mxgraph.aws4.ecs']):
                    issues.append(f"[{page_name}] Edge '{cell.get('id')}': ALB connects directly to task/instance "
                                  f"'{tgt}'. ALB should connect to the cluster lane border.")


def check_no_invented_vpc(model, issues, page_name="Architecture"):
    """Scenario B: Lambda+S3 diagrams must not invent a VPC.

    This is a heuristic: Lambda alone does not require a VPC. But a VPC IS
    legitimately in scope when the diagram contains VPC-bound resources
    (NAT Gateway, IGW, VPC endpoints) or a VPC-attached Lambda (a Lambda icon
    whose parent chain is an AZ/subnet). Those cases are NOT invented VPCs, so
    the check must not flag them — otherwise it produces a false positive for
    serverless-in-VPC architectures (e.g. a NAT Gateway + VPC-attached Lambda
    pipeline from a cost estimate).
    """
    if model is None:
        return
    cells = list(model.iter('mxCell'))
    has_lambda = any('mxgraph.aws4.lambda' in c.get('style', '') for c in cells)
    has_rds = any('mxgraph.aws4.rds' in c.get('style', '') or
                  'mxgraph.aws4.aurora' in c.get('style', '') for c in cells)
    has_vpc = any('group_vpc' in c.get('style', '') for c in cells)
    has_ecs = any('mxgraph.aws4.ecs' in c.get('style', '') or
                  'mxgraph.aws4.fargate' in c.get('style', '') for c in cells)

    # VPC-bound resources that PROVE the VPC is required (not invented).
    vpc_bound_stencils = (
        'mxgraph.aws4.nat_gateway',
        'mxgraph.aws4.internet_gateway',
        'mxgraph.aws4.endpoints',
        'mxgraph.aws4.vpc_privatelink',
        'mxgraph.aws4.application_load_balancer',
        'mxgraph.aws4.network_load_balancer',
    )
    has_vpc_bound = any(
        any(s in c.get('style', '') for s in vpc_bound_stencils) for c in cells
    )

    # VPC-attached Lambda: a Lambda icon parented into an AZ/subnet container.
    subnet_ids = {
        c.get('id') for c in cells
        if 'group_security_group' in c.get('style', '')
        or 'group_availability_zone' in c.get('style', '')
    }
    lambda_in_subnet = any(
        'mxgraph.aws4.lambda' in c.get('style', '') and c.get('parent') in subnet_ids
        for c in cells
    )

    # Only flag if ONLY Lambda (no ECS/RDS which require VPC) AND there is no
    # evidence the VPC is genuinely in scope.
    if (has_lambda and not has_rds and not has_ecs and has_vpc
            and not has_vpc_bound and not lambda_in_subnet):
        issues.append(
            f"[{page_name}] Scenario B (scenario-b): diagram has Lambda+S3 but also contains a VPC container "
            "with no VPC-bound resources (no NAT/IGW/endpoints, Lambda not in a subnet). "
            "Lambda does not require a VPC unless explicitly specified."
        )


def check_az_count_consistency(model, issues, page_name="Architecture"):
    """Verify AZ containers match across all resource rows."""
    if model is None:
        return
    cells = list(model.iter('mxCell'))
    az_cells = [c for c in cells if 'group_availability_zone' in c.get('style', '')]
    az_count = len(az_cells)

    if az_count == 0:
        return  # No AZ containers (e.g. Lambda+S3 diagram)

    if az_count not in (1, 2, 3):
        issues.append(
            f"[{page_name}] Unusual AZ count: {az_count}. Verify this matches the user's requested topology."
        )

    # Check all AZs have the same width (columns must align)
    widths = set()
    for az in az_cells:
        geo = az.find('mxGeometry')
        if geo is not None and geo.get('width'):
            widths.add(geo.get('width'))
    if len(widths) > 1:
        issues.append(f"[{page_name}] AZ containers have inconsistent widths {widths} — columns will not align.")


def check_flow_page(model, issues, page_name="Flow"):
    """Check flow page specific rules."""
    if model is None:
        issues.append(f"[{page_name}] Could not parse mxGraphModel")
        return

    cells = list(model.iter('mxCell'))
    if len(cells) == 0:
        issues.append(f"[{page_name}] Page has zero mxCell elements — empty or incorrectly parsed")
        return

    # Title block must carry the metadata fields (same as the Architecture page)
    title_cells = [c for c in cells
                   if c.get('id', '').endswith('title') or c.get('id', '') == 'f-title']
    for tc in title_cells:
        val = tc.get('value', '')
        for field in ['Version', 'Date', 'Creator', 'Reviewer']:
            if field not in val:
                issues.append(f"[{page_name}] title block '{tc.get('id')}' missing '{field}' metadata")

    # Check brand/logo cell has strokeColor=none
    brand_cells = [c for c in cells if 'brand' in c.get('id', '')]
    for bc in brand_cells:
        style = bc.get('style', '')
        if 'shape=image' in style and 'strokeColor=none' not in style:
            issues.append(f"[{page_name}] Logo cell '{bc.get('id')}' missing strokeColor=none (will show underline)")

    # FLAT layout: f-cloud / f-region / f-vpc are REQUIRED decorative scope boxes (container=0), absolute
    # coordinates, parent '1'; every node is parent '1' too. Nodes are checked against the boxes by position
    # (see check_scope_boxes), so editing in draw.io can never re-parent or drift them.
    by_id = {c.get('id'): c for c in cells}

    boxes = {}
    for cid in ('f-cloud', 'f-region', 'f-vpc'):
        c = by_id.get(cid)
        if c is None:
            issues.append(f"[{page_name}] missing scope box '{cid}'")
            continue
        if 'container=1' in (c.get('style') or ''):
            issues.append(f"[{page_name}] scope box '{cid}' must be decorative (container=0), not a parent")
        if c.get('parent') != '1':
            issues.append(f"[{page_name}] scope box '{cid}' must have parent '1' (flat layout)")
        boxes[cid] = _geo(c)

    def _inside(i, o):
        return i and o and i['x'] >= o['x'] and i['y'] >= o['y'] \
            and i['x'] + i['width'] <= o['x'] + o['width'] and i['y'] + i['height'] <= o['y'] + o['height']
    if all(boxes.get(k) for k in boxes) and len(boxes) == 3:
        if not _inside(boxes['f-region'], boxes['f-cloud']):
            issues.append(f"[{page_name}] 'f-region' is not inside 'f-cloud'")
        if not _inside(boxes['f-vpc'], boxes['f-region']):
            issues.append(f"[{page_name}] 'f-vpc' is not inside 'f-region'")
    t = _geo(by_id['f-title']) if 'f-title' in by_id else None
    if t and boxes.get('f-cloud') and t['y'] + t['height'] > boxes['f-cloud']['y']:
        issues.append(f"[{page_name}] title block overlaps 'f-cloud'")
    for c in cells:
        if c.get('vertex') == '1' and c.get('parent') not in ('1', None) and c.get('id') != 'f-border':
            issues.append(f"[{page_name}] '{c.get('id')}' has parent '{c.get('parent')}': the Flow page is flat, "
                          f"every node must be parent '1' with absolute coordinates")


STEP_PILL_RE = re.compile(r"<span[^>]*background:[^>]*>\s*([A-Z]?\d{1,2})\s*</span>")


def check_flow_detail(model, issues, page_name="Flow"):
    """Flow v2 (tracks + numbered steps + steps panel). Enforces that the flow is explained, not just drawn:
    track strips behind the nodes, every node inside a track, a legend, a steps panel whose step tokens match
    the numbered edges one-to-one, and at least MIN_FLOW_STEPS steps. Bottom ports, z-order and edges running
    through icons are checked by check_bottom_ports, check_z_order and check_edge_collisions."""
    if model is None:
        return
    cells = list(model.iter('mxCell'))
    by_id = {c.get('id'): c for c in cells}
    order = {c.get('id'): i for i, c in enumerate(cells)}
    icons = [c for c in cells if 'shape=mxgraph.aws4.resourceIcon' in (c.get('style') or '')]
    tracks = [c for c in cells if (c.get('id') or '').startswith('f-track-')]
    panels = [c for c in cells if (c.get('id') or '').startswith('f-steps')]
    edges = [c for c in cells if c.get('edge') == '1' and not _is_legend(c)]

    if not tracks:
        issues.append(f"[{page_name}] no track strips ('f-track-<name>'): the Flow page is organised in tracks "
                      f"(request, async, pipeline, ai, delivery, ops)")
    if 'f-legend' not in by_id:
        issues.append(f"[{page_name}] missing legend cell 'f-legend'")
    if not panels:
        issues.append(f"[{page_name}] missing steps panel ('f-steps-1'): every numbered step needs a written description")

    # z-order: strips sit behind scope boxes and nodes
    front = [order[c.get('id')] for c in icons] + [order[b] for b in ('f-cloud', 'f-region', 'f-vpc') if b in order]
    for t in tracks:
        if front and order[t.get('id')] > min(front):
            issues.append(f"[{page_name}] track strip '{t.get('id')}' must come before the scope boxes and nodes "
                          f"(it would hide them)")

    # every icon sits in a track strip (by centre)
    tb = [g for g in (_geo(t) for t in tracks) if g]
    if tb:
        for c in icons:
            g = _geo(c)
            if not g:
                continue
            cx, cy = g['x'] + g['width'] / 2, g['y'] + g['height'] / 2
            if not any(t['x'] <= cx <= t['x'] + t['width'] and t['y'] <= cy <= t['y'] + t['height'] for t in tb):
                issues.append(f"[{page_name}] node '{c.get('id')}' is not inside any track strip")

    # step tokens: edges <-> panel, one-to-one
    edge_tokens = {}
    for e in edges:
        for tok in STEP_PILL_RE.findall(e.get('value') or ''):
            if tok in edge_tokens:
                issues.append(f"[{page_name}] step '{tok}' is used on two edges ('{edge_tokens[tok]}' and '{e.get('id')}')")
            edge_tokens[tok] = e.get('id')
    panel_tokens = set()
    for p in panels:
        panel_tokens.update(STEP_PILL_RE.findall(p.get('value') or ''))
    if edges and not edge_tokens:
        issues.append(f"[{page_name}] no numbered steps on the edges: label each step with a step pill (1, 2, A1, C1 ...)")
    elif edges and len(edge_tokens) < MIN_FLOW_STEPS:
        issues.append(f"[{page_name}] only {len(edge_tokens)} numbered steps: a detailed flow has at least "
                      f"{MIN_FLOW_STEPS} (DNS, edge, routing, data access, async, response, ops)")
    for tok in sorted(set(edge_tokens) - panel_tokens):
        issues.append(f"[{page_name}] step '{tok}' (edge '{edge_tokens[tok]}') is missing from the steps panel")
    for tok in sorted(panel_tokens - set(edge_tokens)):
        issues.append(f"[{page_name}] steps panel lists '{tok}' but no edge carries that step")


def check_bottom_ports(model, issues, page_name="Flow"):
    """Labels sit under icons, so no edge may leave or enter an icon through its bottom (exitY=1 / entryY=1).
    Use a side or top port and a channel; to reach a service inside a card, end on the card border instead.
    Badges (<= 60px) are exempt."""
    if model is None:
        return
    cells = {c.get('id'): c for c in model.iter('mxCell')}
    icon_ids = {cid for cid, c in cells.items() if 'shape=mxgraph.aws4.resourceIcon' in (c.get('style') or '')
                and _geo(c) and _geo(c)['width'] > 60}

    def port(style, k):
        m = re.search(r"(?:^|;)" + k + r"=([0-9.]+)", style)
        return float(m.group(1)) if m else None
    for e in cells.values():
        if e.get('edge') != '1' or _is_legend(e):
            continue
        st = e.get('style') or ''
        if e.get('source') in icon_ids and port(st, 'exitY') == 1:
            issues.append(f"[{page_name}] edge '{e.get('id')}' leaves '{e.get('source')}' through its bottom (exitY=1), "
                          f"crossing the label: exit left/right/top and use a gap channel")
        if e.get('target') in icon_ids and port(st, 'entryY') == 1:
            issues.append(f"[{page_name}] edge '{e.get('id')}' enters '{e.get('target')}' through its bottom (entryY=1), "
                          f"crossing the label: enter left/right/top, use a gap channel, or end on the card border")


def check_page_name_consistency(diagrams, issues):
    """Checklist I37: Service names should be consistent across pages.

    TODO: This check is intentionally disabled (design conflict).
    Rule #15 says task icons should use task-type labels ("Fargate Task"/"EC2 Node").
    Rule #37 says service labels should be identical on both pages.
    These conflict: Architecture has task icons inside lanes with task-type labels,
    but Flow has the cluster as a single icon (e.g. "ECS Fargate").
    Re-enable once the labelling convention is resolved.
    """


def check_icon_overlaps(model, issues, page_name="Architecture"):
    """Check for overlapping icons based on absolute coordinates."""
    if model is None:
        return

    # Build parent hierarchy to compute absolute coords
    cells = {c.get('id'): c for c in model.iter('mxCell')}

    # Collect icons with their absolute bounding boxes
    # EXCLUDE badges (45x45) — they intentionally overlap lane borders
    icons = []
    for cell in model.iter('mxCell'):
        style = cell.get('style', '')
        if 'resourceIcon' not in style:
            continue

        cell_id = cell.get('id', '')
        geo = cell.find('mxGeometry')
        if geo is None:
            continue

        w = float(geo.get('width', 120))
        h = float(geo.get('height', 120))

        # Skip badges (45x45 icons that sit on lane borders)
        is_badge = (w <= 50 and h <= 50) or 'badge' in cell_id.lower()
        if is_badge:
            continue

        abs_x, abs_y = _abs_xy(cells, cell)

        icons.append({
            'id': cell_id,
            'x': abs_x,
            'y': abs_y,
            'w': w,
            'h': h,
            'right': abs_x + w,
            'bottom': abs_y + h
        })

    # Check for overlaps (any two icons)
    min_gap = ICON_MIN_GAP_PX  # Minimum gap between icons
    for i, icon1 in enumerate(icons):
        for icon2 in icons[i+1:]:
            # Check if bounding boxes overlap (with minimum gap)
            x_overlap = not (icon1['right'] + min_gap <= icon2['x'] or
                            icon2['right'] + min_gap <= icon1['x'])
            y_overlap = not (icon1['bottom'] + min_gap <= icon2['y'] or
                            icon2['bottom'] + min_gap <= icon1['y'])

            if x_overlap and y_overlap:
                issues.append(
                    f"[{page_name}] Icon overlap: '{icon1['id']}' (x={icon1['x']:.0f}) and "
                    f"'{icon2['id']}' (x={icon2['x']:.0f}) are too close or overlapping"
                )


def check_multiaz_db_placement(model, issues, page_name="Architecture"):
    """Check that Multi-AZ databases are placed across different AZs."""
    if model is None:
        return

    cells = {c.get('id'): c for c in model.iter('mxCell')}

    # Find all RDS/Aurora icons
    db_icons = []
    for cell in model.iter('mxCell'):
        style = cell.get('style', '')
        cell_id = cell.get('id', '')
        value = cell.get('value', '').lower()

        if any(s in style for s in ['mxgraph.aws4.rds', 'mxgraph.aws4.aurora']):
            parent = cell.get('parent', '')
            db_icons.append({
                'id': cell_id,
                'parent': parent,
                'value': value,
                'is_multiaz': 'multi-az' in value or 'multiaz' in value,
                'is_writer': 'writer' in value or 'primary' in value,
                'is_standby': 'standby' in value,
                'is_replica': 'replica' in value or 'reader' in value
            })

    if len(db_icons) < 2:
        return  # Single DB or no DBs, skip check

    # Check if any are marked as Multi-AZ
    has_multiaz = any(db['is_multiaz'] or db['is_standby'] for db in db_icons)
    if not has_multiaz:
        return  # Not a Multi-AZ setup, skip

    # Get parents of all DB icons
    parents = set(db['parent'] for db in db_icons)

    # For Multi-AZ, we expect DBs in different parent containers (different AZs)
    if len(parents) == 1:
        parent_id = list(parents)[0]
        parent_cell = cells.get(parent_id)
        parent_value = parent_cell.get('value', '') if parent_cell is not None else ''

        # Check if parent is an AZ-specific container (db1, db2, db3, etc.)
        if 'db' in parent_id.lower() or 'subnet' in parent_id.lower():
            issues.append(
                f"[{page_name}] Multi-AZ database placement issue: all DB icons ({[d['id'] for d in db_icons]}) "
                f"are in the same container '{parent_id}'. For Multi-AZ, Writer and Standby should be in "
                f"different AZ db-subnets (e.g., db1 and db2)."
            )


def check_waf_placement(model, issues, page_name="Architecture"):
    """WAF follows what it protects: CloudFront web ACL -> global band (parent cloud); ALB web ACL ->
    regional row (parent region). Never root / inside the VPC. No WAF edges on the Architecture page."""
    if model is None:
        return
    cells = {c.get('id'): c for c in model.iter('mxCell')}
    for w in [c for c in cells.values() if 'mxgraph.aws4.waf' in (c.get('style') or '').lower()]:
        par = w.get('parent') or ''
        card_parent = (cells.get(par).get('parent') if par.startswith(('svc-', 'glb-')) and cells.get(par) is not None
                       else None)
        if par not in ('cloud', 'region') and card_parent not in ('cloud', 'region'):
            issues.append(f"[{page_name}] WAF '{w.get('id')}' has parent '{w.get('parent')}'. Use parent='cloud' "
                          f"(global band, fronting CloudFront) or parent='region' (regional row, fronting an ALB); "
                          f"never root or inside the VPC.")
        for e in cells.values():
            if e.get('edge') == '1' and w.get('id') in (e.get('source'), e.get('target')):
                issues.append(f"[{page_name}] edge '{e.get('id')}' touches WAF '{w.get('id')}': WAF associations "
                              f"are drawn on the Flow page only")


def check_icon_dimensions_and_stencils(model, valid_stencils, issues, page_name):
    """Check icon sizes (120x120) and stencil validity."""
    if model is None:
        return

    for c in model.iter('mxCell'):
        style = c.get("style") or ""
        if "shape=mxgraph.aws4.resourceIcon" not in style:
            continue
        cid = c.get("id") or ""
        geo = c.find("mxGeometry")
        w = geo.get("width") if geo is not None else None
        h = geo.get("height") if geo is not None else None

        # Badge exceptions: 45x45 for cluster badges
        is_badge = (cid.endswith("badge") or "clusterlogo" in cid or
                    "clusterbadge" in cid or cid.endswith("logo"))

        if not is_badge and (w, h) != ("120", "120"):
            issues.append(f"[{page_name}] Icon '{cid}' is {w}x{h}, expected 120x120")

        m = re.search(r"resIcon=mxgraph\.aws4\.(\w+)", style)
        if m and m.group(1) not in valid_stencils:
            issues.append(f"[{page_name}] Icon '{cid}' uses unknown resIcon '{m.group(1)}'")


def check_unique_ids_and_parents(model, issues, page_name):
    """Check for duplicate IDs and dangling parent references."""
    if model is None:
        return

    cells = list(model.iter('mxCell'))
    ids = [c.get("id") for c in cells if c.get("id") is not None]

    # Unique cell IDs within the page
    dupes = {i for i in ids if ids.count(i) > 1}
    if dupes:
        issues.append(f"[{page_name}] Duplicate cell IDs: {sorted(dupes)}")

    # Parent references point to existing IDs on the same page
    idset = set(ids)
    for c in cells:
        p = c.get("parent")
        if p is not None and p not in idset:
            issues.append(f"[{page_name}] Cell '{c.get('id')}' has dangling parent '{p}'")


def _abs_xy(cells, c, _visited=None):
    x = y = 0.0
    if _visited is None:
        _visited = set()
    while c is not None and c.get("id") not in ("0", "1"):
        cid = c.get("id")
        if cid in _visited:
            break
        _visited.add(cid)
        g = c.find("mxGeometry")
        if g is not None:
            x += float(g.get("x") or 0)
            y += float(g.get("y") or 0)
        c = cells.get(c.get("parent"))
    return x, y


def _geo(c):
    g = c.find("mxGeometry")
    return None if g is None else {k: float(g.get(k) or 0) for k in ("x", "y", "width", "height")}


def check_container_wrap(model, issues, page_name="Architecture"):
    """WRAP RULE: containers always wrap their content with fixed insets, and rows stay centred.
    az_w = content_right + 40; vpc_w = az_x + az_w + 65; region_w = vpc_x + vpc_w + 85;
    cloud_w = region_x + region_w + 85; border_w = cloud_x + cloud_w + 113 (insets 520/85/247 fixed)."""
    cells = {c.get("id"): c for c in model.iter("mxCell")}
    need = ("cloud", "region", "vpc", "az1")
    if any(n not in cells for n in need):
        return
    g = {n: _geo(cells[n]) for n in need}
    azs = [c for c in cells.values() if (c.get("id") or "").startswith("az") and _geo(c)
           and "group_availability_zone" in (c.get("style") or "")]
    right = 0.0
    for c in cells.values():
        par = cells.get(c.get("parent"))
        if par is not None and par in azs and _geo(c) and (c.get("id") or "").startswith(("fw", "pub", "app", "db")):
            right = max(right, _geo(c)["x"] + _geo(c)["width"])
    if right == 0:
        return

    def expect(label, got, want):
        if abs(got - want) > 1:
            issues.append(f"[{page_name}] {label} is {got:.0f}, wrap rule says {want:.0f}")
    for fixed, cid, val in (("AZ x-inset", "az1", 520), ("VPC x-inset", "vpc", 85), ("Region x-inset", "region", 247)):
        expect(fixed, g[cid]["x"], val)
    for az in azs:
        expect(f"{az.get('id')} width (content_right {right:.0f} + 40)", _geo(az)["width"], right + 40)
    expect("vpc width (az_x + az_w + 65)", g["vpc"]["width"], g["az1"]["x"] + g["az1"]["width"] + 65)
    expect("region width (vpc_x + vpc_w + 85)", g["region"]["width"], g["vpc"]["x"] + g["vpc"]["width"] + 85)
    expect("cloud width (region_x + region_w + 85)", g["cloud"]["width"], g["region"]["x"] + g["region"]["width"] + 85)
    if "border" in cells and _geo(cells["border"]):
        b = _geo(cells["border"])
        want = g["cloud"]["x"] + g["cloud"]["width"] + 113
        ext = [_geo(c) for c in cells.values() if (c.get("id") or "").startswith("ext-") and c.get("parent") == "1"
               and _geo(c)]
        if ext:
            want = max(want, max(e["x"] + e["width"] for e in ext) + 60)
        expect("border width (cloud_x + cloud_w + 113, or external column right + 60)", b["width"], want)

    def row(parent, y):
        return [_geo(c) for c in cells.values() if c.get("parent") == parent and _geo(c)
                and abs(_geo(c)["y"] - y) < 0.5 and _geo(c)["width"] == 120 and c.get("vertex") == "1"]
    for parent, y, cw, label in (("region", 65, g["region"]["width"], "regional services row"),
                                 ("cloud", 70, g["cloud"]["width"], "global band")):
        icons = row(parent, y)
        if icons:
            mid = (min(i["x"] for i in icons) + max(i["x"] + 120 for i in icons)) / 2
            if abs(mid - cw / 2) > ROW_CENTRE_TOLERANCE_PX:
                issues.append(f"[{page_name}] {label} is not centred: group centre {mid:.1f} vs container centre "
                              f"{cw / 2:.1f}; start_x must be round_half_up((width - (n*120 + (n-1)*60))/2)")


def check_lane_geometry(model, issues, page_name="Architecture"):
    """Cluster lanes sit INSIDE the app-subnet column with a 35px left / 20px right gap
    (app_w = lane_w + 55; dual lanes: 2*240 + 20 + 55) and own their Fargate/EKS task icons."""
    cells = {c.get("id"): c for c in model.iter("mxCell")}
    lanes = [c for c in cells.values()
             if (c.get("id") or "").endswith("lane") and "ED7100" in (c.get("style") or "")]
    if not lanes:
        return
    apps = []
    for c in cells.values():
        par = cells.get(c.get("parent"))
        if (c.get("id") or "").startswith("app") and par is not None and "group_availability_zone" in (par.get("style") or ""):
            x, y = _abs_xy(cells, c); g = _geo(c)
            apps.append((x, x + g["width"], y, y + g["height"]))
    if apps:
        left, right = min(a[0] for a in apps), max(a[1] for a in apps)
        top, bottom = min(a[2] for a in apps), max(a[3] for a in apps)
        lx = [(_abs_xy(cells, l)[0], _geo(l)["width"]) for l in lanes]
        ly = [(_abs_xy(cells, l)[1], _geo(l)["height"]) for l in lanes]
        if min(x for x, _ in lx) < left or max(x + w for x, w in lx) > right \
                or min(y for y, _ in ly) < top or max(y + h for y, h in ly) > bottom:
            issues.append(f"[{page_name}] lane is not inside the app-subnet column "
                          f"(x {left:.0f}-{right:.0f}, y {top:.0f}-{bottom:.0f})")
        else:
            gl = min(x for x, _ in lx) - left
            gr = right - max(x + w for x, w in lx)
            if abs(gl - 35) > 1 or abs(gr - 20) > 1:
                issues.append(f"[{page_name}] lane gaps inside the app subnet are {gl:.0f}px left / {gr:.0f}px right; "
                              f"rule is 35 / 20 (app_w = lane_w + 55; dual lanes: 2*240 + 20 + 55)")
    lane_ids = {l.get("id") for l in lanes}
    # Node groups: an Auto Scaling group box nested inside a lane (e.g. a general and a GPU node group in one
    # EKS lane) is a valid parent for task icons. It is not a lane itself, so it is not part of the gap check.
    def _in_lane(c):
        p = cells.get(c.get("parent"))
        while p is not None and p.get("id") not in ("1", "0"):
            if p.get("id") in lane_ids:
                return True
            p = cells.get(p.get("parent"))
        return False
    task_parents = lane_ids | {c.get("id") for c in cells.values()
                               if "group_auto_scaling_group" in (c.get("style") or "") and _in_lane(c)}
    for c in cells.values():
        if not any(s in (c.get("style") or "") for s in TASK_STENCILS):
            continue
        if c.get("parent") in task_parents:
            continue
        # Exclude badges: 45x45 icons that intentionally sit on lane borders
        cid = c.get("id") or ""
        geo = _geo(c)
        is_badge = "badge" in cid.lower() or (geo is not None and geo["width"] <= 50 and geo["height"] <= 50)
        if is_badge:
            continue
        issues.append(f"[{page_name}] task icon '{cid}' has parent '{c.get('parent')}'; "
                      f"tasks must be children of the lane or a node group in it ({sorted(task_parents)})")


def check_subnet_columns(model, issues, page_name="Architecture"):
    """[fw | 40 |] pub | 40 | app | 40 | db columns, identical in every AZ row. The optional firewall column
    (AWS Network Firewall endpoint subnets) is the left-most column: fw x=35, then pub at fw_right+40."""
    cells = {c.get("id"): c for c in model.iter("mxCell")}
    rows = {}
    for c in cells.values():
        par = cells.get(c.get("parent"))
        if par is None or "group_availability_zone" not in (par.get("style") or ""):
            continue
        kind = next((k for k in ("fw", "pub", "app", "db") if (c.get("id") or "").startswith(k)), None)
        if kind and _geo(c):
            rows.setdefault(par.get("id"), {})[kind] = (_geo(c)["x"], _geo(c)["width"])
    first = None
    for az, r in sorted(rows.items()):
        if {"pub", "app", "db"} <= set(r):
            if "fw" in r:
                if abs(r["fw"][0] - 35) > 1:
                    issues.append(f"[{page_name}] {az}: firewall subnet x must be 35 (left-most column)")
                if abs(r["pub"][0] - (r["fw"][0] + r["fw"][1] + 40)) > 1:
                    issues.append(f"[{page_name}] {az}: public subnet x must be fw_right+40")
            if abs(r["app"][0] - (r["pub"][0] + r["pub"][1] + 40)) > 1:
                issues.append(f"[{page_name}] {az}: app subnet x must be pub_right+40")
            if abs(r["db"][0] - (r["app"][0] + r["app"][1] + 40)) > 1:
                issues.append(f"[{page_name}] {az}: db subnet x must be app_right+40 "
                              f"(found {r['db'][0]:.0f}, expected {r['app'][0] + r['app'][1] + 40:.0f})")
            if first is None:
                first = r
            elif r != first:
                issues.append(f"[{page_name}] {az}: subnet columns differ from the first AZ row")


def check_straight_edges(model, issues, page_name="Architecture"):
    """A right->left edge without waypoints must be horizontal (|dy| <= 2px): exitY/entryY need 3 decimals."""
    cells = {c.get("id"): c for c in model.iter("mxCell")}
    for e in cells.values():
        if e.get("edge") != "1" or e.find(".//Array") is not None:
            continue
        st = e.get("style") or ""

        def v(name):
            m = re.search(name + r"=([0-9.]+)", st)
            return float(m.group(1)) if m else None
        src, tgt = cells.get(e.get("source")), cells.get(e.get("target"))
        ex, ey, nx, ny = v("exitX"), v("exitY"), v("entryX"), v("entryY")
        if src is None or tgt is None or ex != 1 or nx != 0 or not _geo(src) or not _geo(tgt):
            continue
        sx, sy = _abs_xy(cells, src); tx, ty = _abs_xy(cells, tgt)
        sh, th = _geo(src)["height"], _geo(tgt)["height"]
        y1 = sy + (0.5 if ey is None else ey) * sh
        y2 = ty + (0.5 if ny is None else ny) * th
        if abs(y1 - y2) > EDGE_STRAIGHT_TOLERANCE_PX:
            issues.append(f"[{page_name}] edge '{e.get('id')}' is not straight: exit y {y1:.1f} vs entry y {y2:.1f} "
                          f"(dy {y1 - y2:+.1f}px). Use exitY={(y2 - sy) / sh:.3f} (3 decimals).")


VPC_BOUND_SCOPE = ("nat_gateway", "application_load_balancer", "network_load_balancer", "ecs", "fargate", "eks",
                   "rds", "aurora", "documentdb", "elasticache", "msk", "endpoints")   # IGW straddles the border: exempt
REGION_ONLY_SCOPE = ("cloudwatch_2", "cloudtrail", "key_management_service", "secrets_manager",
                     "elastic_container_registry", "certificate_manager_3")
FLOW_REGION_EXTRA = ("s3", "bedrock", "transcribe", "sqs", "sns", "dynamodb")
GLOBAL_SCOPE = ("identity_and_access_management", "route_53", "cloudfront")


def check_scope_boxes(model, issues, page_name="Architecture", ids=("region", "vpc"), cloud_id=None, flow=False):
    """Hierarchy-agnostic scope check on ABSOLUTE positions: VPC box inside Region box; VPC-bound icons inside
    the VPC; Region-only services inside the Region but outside the VPC; global services outside the Region
    (and, when a cloud box is given, inside it)."""
    cells = {c.get("id"): c for c in model.iter("mxCell")}
    rid, vid = ids
    if rid not in cells or vid not in cells:
        return

    def box(c):
        x, y = _abs_xy(cells, c); g = _geo(c)
        return x, y, x + g["width"], y + g["height"]

    def inside(b, o, tol=1):
        return b[0] >= o[0] - tol and b[1] >= o[1] - tol and b[2] <= o[2] + tol and b[3] <= o[3] + tol

    def centre_in(b, o):
        cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        return o[0] <= cx <= o[2] and o[1] <= cy <= o[3]
    R, V = box(cells[rid]), box(cells[vid])
    C = box(cells[cloud_id]) if cloud_id in cells else None
    if not inside(V, R):
        issues.append(f"[{page_name}] '{vid}' is not visually inside '{rid}' (vpc x {V[0]:.0f}-{V[2]:.0f}, "
                      f"y {V[1]:.0f}-{V[3]:.0f} vs region x {R[0]:.0f}-{R[2]:.0f}, y {R[1]:.0f}-{R[3]:.0f}) "
                      f"- check parent and coordinate frame")
    region_only = REGION_ONLY_SCOPE + (FLOW_REGION_EXTRA if flow else ())
    for c in cells.values():
        m = re.search(r"resIcon=mxgraph\.aws4\.(\w+)", c.get("style") or "")
        if not m or _geo(c) is None:
            continue
        res, b = m.group(1), box(c)
        if res in VPC_BOUND_SCOPE and not centre_in(b, V):
            issues.append(f"[{page_name}] '{c.get('id')}' ({res}) is VPC-bound but sits outside the VPC box")
        if res in region_only and (not centre_in(b, R) or centre_in(b, V)):
            issues.append(f"[{page_name}] '{c.get('id')}' ({res}) is a regional service: it must be inside the "
                          f"Region box and outside the VPC box")
        if res in GLOBAL_SCOPE and (centre_in(b, R) or (C is not None and not centre_in(b, C))):
            issues.append(f"[{page_name}] '{c.get('id')}' ({res}) is a global service: it must sit inside the "
                          f"cloud and outside the Region box")


CARD_W0, CARD_PITCH, CARD_H, CARD_GAP = 68, 160, 220, 30     # service cards: w = 68 + 160·n
CARD_ICON_X0, CARD_ICON_Y = 72, 25
REGION_CARD_Y0, CARD_ROW_PITCH, GLOBAL_CARD_Y = 40, 240, 45


def check_service_cards(model, issues, page_name="Architecture"):
    """Service band: regional services in cards 'svc-*' (parent region), global ones in 'glb-*' (parent cloud).
    Card w = 68 + 160·n, h = 220, icons at x = 72 + 160·k, y = 25; cards in a row 30px apart and the row
    centred in its container; regional rows at y = 40 + 240·r, global at y = 45; the VPC sits >= 40px below
    the last card row."""
    if model is None:
        return
    cells = {c.get("id"): c for c in model.iter("mxCell")}
    cards = [c for c in cells.values() if (c.get("id") or "").startswith(("svc-", "glb-")) and c.get("vertex") == "1"
             and not (c.get("id") or "").endswith("-label") and _geo(c)]
    if not cards:
        return
    rows = {}
    for c in cards:
        cid, g = c.get("id"), _geo(c)
        want_parent = "cloud" if cid.startswith("glb-") else "region"
        if c.get("parent") != want_parent:
            issues.append(f"[{page_name}] card '{cid}' must have parent '{want_parent}'")
            continue
        icons = sorted((k for k in cells.values() if k.get("parent") == cid
                        and "shape=mxgraph.aws4.resourceIcon" in (k.get("style") or "") and _geo(k)),
                       key=lambda k: _geo(k)["x"])
        n = len(icons)
        if n == 0:
            issues.append(f"[{page_name}] card '{cid}' is empty: delete it or add its services")
            continue
        if abs(g["width"] - (CARD_W0 + CARD_PITCH * n)) > 1 or abs(g["height"] - CARD_H) > 1:
            issues.append(f"[{page_name}] card '{cid}' is {g['width']:.0f}x{g['height']:.0f}; with {n} icon(s) it must be "
                          f"{CARD_W0 + CARD_PITCH * n}x{CARD_H} (w = 68 + 160·n)")
        for k, ic in enumerate(icons):
            ig = _geo(ic)
            if abs(ig["x"] - (CARD_ICON_X0 + CARD_PITCH * k)) > 1 or abs(ig["y"] - CARD_ICON_Y) > 1:
                issues.append(f"[{page_name}] icon '{ic.get('id')}' in card '{cid}' must be at x={CARD_ICON_X0 + CARD_PITCH * k} "
                              f"y={CARD_ICON_Y} (x = 72 + 160·k)")
        if cid.startswith("glb-"):
            if abs(g["y"] - GLOBAL_CARD_Y) > 1:
                issues.append(f"[{page_name}] global card '{cid}' must be at y={GLOBAL_CARD_Y}")
        elif (g["y"] - REGION_CARD_Y0) % CARD_ROW_PITCH > 1:
            issues.append(f"[{page_name}] card '{cid}' y={g['y']:.0f}: card rows sit at y = 40 + 240·row")
        rows.setdefault((c.get("parent"), round(g["y"])), []).append(g)
    for (parent, y), gs in rows.items():
        pg = _geo(cells[parent]) if parent in cells else None
        if pg is None:
            continue
        gs.sort(key=lambda g: g["x"])
        for a, b in zip(gs, gs[1:]):
            if abs(b["x"] - (a["x"] + a["width"]) - CARD_GAP) > 1:
                issues.append(f"[{page_name}] cards in the {parent} row at y={y} must be {CARD_GAP}px apart")
                break
        mid = (gs[0]["x"] + gs[-1]["x"] + gs[-1]["width"]) / 2
        if abs(mid - pg["width"] / 2) > ROW_CENTRE_TOLERANCE_PX:
            issues.append(f"[{page_name}] card row at y={y} in '{parent}' is not centred: row centre {mid:.1f} vs "
                          f"container centre {pg['width'] / 2:.1f}; start_x = round_half_up((w - row_w)/2)")
        if gs[0]["x"] < 40 - 0.5:
            issues.append(f"[{page_name}] card row at y={y} in '{parent}' is wider than its container allows: start a new row")
    region_rows = [y for (par, y) in rows if par == "region"]
    if region_rows and "vpc" in cells and _geo(cells["vpc"]) and cells["vpc"].get("parent") == "region":
        need = max(region_rows) + CARD_H + 40
        if _geo(cells["vpc"])["y"] < need - 0.5:
            issues.append(f"[{page_name}] VPC y={_geo(cells['vpc'])['y']:.0f} overlaps the service band: "
                          f"VPC y = 300 + 240·(rows − 1) = {need:.0f}")


def _fill(c):
    st = c.get("style") or ""
    if "resourceIcon" in st or c.get("edge") == "1":
        return False
    m = re.search(r"fillColor=(#[0-9A-Fa-f]{6})", st)
    return m is not None


def check_z_order(model, issues, page_name="Architecture"):
    """A filled container drawn later must not cover an earlier sibling: siblings paint in document order, so a
    cluster lane placed before the AZ cells disappears under the filled subnets."""
    if model is None:
        return
    cells = list(model.iter("mxCell"))
    by_id = {c.get("id"): c for c in cells}
    kids = {}
    for c in cells:
        kids.setdefault(c.get("parent"), []).append(c)

    def box(c):
        g = _geo(c)
        if g is None:
            return None
        x, y = _abs_xy(by_id, c)
        return (x, y, x + g["width"], y + g["height"])

    def filled_boxes(c):
        out = [box(c)] if _fill(c) and box(c) else []
        for k in kids.get(c.get("id"), []):
            if k.get("vertex") == "1":
                out += filled_boxes(k)
        return out

    def area(a, b):
        return max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))
    for parent, sib in kids.items():
        sib = [c for c in sib if c.get("vertex") == "1" and not _is_legend(c) and box(c)]
        for j, later in enumerate(sib):
            lb = box(later)
            if lb[2] - lb[0] <= 60 and lb[3] - lb[1] <= 60:
                continue                                       # badges sit on a lane corner on purpose
            fb = filled_boxes(later)
            if not fb:
                continue
            for earlier in sib[:j]:
                st = earlier.get("style") or ""
                if "container=1" not in st and "resourceIcon" not in st:
                    continue                                   # only real content can be hidden
                eb = box(earlier)
                own = (eb[2] - eb[0]) * (eb[3] - eb[1]) or 1
                if sum(area(eb, f) for f in fb) > 0.05 * own:
                    issues.append(f"[{page_name}] '{later.get('id')}' (filled) is drawn after '{earlier.get('id')}' and "
                                  f"covers it: move '{earlier.get('id')}' after '{later.get('id')}' in the file")


LABEL_ZONE_PX = 44    # two-line label under a 120px icon


def check_edge_collisions(model, issues, page_name="Flow"):
    """An edge must not run through an icon or the label under it (other than its own endpoints). Only edges with
    explicit exit and entry ports are checked; between two non-aligned points both elbow shapes are tried and the
    edge fails only if every candidate route collides."""
    if model is None:
        return
    cells = {c.get("id"): c for c in model.iter("mxCell")}

    def abs_box(c):
        g = _geo(c)
        x, y = _abs_xy(cells, c)
        return x, y, g["width"], g["height"]

    def lineage(cid):
        out, c = set(), cells.get(cid)
        while c is not None and c.get("id") not in ("0", "1"):
            out.add(c.get("id"))
            c = cells.get(c.get("parent"))
        return out
    obstacles = []
    for c in cells.values():
        st = c.get("style") or ""
        if "shape=mxgraph.aws4.resourceIcon" not in st or not _geo(c) or _geo(c)["width"] < 60:
            continue
        x, y, w, h = abs_box(c)
        obstacles.append((c.get("id"), (x + 3, y + 3, x + w - 3, y + h - 3)))
        if re.sub(r"<[^>]+>", "", c.get("value") or "").strip():
            obstacles.append((c.get("id"), (x + 12, y + h + 2, x + w - 12, y + h + LABEL_ZONE_PX)))

    def num(st, k):
        m = re.search(r"(?:^|;)" + k + r"=(-?[0-9.]+)", st)
        return float(m.group(1)) if m else None

    def hits(seg, rect):
        (x1, y1), (x2, y2) = seg
        if abs(y1 - y2) < 0.5:
            return rect[1] < y1 < rect[3] and min(x1, x2) < rect[2] and max(x1, x2) > rect[0]
        if abs(x1 - x2) < 0.5:
            return rect[0] < x1 < rect[2] and min(y1, y2) < rect[3] and max(y1, y2) > rect[1]
        return False
    for e in cells.values():
        if e.get("edge") != "1" or _is_legend(e):
            continue
        st = e.get("style") or ""
        src, tgt = cells.get(e.get("source")), cells.get(e.get("target"))
        ex, ey, nx, ny = num(st, "exitX"), num(st, "exitY"), num(st, "entryX"), num(st, "entryY")
        if src is None or tgt is None or None in (ex, ey, nx, ny) or not _geo(src) or not _geo(tgt):
            continue
        sx, sy, sw, sh = abs_box(src)
        tx, ty, tw, th = abs_box(tgt)
        pts = [(sx + ex * sw, sy + ey * sh)]
        pts += [(float(p.get("x")), float(p.get("y"))) for p in e.findall(".//Array/mxPoint")]
        pts.append((tx + nx * tw, ty + ny * th))
        skip = lineage(e.get("source")) | lineage(e.get("target"))
        skip |= {cid for cid, c in cells.items() if c.get("parent") in skip}   # icons inside a source lane/card
        obs = [(cid, r) for cid, r in obstacles if cid not in skip]
        for i, (p, q) in enumerate(zip(pts, pts[1:])):
            if abs(p[0] - q[0]) < 0.5 or abs(p[1] - q[1]) < 0.5:
                options = [[(p, q)]]
            else:
                options = [[(p, (q[0], p[1])), ((q[0], p[1]), q)], [(p, (p[0], q[1])), ((p[0], q[1]), q)]]
            blocked = []
            for opt in options:
                hit = next((cid for cid, r in obs for seg in opt if hits(seg, r)), None)
                blocked.append(hit)
            if all(blocked):
                issues.append(f"[{page_name}] edge '{e.get('id')}' runs through '{blocked[0]}' (icon or its label): "
                              f"route it through a gap channel with waypoints")
                break


def check_edge_style(model, issues, page_name):
    """One edge family on both pages: semantic palette colour, rounded corners, arc jumps, no label wrapping."""
    if model is None:
        return
    for e in model.iter("mxCell"):
        if e.get("edge") != "1" or _is_legend(e) or not e.get("source"):
            continue
        st = e.get("style") or ""
        m = re.search(r"strokeColor=(#[0-9A-Fa-f]{6})", st)
        col = m.group(1).upper() if m else None
        bad = []
        if col not in EDGE_PALETTE:
            bad.append(f"strokeColor {col or 'missing'} is not in the semantic palette")
        if "rounded=1" not in st:
            bad.append("rounded=1 missing")
        if "jumpStyle=arc" not in st:
            bad.append("jumpStyle=arc missing")
        if "whiteSpace=wrap" in st:
            bad.append("whiteSpace=wrap wraps the label word by word")
        if bad:
            issues.append(f"[{page_name}] edge '{e.get('id')}': " + "; ".join(bad) + " (cheatsheet \"Edge styles\")")


def check_legend_component(model, issues, page_name, prefix):
    """The shared legend: card '<prefix>' top right (x = border_w - 40 - w, y = 30) with real line samples
    '<prefix>-s..'; its colours are exactly the edge colours drawn on the page."""
    if model is None:
        return
    cells = {c.get("id"): c for c in model.iter("mxCell")}
    if prefix not in cells:
        issues.append(f"[{page_name}] missing legend card '{prefix}' (shared legend component, top right)")
        return
    samples = [c for cid, c in cells.items() if cid.startswith(prefix + "-s") and c.get("edge") == "1"]
    if not samples:
        issues.append(f"[{page_name}] legend '{prefix}' has no line samples: build it from the shared component "
                      f"(edges '{prefix}-s<c><i>' with the real styles), not text glyphs")
        return
    border = cells["border"] if "border" in cells else cells.get("f-border")
    lg, bg = _geo(cells[prefix]), _geo(border) if border is not None else None
    if lg and bg and (abs(lg["x"] + lg["width"] - (bg["x"] + bg["width"] - 40)) > 2 or abs(lg["y"] - 30) > 2):
        issues.append(f"[{page_name}] legend '{prefix}' must sit top right: x = border_w - 40 - w, y = 30")

    def colour(c):
        m = re.search(r"strokeColor=(#[0-9A-Fa-f]{6})", c.get("style") or "")
        return m.group(1).upper() if m else None
    drawn = {colour(e) for e in cells.values() if e.get("edge") == "1" and not _is_legend(e) and e.get("source")}
    listed = {colour(s) for s in samples} & EDGE_PALETTE
    if not drawn - {None}:
        return                                         # nothing drawn yet (skeleton): prune the legend later
    for c in sorted(drawn - listed - {None}):
        issues.append(f"[{page_name}] edge colour {c} is drawn but missing from the legend")
    for c in sorted(listed - drawn):
        issues.append(f"[{page_name}] legend lists colour {c} but no edge uses it")


def check_service_band_required(model, issues, page_name="Architecture"):
    """Regional and global services live in service cards, never directly in the Region or the Cloud
    (CloudFront, drawn inline with the IGW/ALB row, is the only direct child of the Cloud)."""
    if model is None:
        return
    for c in model.iter("mxCell"):
        st = c.get("style") or ""
        if "shape=mxgraph.aws4.resourceIcon" not in st or c.get("parent") not in ("region", "cloud"):
            continue
        if c.get("parent") == "cloud" and "resIcon=mxgraph.aws4.cloudfront" in st:
            continue
        where = "glb-global" if c.get("parent") == "cloud" else "an svc-<category> card"
        issues.append(f"[{page_name}] '{c.get('id')}' sits directly in '{c.get('parent')}': put it in {where} "
                      f"(cheatsheet \"Service band\")")


def check_flow_layout(model, issues, page_name="Flow"):
    """Track order, explicit ports on every edge, and steps panels sized to their content."""
    if model is None:
        return
    cells = list(model.iter("mxCell"))
    by_id = {c.get("id"): c for c in cells}
    tracks = sorted(((c.get("id")[len("f-track-"):], _geo(c)["y"]) for c in cells
                     if (c.get("id") or "").startswith("f-track-") and _geo(c)), key=lambda t: t[1])
    keys = [k for k, _ in tracks]
    known = [k for k in keys if k in TRACK_ORDER]
    if known != sorted(known, key=TRACK_ORDER.index):
        want = sorted(known, key=TRACK_ORDER.index)
        issues.append(f"[{page_name}] tracks top -> bottom are {keys}; the order is fixed: {want} "
                      f"(ops, delivery, pipeline, ai, async, request at the bottom)")
    for k in keys:
        if k not in TRACK_ORDER:
            issues.append(f"[{page_name}] unknown track 'f-track-{k}': use one of {list(TRACK_ORDER)}")
    for e in cells:
        if e.get("edge") != "1" or _is_legend(e) or not e.get("source"):
            continue
        st = e.get("style") or ""
        miss = [k for k in ("exitX", "exitY", "entryX", "entryY") if not re.search(r"(?:^|;)" + k + "=", st)]
        if miss:
            issues.append(f"[{page_name}] edge '{e.get('id')}' has no explicit {'/'.join(miss)}: give every Flow edge "
                          f"its ports (and waypoints) so the route is fixed")
    panels = [c for c in cells if (c.get("id") or "").startswith("f-steps") and _geo(c)]
    exp = []
    for p in panels:
        v = p.get("value") or ""
        rows = re.findall(r"<tr[^>]*>(.*?)</tr>", v, re.S)
        steps = [r for r in rows if STEP_PILL_RE.search(r)]
        heads = [r for r in rows if not STEP_PILL_RE.search(r)]
        for r in steps:
            tds = re.findall(r"<td[^>]*>(.*?)</td>", r, re.S)
            if len(tds) >= 3:
                text = re.sub(r"<[^>]+>", "", tds[2]).strip()
                if len(text) > MAX_STEP_TEXT:
                    issues.append(f"[{page_name}] steps panel text too long ({len(text)} > {MAX_STEP_TEXT} chars, one line): "
                                  f"'{text[:50]}…'")
        exp.append(60 + 32 * len(heads) + 29 * len(steps))
    if panels:
        want = max(exp)
        for p in panels:
            h = _geo(p)["height"]
            if h > want + PANEL_SLACK_PX or h < want - 10:
                issues.append(f"[{page_name}] steps panel '{p.get('id')}' is {h:.0f}px high; its content needs {want}px "
                              f"(60 + 32 per track header + 29 per step) - no empty panel space")
        border = by_id.get("f-border")
        if border is not None and _geo(border):
            gap = _geo(border)["y"] + _geo(border)["height"] - max(_geo(p)["y"] + _geo(p)["height"] for p in panels)
            if gap > PANEL_SLACK_PX:
                issues.append(f"[{page_name}] {gap:.0f}px of empty space below the steps panel: border h = panel bottom + 40")


def main():
    args = sys.argv[1:]
    allow = []
    while "--allow" in args:                      # --allow <substring>: report matching issues as WARN, do not fail
        i = args.index("--allow")
        if i + 1 >= len(args):
            print("usage: validate-drawio.py <file.drawio.xml> [--allow <issue-substring> ...]")
            return 1
        allow.append(args[i + 1].lower()); del args[i:i + 2]
    if len(args) != 1:
        print("usage: validate-drawio.py <file.drawio.xml> [--allow <issue-substring> ...]")
        return 1
    path = Path(args[0])
    issues = []

    # Detect if this is a reference/template file (not a final output)
    is_reference = any(x in str(path).lower() for x in [
        'template', 'skeleton', 'example'
    ])

    # 1. Parse XML
    try:
        tree = ET.parse(path)
        root = tree.getroot()
    except (ET.ParseError, OSError) as e:
        print(f"FAIL: invalid XML — {e}")
        return 1

    # 2. Find diagram pages
    diagrams = root.findall(".//diagram")
    if not diagrams:
        print("FAIL: no <diagram> elements found")
        return 1

    page_names = [d.get("name") for d in diagrams]

    # Check for required pages (skip for reference/template files)
    if not is_reference:
        if "Architecture" not in page_names:
            issues.append("Missing required page 'Architecture'")
        if "Flow" not in page_names:
            issues.append("Missing required page 'Flow'")

        # Page order: Architecture, Flow, then optional extra journey pages "Flow – <name>"
        if page_names[:2] != ["Architecture", "Flow"] and {"Architecture", "Flow"} <= set(page_names):
            issues.append(f"Page order should start ['Architecture', 'Flow'], found {page_names}")
        extra = [n for n in page_names if n not in ("Architecture", "Flow")]
        bad = [n for n in extra if not FLOW_PAGE_RE.match(n or "")]
        if bad:
            issues.append(f"Unexpected page(s) {bad}: extra pages must be journey flows named 'Flow – <journey>'")

    # Load valid stencils
    valid = load_valid_stencils()

    # Build page-name-to-model mapping
    page_models = {}
    for diag in diagrams:
        name = diag.get("name")
        model = get_graph_model(diag)
        page_models[name] = model

    # 3. Run Architecture-specific checks
    arch_model = page_models.get("Architecture")
    if arch_model is not None:
        check_canvas_and_frame(arch_model, issues, "Architecture")
        check_icon_colours(arch_model, issues, "Architecture")
        check_edge_density(arch_model, issues, "Architecture")
        check_edge_labels(arch_model, issues, "Architecture")
        check_alb_connects_to_lane(arch_model, issues, "Architecture")
        check_no_invented_vpc(arch_model, issues, "Architecture")
        check_az_count_consistency(arch_model, issues, "Architecture")
        check_icon_dimensions_and_stencils(arch_model, valid, issues, "Architecture")
        check_unique_ids_and_parents(arch_model, issues, "Architecture")
        check_icon_overlaps(arch_model, issues, "Architecture")
        check_multiaz_db_placement(arch_model, issues, "Architecture")
        check_waf_placement(arch_model, issues, "Architecture")
        check_container_wrap(arch_model, issues, "Architecture")
        check_lane_geometry(arch_model, issues, "Architecture")
        check_subnet_columns(arch_model, issues, "Architecture")
        check_straight_edges(arch_model, issues, "Architecture")
        check_scope_boxes(arch_model, issues, "Architecture")
        check_service_cards(arch_model, issues, "Architecture")
        check_z_order(arch_model, issues, "Architecture")
        check_edge_collisions(arch_model, issues, "Architecture")
        check_bottom_ports(arch_model, issues, "Architecture")
        check_legend_component(arch_model, issues, "Architecture", "legend")
        check_service_band_required(arch_model, issues, "Architecture")
        check_edge_style(arch_model, issues, "Architecture")
    elif "Architecture" in page_names:
        issues.append("[Architecture] Could not parse mxGraphModel from Architecture page")

    # 4. Run Flow-specific checks on "Flow" and every extra "Flow – <journey>" page
    for name in [n for n in page_names if FLOW_PAGE_RE.match(n or "")]:
        flow_model = page_models.get(name)
        if flow_model is None:
            issues.append(f"[{name}] Could not parse mxGraphModel from {name} page")
            continue
        check_flow_page(flow_model, issues, name)
        check_flow_detail(flow_model, issues, name)
        check_canvas_and_frame(flow_model, issues, name)
        check_icon_dimensions_and_stencils(flow_model, valid, issues, name)
        check_unique_ids_and_parents(flow_model, issues, name)
        check_scope_boxes(flow_model, issues, name, ids=("f-region", "f-vpc"), cloud_id="f-cloud", flow=True)
        check_z_order(flow_model, issues, name)
        check_edge_collisions(flow_model, issues, name)
        check_bottom_ports(flow_model, issues, name)
        check_flow_layout(flow_model, issues, name)
        check_legend_component(flow_model, issues, name, "f-legend")
        check_edge_style(flow_model, issues, name)

    # 5. Cross-page consistency checks
    # TODO: cross-page label consistency check is disabled (design conflict: arch uses
    #        task-type labels, flow uses service-type labels). See check_page_name_consistency.

    # 6. Report results
    warned = [f for f in issues if any(a in f.lower() for a in allow)]
    issues = [f for f in issues if f not in warned]
    if issues:
        print(f"FAIL ({len(issues)} issue(s)):")
        for f in issues:
            print(f"  - {f}")
        for f in warned:
            print(f"  ~ WARN (allowed): {f}")
        return 1

    print("PASS" if not warned else f"PASS ({len(warned)} allowed warning(s))")
    for f in warned:
        print(f"  ~ WARN (allowed): {f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
