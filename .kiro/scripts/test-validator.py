#!/usr/bin/env python3
"""Regression tests for validate-drawio.py and the skeleton (exit 0 = every case behaves).

Fixtures are built from the skeleton (lane block uncommented, an Aurora icon in a DB subnet, a lane->DB edge,
optional WAF / Lambda / NAT). Expected numbers come from the skeleton's own geometry or from the wrap rule
re-implemented here, so the tests stay valid if constants change.
Usage: python3 .kiro/scripts/test-validator.py
"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VALIDATOR = ROOT / ".kiro/scripts/validate-drawio.py"
SKEL = (ROOT / ".kiro/skills/arch-diagram/references/skeleton-3az.drawio.xml").read_text(encoding="utf-8")

ICON = ('        <mxCell id="{i}" parent="{p}" value="&lt;b&gt;{l}&lt;/b&gt;" style="sketch=0;outlineConnect=0;'
        'fillColor={f};strokeColor=#ffffff;dashed=0;verticalLabelPosition=bottom;verticalAlign=top;align=center;'
        'html=1;whiteSpace=wrap;fontSize=18;aspect=fixed;shape=mxgraph.aws4.resourceIcon;resIcon=mxgraph.aws4.{r};" '
        'vertex="1"><mxGeometry x="{x}" y="{y}" width="120" height="120" as="geometry" /></mxCell>\n')
EDGE = ('        <mxCell id="{i}" edge="1" parent="1" source="{s}" target="{t}" '
        'style="edgeStyle=orthogonalEdgeStyle;rounded=1;jumpStyle=arc;html=1;strokeWidth=3;strokeColor=#7C3AED;{extra}">'
        '<mxGeometry relative="1" as="geometry" /></mxCell>\n')
FLOW_MARK = '        <mxCell id="f-steps-1"'   # Flow nodes go after the scope boxes, before the steps panel
EXAMPLE = (ROOT / ".kiro/skills/arch-diagram/references/example-flow.drawio.xml").read_text(encoding="utf-8")


def rhu(x):
    return int(x + 0.5)


def geom(cid, xml=SKEL):
    m = re.search(r'<mxCell id="%s".*?<mxGeometry x="(-?[\d.]+)" y="(-?[\d.]+)" width="([\d.]+)" height="([\d.]+)"' % cid, xml, re.S)
    return tuple(float(v) for v in m.groups())


def set_geom(xml, cid, **kw):
    def fix(m):
        blk = m.group(0)
        for k, v in kw.items():
            blk = re.sub(r'(<mxGeometry[^>]*?\b%s=")[-\d.]+(")' % k, r'\g<1>%s\2' % v, blk, count=1)
        return blk
    return re.sub(r'<mxCell id="%s".*?</mxCell>' % cid, fix, xml, count=1, flags=re.S)


def uncomment_lane(xml):
    lines = xml.split("\n")
    i = next(n for n, l in enumerate(lines) if 'id="ecslane"' in l)
    a = i - 1
    if lines[a].strip() != "<!--":
        raise ValueError(
            f"skeleton-3az.drawio.xml: expected '<!--' on line {a + 1} before ecslane, "
            f"found: {lines[a]!r}. Test fixture is out of sync with the skeleton."
        )
    b = next(n for n in range(i, len(lines)) if lines[n].strip() == "-->")
    return "\n".join(lines[:a] + lines[a + 1:b] + lines[b + 1:])


LANE = uncomment_lane(SKEL)


def exit_y(az_n):
    _, lane_y, _, lane_h = geom("ecslane", LANE)
    return (geom(f"az{az_n}")[1] + geom(f"db{az_n}")[1] + 65 + 60 - lane_y) / lane_h


def prune_legend(xml, keep=("01",)):
    """Keep only the legend rows for the edge kinds drawn (row id suffix <column><row>; 01 = data access)."""
    return re.sub(r'        <mxCell id="legend-[st](\d\d)"[^>]*>.*?</mxCell>\n',
                  lambda m: m.group(0) if m.group(1) in keep else "", xml, flags=re.S)


def fixture(db_n=1, y=None, extra=""):
    xml = prune_legend(LANE)
    y = f"{exit_y(db_n):.3f}" if y is None else y
    add = ICON.format(i="aurora1", p=f"db{db_n}", l="Aurora Writer", f="#C925D1", r="aurora", x=90, y=65)
    add += EDGE.format(i="e-db", s="ecslane", t="aurora1", extra=f"exitX=1;exitY={y};entryX=0;entryY=0.5;")
    xml = xml.replace("</root>", add + extra + "    </root>", 1)
    return xml.replace(FLOW_MARK, ICON.format(i="f-task", p="1", l="Fargate Task", f="#ED7100", r="fargate", x=860, y=670) + FLOW_MARK, 1)


def add_icon(xml, **kw):
    return xml.replace("</root>", ICON.format(**kw) + "    </root>", 1)


def place_legend(xml):
    """Shared legend: move every legend part so the card sits at x = border_w - 40 - w."""
    dx = geom("border", xml)[2] - 40 - geom("legend", xml)[2] - geom("legend", xml)[0]
    if abs(dx) < 0.5:
        return xml

    def shift(m):
        blk = re.sub(r'(<mxGeometry[^>]*?\bx=")([-\d.]+)(")', lambda g: f"{g.group(1)}{float(g.group(2)) + dx:g}{g.group(3)}", m.group(0), count=1)
        return re.sub(r'(<mxPoint x=")([-\d.]+)(")', lambda g: f"{g.group(1)}{float(g.group(2)) + dx:g}{g.group(3)}", blk)
    a = xml.index('<diagram name="Architecture"')
    b = xml.index("</diagram>", a)
    page = re.sub(r'<mxCell id="legend[^"]*".*?</mxCell>', shift, xml[a:b], flags=re.S)
    return xml[:a] + page + xml[b:]


def recentre_band(xml):
    """Service band: svc-ops card (3 icons) centred in the Region, glb-global card (1 icon) centred in the Cloud;
    the legend follows the border."""
    xml = set_geom(xml, "svc-ops", x=rhu((geom("region", xml)[2] - geom("svc-ops", xml)[2]) / 2))
    xml = set_geom(xml, "glb-global", x=rhu((geom("cloud", xml)[2] - geom("glb-global", xml)[2]) / 2))
    return place_legend(xml)


def lambda_in_band(xml):
    """A regional Lambda as the 4th icon of the svc-ops card (service band), card re-centred."""
    xml = set_geom(xml, "svc-ops", width=68 + 160 * 4)
    xml = add_icon(xml, i="fn", p="svc-ops", l="Lambda", f="#ED7100", r="lambda", x=552, y=25)
    return recentre_band(xml)


def relayout(xml, pub_w=300, app_w=355, db_w=300):
    """Re-lay the skeleton for other subnet widths using the wrap rule (independent re-implementation)."""
    app_x = 35 + pub_w + 40
    db_x = app_x + app_w + 40
    az_w = db_x + db_w + 40
    vpc_w = 520 + az_w + 65
    reg_w = 85 + vpc_w + 85
    cld_w = 247 + reg_w + 85
    for n in (1, 2, 3):
        xml = set_geom(xml, f"pub{n}", width=pub_w)
        xml = set_geom(xml, f"app{n}", x=app_x, width=app_w)
        xml = set_geom(xml, f"db{n}", x=db_x, width=db_w)
        xml = set_geom(xml, f"az{n}", width=az_w)
    xml = set_geom(xml, "vpc", width=vpc_w)
    xml = set_geom(xml, "region", width=reg_w)
    xml = set_geom(xml, "cloud", width=cld_w)
    xml = set_geom(xml, "border", width=260 + cld_w + 113)
    return recentre_band(xml)


def with_fw(xml, rewrap=True, pub_x=None):
    """Add the optional firewall-subnet column (fw | pub | app | db): fw x=35 w=300, everything else shifts by 340."""
    shift = 340
    for n in (1, 2, 3):
        blk = re.search(r'<mxCell id="pub%d".*?</mxCell>' % n, xml, re.S).group(0)
        fw = blk.replace('id="pub%d"' % n, 'id="fw%d"' % n).replace("public-subnet-%d" % n, "firewall-subnet-%d" % n)
        xml = xml.replace(blk, fw + "\n        " + blk, 1)
        xml = set_geom(xml, f"pub{n}", x=pub_x if pub_x is not None else 35 + shift)
        for k in ("app", "db"):
            xml = set_geom(xml, f"{k}{n}", x=geom(f"{k}{n}", xml)[0] + shift)
        if rewrap:
            xml = set_geom(xml, f"az{n}", width=geom(f"az{n}", xml)[2] + shift)
    if rewrap:
        for cid in ("vpc", "region", "cloud", "border"):
            xml = set_geom(xml, cid, width=geom(cid, xml)[2] + shift)
        xml = recentre_band(xml)
    if 'id="ecslane"' in xml:
        xml = set_geom(xml, "ecslane", x=geom("ecslane", xml)[0] + shift)
        xml = set_geom(xml, "ecsbadge", x=geom("ecsbadge", xml)[0] + shift)
    return xml


ASG = ('        <mxCell id="{i}" parent="{p}" value="Node Group" style="sketch=0;outlineConnect=0;html=1;container=1;'
       'shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_auto_scaling_group;strokeColor=#D86613;fillColor=none;'
       'dashed=1;" vertex="1"><mxGeometry x="{x}" y="60" width="200" height="1000" as="geometry" /></mxCell>\n')


def with_node_group(xml, group_parent="ecslane"):
    """Re-parent the Fargate tasks into an Auto Scaling group box nested in `group_parent`."""
    xml = xml.replace("</root>", ASG.format(i="ng1", p=group_parent, x=20) + "    </root>", 1)
    return re.sub(r'(id="ecs[123]" parent=")ecslane"', r'\1ng1"', xml)


def with_regional_waf(xml, edge=False):
    """Add a regional WAF as the 4th icon of the svc-ops card (w = 68 + 160·4) and re-centre the card."""
    xml = set_geom(xml, "svc-ops", width=68 + 160 * 4)
    xml = add_icon(xml, i="waf", p="svc-ops", l="AWS WAF", f="#DD344C", r="waf", x=552, y=25)
    xml = recentre_band(xml)
    if edge:
        xml = xml.replace("</root>", EDGE.format(i="e-waf", s="waf", t="alb", extra="") + "    </root>", 1)
    return xml


def no_entry(xml):
    return re.sub(r'<mxCell id="(igw|alb)".*?</mxCell>\n', "", xml, flags=re.S)


FLOW_SLOTS = [  # (id, label, stencil, fill, x, y) — preset F1 slots: ops track y=400, request track y=720 / 960
    ("fn-users", "Users", "users", "#232F3E", 120, 720),
    ("fn-cf", "CloudFront", "cloudfront", "#8C4FFF", 380, 720),
    ("fn-alb", "ALB", "application_load_balancer", "#8C4FFF", 720, 720),
    ("fn-ecs", "ECS Fargate", "ecs", "#ED7100", 1000, 720),
    ("fn-rds", "Aurora", "aurora", "#C925D1", 1280, 720),
    ("fn-s3", "S3", "s3", "#7AA116", 1560, 720),
    ("fn-r53", "Route 53", "route_53", "#8C4FFF", 380, 960),
    ("fn-waf", "AWS WAF", "waf", "#DD344C", 380, 400),
]


def with_flow_slots(xml, move=None):
    nodes = "".join(ICON.format(i=i, p="1", l=l, f=f, r=r, x=(move or {}).get(i, (x, y))[0], y=(move or {}).get(i, (x, y))[1])
                    for i, l, r, f, x, y in FLOW_SLOTS)
    return xml.replace(FLOW_MARK, nodes + FLOW_MARK, 1)


def with_example_flow(xml, mutate=None):
    """Swap the skeleton Flow page for the worked example's Flow page (a complete, detailed v2 flow)."""
    page = EXAMPLE[EXAMPLE.index('  <diagram name="Flow"'):EXAMPLE.index("  </diagram>") + len("  </diagram>\n")]
    page = mutate(page) if mutate else page
    a = xml.index('  <diagram name="Flow"')
    b = xml.index("  </diagram>", a) + len("  </diagram>\n")
    return xml[:a] + page + xml[b:]


