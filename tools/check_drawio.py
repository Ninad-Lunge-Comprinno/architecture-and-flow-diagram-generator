#!/usr/bin/env python3
"""Check a generated .drawio.xml for overlaps and routing defects. Standard library only.

    python3 tools/check_drawio.py outputs/<project>/<project>.drawio.xml

Exit code 0 = clean, 1 = problems (one line each, with the cell id and a hint), 2 = the file is not valid XML.
The rules are the ones in .kiro/skills/arch-diagram/references/collision-checks.md:
  every page  : XML parses, no bare &nbsp; / undefined entity, straight segments, no bottom port on an icon,
                one edge per port, no segment through an icon or its label, no shared segment
  Flow pages  : nodes on the grid (>= 280 apart in a row), edge label boxes clear of icons, labels, pills
"""
import re
import sys
import html
import xml.etree.ElementTree as ET

ICON_W = 120
FLOW_LABEL = (-55, 175, 120, 185)   # label zone of a Flow node: x-55 .. x+175, y+120 .. y+185
ARCH_LABEL = (-20, 140, 120, 170)   # label zone of an Architecture icon (18px label, 160 wide)
LABEL_MARGIN = 12


def style(c):
    return dict(p.split('=', 1) for p in (c.get('style') or '').split(';') if '=' in p)


def geo(c):
    g = c.find('mxGeometry')
    return None if g is None else [float(g.get(k, 0)) for k in ('x', 'y', 'width', 'height')]


class Page:
    def __init__(self, diagram):
        self.name = diagram.get('name', '')
        self.flow = self.name.lower().startswith('flow')
        self.cells = {c.get('id'): c for c in diagram.iter('mxCell')}
        self._abs = {}

    def ab(self, i):
        """Absolute box of a vertex (adds the offsets of every container parent)."""
        if i in self._abs:
            return self._abs[i]
        c = self.cells[i]
        b = geo(c)
        p = c.get('parent')
        if b is not None and p in self.cells and p not in ('0', '1') and self.cells[p].get('edge') != '1' \
                and geo(self.cells[p]) is not None:
            pb = self.ab(p)
            b = [b[0] + pb[0], b[1] + pb[1], b[2], b[3]]
        self._abs[i] = b
        return b

    def is_icon(self, i):
        c = self.cells[i]
        s = c.get('style') or ''
        return c.get('vertex') == '1' and ('resIcon' in s or 'shape=image' in s) and 'verticalLabelPosition=bottom' in s

    def icons(self):
        return [i for i in self.cells if self.is_icon(i)]

    def label_zone(self, i):
        x, y, w, h = self.ab(i)
        z = FLOW_LABEL if self.flow else ARCH_LABEL
        return (x + z[0], y + z[2], x + z[1], y + z[3])

    def text_zone(self, i):
        """Where the label text really is: centred under the icon, as wide as its longest line."""
        x, y, w, h = self.ab(i)
        v = html.unescape(self.cells[i].get('value') or '')
        name = re.sub('<[^>]+>', '', (re.search(r'<b>(.*?)</b>', v) or re.search(r'(.*)', v)).group(1))
        sub = re.sub('<[^>]+>', '', v.split('<br>', 1)[1]) if '<br>' in v else ''
        if self.flow:
            tw, th = max(12.5 * len(name), 9.5 * len(sub)), 65
        else:
            tw, th = max(10.5 * len(name), 8 * len(sub)), 50
        cx = x + w / 2
        return (cx - tw / 2, y + h, cx + tw / 2, y + h + th)

    def edges(self):
        return [i for i, c in self.cells.items() if c.get('edge') == '1' and 'legend' not in i
                and c.get('source') in self.cells and c.get('target') in self.cells]

    def path(self, i):
        c = self.cells[i]
        s = style(c)

        def port(n, kx, ky):
            x, y, w, h = self.ab(n)
            return (x + float(s.get(kx, 0.5)) * w, y + float(s.get(ky, 0.5)) * h)
        a = port(c.get('source'), 'exitX', 'exitY')
        z = port(c.get('target'), 'entryX', 'entryY')
        g = c.find('mxGeometry')
        wp = [(float(p.get('x')), float(p.get('y'))) for p in g.iter('mxPoint') if p.get('as') is None] if g is not None else []
        pts = [a, *wp, z]
        if not wp and abs(a[0] - z[0]) > 1 and abs(a[1] - z[1]) > 1:   # draw.io adds one bend
            pts = [a, ((a[0] + z[0]) / 2, a[1]), ((a[0] + z[0]) / 2, z[1]), z]
        return pts


