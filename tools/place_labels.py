#!/usr/bin/env python3
"""Move Flow-page edge labels along their lines until each one is clear. Standard library only.

    python3 tools/place_labels.py outputs/<project>/<project>.drawio.xml           # fix in place
    python3 tools/place_labels.py outputs/<project>/<project>.drawio.xml --dry-run # only report

For every labelled edge on a Flow page it tries mxGeometry x = current, 0, ±0.025 ... ±0.95 and keeps the first
position where the label box lies inside one segment and is >= 12 px from icons, label zones, track pills,
scope titles and the labels already placed. Labels that fit nowhere are listed: shorten the phrase
(<= 8 characters between neighbouring columns) or keep only the step pill. Run check_drawio.py afterwards.
"""
import re
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, __import__('os').path.dirname(__file__))
from check_drawio import Page, label_box, label_obstacles, label_text, inside_segment, overlaps, LABEL_MARGIN  # noqa: E402


def main(argv):
    if len(argv) < 2:
        print(__doc__.strip().splitlines()[2].strip())
        return 2
    path, dry = argv[1], '--dry-run' in argv
    raw = open(path, encoding='utf-8').read()
    tree = ET.ElementTree(ET.fromstring(raw))
    moves, stuck = [], []
    for d in tree.iter('diagram'):
        page = Page(d)
        if not page.flow:
            continue
        obs = label_obstacles(page)
        placed = []
        for e in page.edges():
            c = page.cells[e]
            if not label_text(c):
                continue
            g = c.find('mxGeometry')
            cur = float(g.get('x', 0)) if g is not None else 0.0
            best = None
            for gx in [cur, 0.0] + sorted((k / 40 for k in range(-38, 39) if k), key=abs):
                box, seg = label_box(page, e, gx)
                if box is None or not inside_segment(box, seg):
                    continue
                if any(overlaps(box, o, LABEL_MARGIN) for _, o in obs) or any(overlaps(box, b, LABEL_MARGIN) for b in placed):
                    continue
                best = (gx, box)
                break
            if best is None:
                stuck.append('[%s] %s: "%s" fits nowhere - shorten the phrase or keep the pill only'
                             % (page.name, e, label_text(c)))
                continue
            placed.append(best[1])
            if abs(best[0] - cur) > 1e-9:
                moves.append((d.get('name'), e, cur, best[0]))
    if not dry:
        for page_name, e, _, gx in moves:
            dm = re.search(r'<diagram[^>]*name="%s".*?</diagram>' % re.escape(page_name), raw, re.S)
            m = re.search(r'<mxCell id="%s"[ >].*?</mxCell>' % re.escape(e), dm.group(0), re.S)
            c = m.group(0)
            tag = re.search(r'<mxGeometry[^>]*>', c).group(0)
            new = re.sub(r' x="[^"]*"', '', tag)
            if abs(gx) > 1e-9:
                new = new.replace('<mxGeometry', '<mxGeometry x="%s"' % round(gx, 3), 1)
            start = dm.start() + m.start()
            raw = raw[:start] + c.replace(tag, new, 1) + raw[start + len(c):]
        open(path, 'w', encoding='utf-8').write(raw)
    for page_name, e, a, b in moves:
        print('[%s] %s: label moved, mxGeometry x %s -> %s' % (page_name, e, a, round(b, 3)))
    print('\n'.join(stuck))
    print('%d moved, %d need a shorter phrase or pill only%s' % (len(moves), len(stuck), ' (dry run)' if dry else ''))
    return 1 if stuck else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