def extra_page(xml, name):
    page = xml[xml.index('  <diagram name="Flow"'):]
    page = page[:page.index("  </diagram>") + len("  </diagram>\n")]
    page = page.replace('name="Flow" id="flow-page"', f'name="{name}" id="flow-page-2"', 1)
    return xml.replace("</mxfile>", page + "</mxfile>", 1)


def lane_first(xml):
    """Move the cluster lane block (lane, badge, tasks) before az1, as an agent did in a real output."""
    blk = "".join(re.search(r'        <mxCell id="%s".*?</mxCell>\n' % c, xml, re.S).group(0)
                  for c in ("ecslane", "ecsbadge", "ecs1", "ecs2", "ecs3"))
    for c in ("ecslane", "ecsbadge", "ecs1", "ecs2", "ecs3"):
        xml = re.sub(r'        <mxCell id="%s".*?</mxCell>\n' % c, "", xml, count=1, flags=re.S)
    i = xml.index('        <mxCell id="az1"')
    return xml[:i] + blk + xml[i:]


def swap_tracks(page):
    """Move the ops strip and pill below the request track (reversed order)."""
    end = geom("f-track-request", page)[1] + geom("f-track-request", page)[3] + 10
    page = set_geom(page, "f-track-ops", y=end)
    return set_geom(page, "f-tracklabel-ops", y=end + 10)