def overlaps(b, o, m=0):
    return b[0] < o[2] + m and b[2] > o[0] - m and b[1] < o[3] + m and b[3] > o[1] - m


def label_text(c):
    v = html.unescape(re.sub('<[^>]+>', '', html.unescape(c.get('value') or '')))
    return v.replace('\xa0', ' ').strip()


def label_box(page, i, gx=None):
    """Return (box, segment) for an edge label at mxGeometry x = gx, following draw.io's placement."""
    c = page.cells[i]
    pts = page.path(i)
    segs = list(zip(pts, pts[1:]))
    lens = [abs(q[0] - p[0]) + abs(q[1] - p[1]) for p, q in segs]
    tot = sum(lens)
    if tot == 0:
        return None, None
    if gx is None:
        g = c.find('mxGeometry')
        gx = float(g.get('x', 0)) if g is not None else 0.0
    pos = (gx + 1) / 2 * tot
    for k, ((p, q), ln) in enumerate(zip(segs, lens)):
        if pos <= ln or k == len(lens) - 1:
            break
        pos -= ln
    f = pos / ln if ln else 0
    lx, ly = p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f
    text = label_text(c)
    phrase = text.split(' ', 1)[1] if ' ' in text else ''
    w, h = 48 + 10 * len(phrase), 32
    return (lx - w / 2, ly - h / 2, lx + w / 2, ly + h / 2), (p, q)


def label_obstacles(page):
    obs = []
    for i in page.icons():
        x, y, w, h = page.ab(i)
        obs.append(('icon ' + i, (x, y, x + w, y + h)))
        obs.append(('label of ' + i, page.label_zone(i)))
    for i, c in page.cells.items():
        b = geo(c)
        if b is None or c.get('edge') == '1':
            continue
        if i.startswith('f-tracklabel-'):
            obs.append(('track pill ' + i, (b[0], b[1], b[0] + b[2], b[1] + b[3])))
        if i in ('f-cloud', 'f-region', 'f-vpc'):
            obs.append(('title of ' + i, (b[0], b[1], b[0] + 420, b[1] + 40)))
    return obs


def inside_segment(box, seg):
    (p, q) = seg
    if abs(p[1] - q[1]) < 1:   # horizontal
        return box[0] >= min(p[0], q[0]) - 0.1 and box[2] <= max(p[0], q[0]) + 0.1
    return box[1] >= min(p[1], q[1]) - 0.1 and box[3] <= max(p[1], q[1]) + 0.1