def drop_cell(page, cid):
    return re.sub(r'        <mxCell id="%s".*?</mxCell>\n' % cid, "", page, count=1, flags=re.S)


GROUP = ('        <mxCell id="{i}" parent="region" value="&lt;b&gt;{l}&lt;/b&gt;" style="rounded=1;arcSize=3;container=1;'
         'pointerEvents=0;collapsible=0;recursiveResize=0;whiteSpace=wrap;html=1;fillColor=#F8FAFC;strokeColor=#94A3B8;'
         'dashed=1;dashPattern=6 4;strokeWidth=2;verticalAlign=top;align=left;" vertex="1">'
         '<mxGeometry x="{x}" y="260" width="260" height="500" as="geometry" /></mxCell>\n')


def stage_groups(xml):
    """Serverless archetype: drop the VPC subtree (VPC, AZs, subnets, IGW, ALB) and add stage groups in the Region."""
    a = xml.index('<diagram name="Architecture"')
    b = xml.index("</diagram>", a)
    page = xml[a:b]
    cells = re.findall(r'(        <mxCell id="([^"]+)" parent="([^"]+)".*?</mxCell>\n)', page, re.S)
    gone = {"vpc"}
    changed = True
    while changed:
        changed = False
        for _, cid, par in cells:
            if par in gone and cid not in gone:
                gone.add(cid)
                changed = True
    for blk, cid, _ in cells:
        if cid in gone:
            page = page.replace(blk, "", 1)
    page = prune_legend(page)
    add = GROUP.format(i="g-compute", l="Compute", x=85) + GROUP.format(i="g-data", l="Data", x=445)
    add += ICON.format(i="fn", p="g-compute", l="Lambda", f="#ED7100", r="lambda", x=70, y=60)
    add += ICON.format(i="ddb", p="g-data", l="DynamoDB", f="#C925D1", r="dynamodb", x=70, y=60)
    add += EDGE.format(i="e-data", s="fn", t="ddb", extra="exitX=1;exitY=0.5;entryX=0;entryY=0.5;")
    page = page.replace("</root>", add + "      </root>", 1)
    return xml[:a] + page + xml[b:]


def run(xml, *args):
    import os
    with tempfile.NamedTemporaryFile("w", suffix=".drawio.xml", delete=False, encoding="utf-8") as f:
        f.write(xml)
        tmp = f.name
    try:
        r = subprocess.run([sys.executable, str(VALIDATOR), tmp, *args], capture_output=True, text=True)
        return r.returncode, r.stdout
    finally:
        os.unlink(tmp)


def main():
    ok = fixture()
    cases = [  # (name, xml, expected substring | None for PASS, extra args)
        ("skeleton passes", SKEL, None, ()),
        ("lane + AZ1/AZ2/AZ3 db edges pass", fixture(2), None, ()),
        ("AZ3 edge passes", fixture(3), None, ()),
        ("D2 dual-lane columns via the wrap rule pass (no lane)", relayout(SKEL, app_w=555), None, ()),
        ("D3 2-icon public subnet via the wrap rule passes", relayout(SKEL, pub_w=380), None, ()),
        ("D3 with the lane block re-based to app_x=455 passes", set_geom(relayout(LANE, pub_w=380), "ecslane", x=1010), None, ()),
        ("2-icon public subnet but containers not re-wrapped", set_geom(SKEL, "pub1", width=380), "app subnet x must be pub_right+40", ()),
        ("firewall column (fw | pub | app | db) via the wrap rule passes", with_fw(ok), None, ()),
        ("firewall column but containers not re-wrapped", with_fw(ok, rewrap=False), "wrap rule", ()),
        ("public subnet not at fw_right+40", with_fw(ok, pub_x=400), "public subnet x must be fw_right+40", ()),
        ("tasks in a node group nested in the lane pass", with_node_group(ok), None, ()),
        ("tasks in a node group outside any lane fail", with_node_group(ok, group_parent="vpc"), "must be children of the lane", ()),
        ("exitY off by 0.005 (>2px jog)", fixture(3, y=f"{exit_y(3) + 0.005:.3f}"), "not straight", ()),
        ("exitY rounded to 2 decimals jogs", fixture(3, y=f"{exit_y(3) + 0.01:.3f}"), "not straight", ()),
        ("lane gaps 27/27 instead of 35/20", set_geom(ok, "ecslane", x=geom("ecslane", ok)[0] - 8, width=geom("ecslane", ok)[2] + 1), "lane gaps", ()),
        ("lane outside app column", set_geom(ok, "ecslane", x=500), "not inside the app-subnet column", ()),
        ("tasks parented to subnet", re.sub(r'(id="ecs[123]" parent=")ecslane"', r'\1app1"', ok), "must be children of the lane", ()),
        ("db subnet not app_right+40", set_geom(ok, "db1", x=geom("db1", ok)[0] + 100), "db subnet x must be app_right+40", ()),
        ("AZ wider than content (old 1640 default)", set_geom(set_geom(set_geom(ok, "az1", width=1640), "az2", width=1640), "az3", width=1640), "wrap rule", ()),
        ("VPC width off", set_geom(ok, "vpc", width=geom("vpc", ok)[2] + 30), "vpc width", ()),
        ("border still 3100", set_geom(ok, "border", width=3100), "border width", ()),
        ("service card row not re-centred", set_geom(ok, "svc-ops", x=geom("svc-ops", ok)[0] + 120), "is not centred", ()),
        ("service card width wrong for its icons", set_geom(ok, "svc-ops", width=600), "w = 68 + 160", ()),
        ("icon misplaced inside a service card", set_geom(ok, "kms", x=400), "x = 72 + 160", ()),
        ("global card not re-centred", set_geom(ok, "glb-global", x=geom("glb-global", ok)[0] + 200), "is not centred", ()),
        ("Architecture legend missing", re.sub(r'        <mxCell id="legend" .*?</mxCell>\n', "", ok, count=1, flags=re.S), "missing legend card", ()),
        ("lane placed before the AZ cells (hidden by subnets)", lane_first(ok), "covers it", ()),
        ("flow VPC box missing", re.sub(r'<mxCell id="f-vpc".*?</mxCell>\n', "", ok, flags=re.S), "missing scope box 'f-vpc'", ()),
        ("flow scope box is a container", re.sub(r'(<mxCell id="f-region".*?style="[^"]*)container=0', r'\1container=1', ok, count=1, flags=re.S), "must be decorative", ()),
        ("flow node parented to a box", ok.replace('id="f-task" parent="1"', 'id="f-task" parent="f-vpc"'), "Flow page is flat", ()),
        ("border not filled white", ok.replace('id="border" parent="1"\n          style="rounded=0;whiteSpace=wrap;html=1;fillColor=#FFFFFF', 'id="border" parent="1"\n          style="rounded=0;whiteSpace=wrap;html=1;fillColor=none', 1), "filled white", ()),
        ("title without 'Architecture Diagram'", ok.replace("PROJECT_NAME Architecture Diagram", "PROJECT_NAME", 1), "Architecture Diagram", ()),
        ("flow title says Architecture Diagram", ok.replace("PROJECT_NAME Flow Diagram", "PROJECT_NAME Architecture Diagram", 1), "Flow Diagram", ()),
        ("flow title metadata missing", ok.replace("Creator: To be filled", ""), "missing 'Creator'", ()),
        ("flow VPC node outside the VPC box", set_geom(ok, "f-task", x=1900), "VPC-bound but sits outside", ()),
        ("Flow nodes at the documented slots pass", with_flow_slots(ok), None, ()),
        ("Flow: S3 dropped inside the VPC box", with_flow_slots(ok, {"fn-s3": (1000, 960)}), "regional service", ()),
        ("Flow: Route 53 inside the Region box", with_flow_slots(ok, {"fn-r53": (900, 910)}), "global service", ()),
        ("Flow: ALB outside the VPC box", with_flow_slots(ok, {"fn-alb": (1820, 430)}), "VPC-bound but sits outside", ()),
        ("blank-box ACM stencil", add_icon(ok, i="acm", p="region", l="ACM", f="#DD344C", r="certificate_manager", x=1500, y=65), "unknown resIcon", ()),
        ("WAF fronting an ALB, regional row, passes", with_regional_waf(ok), None, ()),
        ("WAF with parent=1 fails", add_icon(ok, i="waf", p="1", l="AWS WAF", f="#DD344C", r="waf", x=1300, y=65), "WAF 'waf' has parent '1'", ()),
        ("WAF edge on the Architecture page", with_regional_waf(ok, edge=True), "Flow page only", ()),
        ("VPC re-parented without shifting (drift)", re.sub(r'(<mxCell id="vpc" parent=")region"', r'\1cloud"', ok, count=1), "not visually inside", ()),
        ("KMS in the global band", re.sub(r'(<mxCell id="kms" parent=")svc-ops"', r'\1cloud"', ok, count=1), "regional service", ()),
        ("ALB outside the VPC", re.sub(r'(<mxCell id="alb" parent=")vpc"', r'\1cloud"', ok, count=1), "VPC-bound but sits outside", ()),
        ("IAM inside the Region box", re.sub(r'(<mxCell id="iam" parent=")glb-global"', r'\1region"', ok, count=1), "global service", ()),
    ]
    full = with_example_flow(ok)
    cases += [
        ("worked example Flow page passes", full, None, ()),
        ("extra journey page 'Flow – Batch' passes", extra_page(full, "Flow – Batch"), None, ()),
        ("unknown extra page fails", extra_page(full, "Notes"), "Unexpected page", ()),
        ("steps panel missing", with_example_flow(ok, lambda p: drop_cell(drop_cell(p, "f-steps-1"), "f-steps-2")), "missing steps panel", ()),
        ("legend missing", with_example_flow(ok, lambda p: drop_cell(p, "f-legend")), "missing legend", ()),
        ("edge step not in the panel", with_example_flow(ok, lambda p: p.replace("&gt;O3&lt;/span&gt;&amp;nbsp;decrypt", "&gt;O9&lt;/span&gt;&amp;nbsp;decrypt", 1)), "'O9' (edge 'o3') is missing from the steps panel", ()),
        ("same step on two edges", with_example_flow(ok, lambda p: p.replace("&gt;O3&lt;/span&gt;&amp;nbsp;decrypt", "&gt;O2&lt;/span&gt;&amp;nbsp;decrypt", 1)), "used on two edges", ()),
        ("too few numbered steps", with_example_flow(ok, lambda p: re.sub(r'(<mxCell id="(?!r1"|r2"|f-)[a-z]\d" edge="1".*?value=")[^"]*(")', r"\1\2", p, flags=re.S)), "numbered steps", ()),
        ("edge leaves an icon through its bottom", with_example_flow(ok, lambda p: p.replace("exitX=0;exitY=0.8;", "exitX=0.5;exitY=1;", 1)), "through its bottom", ()),
        ("edge straight through other icons", with_example_flow(ok, lambda p: p.replace("      </root>", EDGE.format(i="bad", s="f-users", t="f-redis", extra="exitX=1;exitY=0.5;entryX=0;entryY=0.5;") + "      </root>", 1)), "runs through", ()),
        ("node outside every track strip", with_example_flow(ok, lambda p: set_geom(p, "f-users", y=40)), "not inside any track strip", ()),
        ("track strip drawn over the nodes", with_example_flow(ok, lambda p: p.replace("</root>", re.search(r'        <mxCell id="f-track-ops".*?</mxCell>\n', p, re.S).group(0) + "      </root>", 1).replace(re.search(r'        <mxCell id="f-track-ops".*?</mxCell>\n', p, re.S).group(0), "", 1)), "must come before", ()),
    ]
    cases += [
        ("serverless stage-group archetype (no VPC) passes", stage_groups(with_example_flow(SKEL)), None, ()),
        ("WAF inside a stage group fails", add_icon(stage_groups(full), i="waf", p="g-compute", l="AWS WAF", f="#DD344C", r="waf", x=70, y=280), "WAF 'waf' has parent 'g-compute'", ()),
    ]
    cases += [
        ("service icon directly in the Region (flat row) fails", add_icon(ok, i="sqs", p="region", l="SQS", f="#E7157B", r="sqs", x=100, y=65), "sits directly in 'region'", ()),
        ("legend made of text glyphs fails", re.sub(r'        <mxCell id="legend-s[^"]*".*?</mxCell>\n', "", ok, flags=re.S), "no line samples", ()),
        ("legend not top right fails", set_geom(ok, "legend", y=2400), "must sit top right", ()),
        ("edge colour outside the palette fails", ok.replace("strokeColor=#7C3AED;exitX=1;exitY=", "strokeColor=#232F3E;exitX=1;exitY=", 1), "not in the semantic palette", ()),
        ("edge without arc jumps fails", ok.replace("rounded=1;jumpStyle=arc;html=1;strokeWidth=3;strokeColor=#7C3AED;exitX=1;exitY=", "rounded=1;html=1;strokeWidth=3;strokeColor=#7C3AED;exitX=1;exitY=", 1), "jumpStyle=arc missing", ()),
        ("Flow tracks in the wrong order fail", with_example_flow(ok, swap_tracks), "order is fixed", ()),
        ("Flow edge without ports fails", with_example_flow(ok, lambda p: p.replace("exitX=1;exitY=0.5;exitDx=0;exitDy=0;entryX=0;entryY=0.5;entryDx=0;entryDy=0;", "", 1)), "no explicit", ()),
        ("steps panel with empty space fails", with_example_flow(ok, lambda p: set_geom(set_geom(p, "f-steps-1", height=900), "f-steps-2", height=900)), "no empty panel space", ()),
        ("steps text longer than one line fails", with_example_flow(ok, lambda p: p.replace("Publishes OrderPlaced after the DB commit.", "Publishes OrderPlaced after the DB commit, including the full order payload and customer metadata.", 1)), "steps panel text too long", ()),
        ("empty space below the steps panel fails", with_example_flow(ok, lambda p: set_geom(p, "f-border", height=geom("f-border", p)[3] + 300)), "empty space below the steps panel", ()),
    ]
    nv = no_entry(SKEL)          # VPC container kept, no IGW/ALB, no ECS tasks
    cases += [
        ("Lambda in region + VPC, nothing VPC-bound (Scenario B)", lambda_in_band(nv), "Scenario B", ()),
        ("Scenario B acknowledged with --allow", lambda_in_band(nv), None, ("--allow", "scenario-b")),
        ("VPC-attached Lambda in a subnet passes", add_icon(nv, i="fn", p="app1", l="Lambda", f="#ED7100", r="lambda", x=90, y=65), None, ()),
        ("NAT Gateway proves the VPC", add_icon(lambda_in_band(nv), i="nat1", p="pub1", l="NAT Gateway", f="#8C4FFF", r="nat_gateway", x=90, y=65), None, ()),
    ]
    bad = 0
    for name, xml, expect, extra in cases:
        code, out = run(xml, *extra)
        good = (code == 0 and out.startswith("PASS")) if expect is None else (code != 0 and expect in out)
        print(("ok   " if good else "FAIL ") + name)
        if not good:
            bad += 1
            print("     validator said:", out.strip()[:500])
    print(f"{len(cases) - bad}/{len(cases)} cases behave")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