def check_page(page):
    out = []
    say = lambda m: out.append('[%s] %s' % (page.name, m))
    icons = page.icons()
    # ── edge paths ──
    ports = {}
    hsegs, vsegs = [], []
    for e in page.edges():
        c = page.cells[e]
        s = style(c)
        for n, kx, ky in ((c.get('source'), 'exitX', 'exitY'), (c.get('target'), 'entryX', 'entryY')):
            if s.get(kx) is not None:
                ports.setdefault((n, s.get(kx), s.get(ky)), []).append(e)
            if page.is_icon(n) and s.get(ky) in ('1', '1.0'):
                say('%s: uses the BOTTOM of icon %s (its label is there) - leave from a side, enter a side or the top' % (e, n))
        pts = page.path(e)
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            if abs(x1 - x2) > 1 and abs(y1 - y2) > 1:
                say('%s: segment (%d,%d)->(%d,%d) is not straight - the waypoint does not line up with the port'
                    % (e, x1, y1, x2, y2))
                continue
            if abs(y1 - y2) <= 1:
                hsegs.append((e, y1, min(x1, x2), max(x1, x2)))
            else:
                vsegs.append((e, x1, min(y1, y2), max(y1, y2)))
            for n in icons:
                if n in (c.get('source'), c.get('target')):
                    continue
                x, y, w, h = page.ab(n)
                seg = (min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2))
                if overlaps(seg, (x, y, x + w, y + h)):
                    say('%s: runs through icon %s' % (e, n))
                elif overlaps(seg, page.text_zone(n)):
                    say('%s: runs through the label of %s' % (e, n))
    # ── lines through text: headings, title pills, track pills, AZ labels (not legend / title / notes) ──
    texts = []
    for i, c in page.cells.items():
        st = c.get('style') or ''
        if c.get('vertex') != '1' or i.startswith(('legend', 'f-legend', 'title', 'f-title', 'notes', 'f-steps', 'co-')):
            continue
        is_pill = 'arcSize=50' in st and (i.endswith(('-label', '-pill', '-lbl')) or i.startswith('f-tracklabel'))
        if st.startswith('text;') or is_pill:
            b = page.ab(i)
            if b is not None:
                texts.append((i, (b[0], b[1], b[0] + b[2], b[1] + b[3])))
    for e in page.edges():
        c = page.cells[e]
        pts = page.path(e)
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            seg = (min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2))
            for n, o in texts:
                if n in (c.get('source'), c.get('target')) or page.cells[n].get('parent') in (c.get('source'), c.get('target')):
                    continue
                if overlaps(seg, o):
                    say('%s: runs through the text of %s - move the line or the text' % (e, n))
    for (n, px, py), es in ports.items():
        if len(es) > 1:
            say('%s share one port on %s (%s, %s) - use 0.25 / 0.5 / 0.75' % (' and '.join(es), n, px, py))
    for segs, kind in ((hsegs, 'y'), (vsegs, 'x')):
        for k, (e1, c1, a1, b1) in enumerate(segs):
            for e2, c2, a2, b2 in segs[k + 1:]:
                if e1 != e2 and abs(c1 - c2) < 2 and min(b1, b2) - max(a1, a2) > 2:
                    say('%s and %s run on the same line (%s=%d) - give one its own channel 30 px away' % (e1, e2, kind, c1))
    if not page.flow:
        return out
    # ── Flow: node grid ──
    rows = {}
    for n in icons:
        x, y, w, h = page.ab(n)
        rows.setdefault(round(y), []).append((x, n))
    for y, xs in rows.items():
        xs.sort()
        for (xa, a), (xb, b) in zip(xs, xs[1:]):
            if xb - xa < 280:
                say('nodes %s and %s are %d px apart in row y=%d (grid pitch is 280)' % (a, b, xb - xa, y))
    # ── Flow: labels ──
    obs = label_obstacles(page)
    placed = []
    for e in page.edges():
        if not label_text(page.cells[e]):
            continue
        box, seg = label_box(page, e)
        if box is None:
            continue
        if not inside_segment(box, seg):
            say('%s: label "%s" does not fit on its segment - run tools/place_labels.py, shorten it, or keep the pill only'
                % (e, label_text(page.cells[e])))
        for name, o in obs:
            if overlaps(box, o, LABEL_MARGIN):
                say('%s: label "%s" is within %d px of %s - run tools/place_labels.py'
                    % (e, label_text(page.cells[e]), LABEL_MARGIN, name))
                break
        for e2, b2 in placed:
            if overlaps(box, b2, LABEL_MARGIN):
                say('%s and %s: labels collide' % (e, e2))
        placed.append((e, box))
    return out


def check_entities(raw):
    out = []
    for m in re.finditer(r'&(?!(amp|lt|gt|quot|apos);|#\d+;|#x[0-9a-fA-F]+;)([A-Za-z0-9]+);', raw):
        line = raw.count('\n', 0, m.start()) + 1
        out.append('line %d: bare &%s; is not an XML entity - write &amp;%s;' % (line, m.group(2), m.group(2)))
    return out


def main(argv):
    if len(argv) != 2:
        print(__doc__.strip().splitlines()[2].strip())
        return 2
    raw = open(argv[1], encoding='utf-8').read()
    problems = check_entities(raw)
    try:
        tree = ET.ElementTree(ET.fromstring(raw))
    except ET.ParseError as err:
        print('NOT VALID XML: %s' % err)
        print('\n'.join(problems))
        return 2
    for d in tree.iter('diagram'):
        problems += check_page(Page(d))
    if problems:
        print('\n'.join(problems))
        print('%d problem(s)' % len(problems))
        return 1
    print('clean')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
