#!/usr/bin/env python3
"""Draw the organisation and EOC figures of the Consolidated Manual (Draft 2.0) as SVG, then WebP.

Colours follow docs/design-system.md: navy and light blue for structure, orange for what is active or
needs attention, White/Blue/Red only for EOC levels. Text is at least 9 pt when the figure is printed
at full text width on A4. Sources: docs/Ormoc CDRRMO Structure Agreed Understanding.md; NDRRMC
Memorandum No. 131, s. 2018; scripts/eoc_structure_seed.py.

  python3 scripts/manual_figures.py            writes public/library/moo-consolidated-v20/*.webp
Needs rsvg-convert, Pillow and the Poppins and Roboto fonts.
"""
from __future__ import annotations
import subprocess, sys, tempfile
from pathlib import Path
from xml.sax.saxutils import escape
from PIL import Image, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'public' / 'library' / 'moo-consolidated-v20'
sys.path.insert(0, str(ROOT / 'scripts'))
NAVY, SKY, SOFT, ORANGE, INK, MUTED, LINE, PALE = '#0F3D66', '#2F86C8', '#DCEEFB', '#D66812', '#13283D', '#51606E', '#9FB3C6', '#F4F8FC'
OSOFT, WHITE, LBLUE, LRED, GREY = '#FDEBDD', '#FFFFFF', '#1E3FC2', '#B11E16', '#E3EBF2'


def _font(bold):
    out = subprocess.run(['fc-match', '-f', '%{file}', 'Poppins:bold' if bold else 'Poppins:regular'], capture_output=True, text=True).stdout
    return out


_F = {(b, s): None for b in (0, 1) for s in range(1)}


def width(t, size, bold=False):
    k = (bold, size)
    if k not in _F or _F[k] is None:
        _F[k] = ImageFont.truetype(_font(bold), size)
    return _F[k].getlength(t)


def wrap(t, size, w, bold=False):
    lines = []
    for para in t.split('\n'):
        cur = ''
        for word in para.split(' '):
            n = (cur + ' ' + word).strip()
            if width(n, size, bold) <= w or not cur:
                cur = n
            else:
                lines.append(cur); cur = word
        lines.append(cur)
    return lines


class Fig:
    def __init__(s, w, h):
        s.w, s.h, s.b, s.warn = w, h, [], []

    def rect(s, x, y, w, h, fill=WHITE, stroke=NAVY, r=8, sw=2, dash=None):
        s.b.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"' + (f' stroke-dasharray="{dash}"' if dash else '') + '/>')

    def text(s, x, y, t, size=20, fill=INK, bold=False, anchor='middle', italic=False):
        s.b.append(f'<text x="{x}" y="{y}" font-family="Poppins" font-size="{size}" font-weight="{700 if bold else 400}" fill="{fill}" text-anchor="{anchor}"' + (' font-style="italic"' if italic else '') + f'>{escape(t)}</text>')

    def box(s, x, y, w, h, title, body='', fill=WHITE, stroke=NAVY, tc=None, size=20, bsize=None, dash=None, align='middle', sw=2, r=8):
        """Title bold, body below, both wrapped and centred vertically; records an overflow as a warning."""
        s.rect(x, y, w, h, fill, stroke, dash=dash, sw=sw, r=r)
        tc = tc or (WHITE if fill in (NAVY, SKY, LBLUE, LRED, ORANGE) else INK)
        bsize = bsize or size - 2
        tl = wrap(title, size, w - 24, True) if title else []
        bl = wrap(body, bsize, w - 24) if body else []
        lh, bh = size * 1.28, bsize * 1.32
        tot = len(tl) * lh + len(bl) * bh + (5 if tl and bl else 0)
        if tot > h - 8: s.warn.append(f'overflow {tot:.0f}>{h}: {title[:30]}')
        for l in tl + []:
            if width(l, size, True) > w - 12: s.warn.append('wide: ' + l)
        cy = y + (h - tot) / 2 + size * .95
        ax, an = (x + w / 2, 'middle') if align == 'middle' else (x + 14, 'start')
        for l in tl:
            s.text(ax, round(cy, 1), l, size, tc, True, an); cy += lh
        cy += (5 if tl and bl else 0) - (size - bsize) * .9
        for l in bl:
            s.text(ax, round(cy, 1), l, bsize, tc, False, an); cy += bh

    def line(s, pts, color=NAVY, dash=None, arrow=True, both=False, sw=2.6):
        d = 'M' + ' L'.join(f'{x} {y}' for x, y in pts)
        m = {NAVY: 'n', ORANGE: 'o', MUTED: 'm', SKY: 's'}[color]
        s.b.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}"' + (f' stroke-dasharray="{dash}"' if dash else '') + (f' marker-end="url(#a{m})"' if arrow else '') + (f' marker-start="url(#a{m})"' if both else '') + '/>')

    def save(s, name):
        mk = ''.join(f'<marker id="a{k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{c}"/></marker>' for k, c in (('n', NAVY), ('o', ORANGE), ('m', MUTED), ('s', SKY)))
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {s.w} {s.h}" width="{s.w}" height="{s.h}"><defs>{mk}</defs><rect width="100%" height="100%" fill="#fff"/>{"".join(s.b)}</svg>'
        OUT.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / 'f.svg'; p.write_text(svg, encoding='utf-8')
            subprocess.run(['rsvg-convert', '-w', '2000', str(p), '-o', f'{t}/f.png'], check=True)
            Image.open(f'{t}/f.png').convert('RGB').save(OUT / f'{name}.webp', 'WEBP', quality=88, method=6)
        for w in s.warn: print(name, w)


def key(f, y, items, x=30):
    for kind, label in items:
        if kind == 'solid': f.line([(x, y - 6), (x + 50, y - 6)])
        elif kind == 'dash': f.line([(x, y - 6), (x + 50, y - 6)], ORANGE, '7 6')
        f.text(x + 60, y, label, 17, MUTED, anchor='start'); x += 80 + width(label, 17) + 30


def manual_map():
    f = Fig(1400, 800)
    groups = [('Institutional Framework', [('1', 'Legal Mandate, Governance and Accountability'), ('2', 'CDRRMO Structure, Staffing and HR')]),
              ('Operations', [('3', 'Risk Intelligence, Planning and Preparedness'), ('4', 'Early Warning, EOC, Incident Management and Response'), ('5', 'Recovery and Build Back Better'), ('6', 'Financing, Resources and Accountability')]),
              ('Learning and Reach', [('7', 'Monitoring, Evaluation and Improvement'), ('8', 'Stakeholders and Partnerships'), ('9', 'Awareness, Community Resilience and Capacity')]),
              ('Sustainability', [('10', 'Sustainability, Deep Resilience and Recognition')])]
    x = 30; w = 320
    for g, chs in groups:
        f.rect(x, 30, w, 500, PALE, LINE); f.box(x, 30, w, 56, g, fill=NAVY, size=21)
        h = 98
        for i, (n, t) in enumerate(chs):
            y = 102 + i * 106
            f.box(x + 12, y, 52, h, n, fill=ORANGE if n == '4' else SKY, stroke='none', size=24, r=6)
            f.box(x + 66, y, w - 78, h, '', t, stroke=LINE, bsize=18, align='start', r=6)
        x += w + 20
    f.line([(700, 534), (700, 580)], sw=4)
    f.box(30, 586, 820, 92, 'SOP Compendium', 'All procedures in one format: GOV, HR and 3-01 to 10-07', fill=NAVY, size=24, bsize=19)
    f.box(870, 586, 500, 92, 'Annexes A to O', 'Charts, matrices, job sheets, forms, registers', fill=SOFT, size=24, bsize=19)
    f.text(700, 730, 'The chapters set policy, roles and criteria. The SOPs set the steps. The annexes hold the tools and the evidence.', 20, INK)
    f.text(700, 764, 'Chapter 4 is the EOC chapter. In an emergency, start there or at SOP 4-01 to 4-10.', 20, ORANGE, True)
    f.save('manual-map')


def who_does_what():
    f = Fig(1400, 900)
    f.box(60, 30, 560, 110, 'CDRRMC decides policy', 'Chaired by the City Mayor. Approves plans, recommends declarations, coordinates members.', fill=NAVY, size=23, bsize=18)
    f.box(780, 30, 560, 110, 'City Mayor gives executive direction', 'Responsible Official. Acting Department Head of the CDRRMO.', fill=NAVY, size=23, bsize=18)
    f.line([(780, 85), (626, 85)], both=True)
    f.box(30, 250, 420, 150, 'CDRRMO does the work', 'Permanent City office and Council secretariat. Plans, trains, prepares, warns and runs daily DRRM work.', fill=SOFT, size=23, bsize=18)
    f.box(490, 250, 420, 150, 'OpCen watches', 'Open 24 hours. Receives, verifies and relays information and warnings.', fill=SOFT, size=23, bsize=18)
    f.box(950, 250, 420, 150, 'EOC coordinates and supports', 'Activated as needed. Information, resources and decisions across agencies.', fill=OSOFT, stroke=ORANGE, size=23, bsize=18)
    f.line([(240, 144), (240, 246)]); f.line([(1160, 144), (1160, 246)])
    f.line([(454, 325), (486, 325)], both=True); f.line([(914, 325), (946, 325)], ORANGE)
    f.text(930, 232, 'In an emergency the OpCen becomes the EOC', 18, ORANGE, True)
    f.box(30, 530, 420, 150, 'Barangays act first', 'BDRRMCs warn, move and account for families, and report to the City.', size=23, bsize=18)
    f.box(490, 530, 420, 150, 'Response Clusters provide', 'Eleven groups of offices and partners. People, goods and services.', size=23, bsize=18)
    f.box(950, 530, 420, 150, 'ICS commands at the scene', 'The Incident Commander and the Incident Management Team direct on-scene response.', fill=NAVY, size=23, bsize=18)
    f.line([(1050, 404), (1050, 526)], ORANGE, '7 6', both=True); f.text(1066, 472, 'Requests and support', 18, ORANGE, anchor='start')
    f.line([(980, 404), (800, 526)], ORANGE, '7 6', both=True)
    f.line([(240, 526), (600, 404)], ORANGE, '7 6', both=True); f.text(225, 462, 'Reports and warnings', 18, ORANGE)
    f.line([(914, 605), (946, 605)], ORANGE, '7 6'); 
    f.box(30, 740, 1340, 76, '', 'Sector offices and national agencies keep their own mandates. Coordination does not transfer legal authority or command.', fill=PALE, stroke=LINE, bsize=21)
    key(f, 868, [('solid', 'Direction and reporting'), ('dash', 'Coordination, information and support')])
    f.save('who-does-what')


def declaration_paths():
    f = Fig(1400, 860)
    def lane(y, title, sub, steps, fill, tail):
        f.rect(20, y, 1360, 360, PALE, LINE)
        f.text(40, y + 38, title, 25, INK, True, 'start'); f.text(40, y + 68, sub, 18, MUTED, anchor='start')
        n = len(steps); w = (1320 - (n - 1) * 26) / n
        for i, (a, b, dec) in enumerate(steps):
            x = 40 + i * (w + 26)
            f.box(x, y + 90, w, 172, a, b, fill=NAVY if dec else WHITE, size=19, bsize=16)
            if i: f.line([(x - 25, y + 176), (x - 3, y + 176)])
        f.box(40, y + 280, 1320, 62, '', tail, fill=fill, stroke=ORANGE if fill == OSOFT else SKY, bsize=18)
    lane(20, 'Before impact: State of Imminent Disaster', 'RA 12287 and its IRR. Procedure: SOP GOV-05.',
         [('PDRA', 'CDRRMO leads. Severe impact forecast and lead time of at least three days.', 0), ('CDRRMC', 'Reviews the PDRA and requests the regional recommendation.', 0),
          ('RDRRMC VIII', 'Acts on the request within 24 hours.', 0), ('City Mayor declares', 'Executive Order for the areas forecast to be affected.', 1),
          ('Early action', 'Evacuation, prepositioning, protection, assistance.', 0), ('Lifting and report', 'Lifted when the hazard occurs, or by the Mayor. Report within 45 days.', 0)],
         OSOFT, 'Funds: anticipatory action line, up to 10% of the 70% LDRRMF component. Short-lead hazards go to city-level early action, not to a declaration.')
    lane(420, 'After impact: State of Calamity', 'RA 10121 Section 16. Procedure: SOP GOV-04.',
         [('Assessment', 'Barangays and agencies report. The CDRRMO consolidates the RDANA.', 0), ('CDRRMC recommends', 'Weighs the evidence and adopts a recommendation.', 0),
          ('Sangguniang Panlungsod declares', 'By resolution.', 1), ('Implementation', 'Remedial measures, Quick Response Fund, reporting.', 0), ('Lifting', 'CDRRMC recommends, the Sanggunian lifts by resolution.', 0)],
         SOFT, 'Funds: Quick Response Fund, 30% of the LDRRMF. Every resolution that uses it cites the declaration relied on.')
    f.text(700, 826, 'Raising the EOC level is an operational decision. It declares neither state.', 21, ORANGE, True)
    f.save('declaration-paths')


def cdrrmo_structure():
    f = Fig(1400, 800)
    f.box(470, 24, 460, 96, 'City Mayor', 'Acting Department Head', fill=NAVY, size=25, bsize=20)
    f.box(60, 32, 300, 80, 'CDRRMC', 'Policy and oversight', fill=SOFT, size=22, bsize=18); f.line([(364, 72), (466, 72)], both=True)
    f.box(1040, 150, 330, 96, 'Executive Secretary', 'Oversees and coordinates for the Mayor', size=20, bsize=17)
    f.line([(934, 72), (1205, 72), (1205, 146)])
    f.box(410, 236, 580, 100, 'City DRRM Officer', 'Assistant Department Head I. “CDRRMO Head” in this Manual.', fill=NAVY, size=24, bsize=19)
    f.line([(700, 124), (700, 232)]); f.line([(1205, 250), (1205, 286), (994, 286)], ORANGE, '7 6', both=True)
    units = [('Administration and Warning Unit', 'Beside the OpCen', ['Official alerts and intelligence', 'OpCen duty and warning relay', 'Records, finance support, property', 'HR-related and DRR training']),
             ('Operations, Training and Field Monitoring Unit', 'At the WASAR site', ['Rescuers, vehicles, equipment', 'Technical rescue and response training', 'Drills and exercises', 'Field monitoring and reports']),
             ('Research and Planning Unit', 'Serves all units', ['Risk data and GIS', 'DRRM and contingency plans', 'Monitoring and evaluation', 'Assessment and lessons'])]
    f.line([(700, 340), (700, 376)], arrow=False); f.line([(240, 376), (1160, 376)], arrow=False)
    for i, (t, loc, items) in enumerate(units):
        x = 30 + i * 460
        f.line([(x + 210, 376), (x + 210, 402)])
        f.box(x, 406, 420, 84, t, fill=SKY, stroke=SKY, size=21)
        f.rect(x, 490, 420, 176, WHITE, SKY, r=0); f.text(x + 210, 520, loc, 18, ORANGE, True)
        for k, it in enumerate(items): f.text(x + 22, 551 + k * 29, '•  ' + it, 18, INK, anchor='start')
    f.box(30, 694, 1340, 74, '', 'The City EOC is a separate coordination structure, activated when needed. It is not a fourth unit of the Office and does not replace command under ICS.', fill=OSOFT, stroke=ORANGE, bsize=19, dash='8 6')
    f.save('cdrrmo-structure')


def opcen_wasar():
    f = Fig(1400, 620)
    f.box(30, 40, 250, 130, 'Official sources', 'PAGASA, PHIVOLCS, MGB, barangays, 911 and partners', size=20, bsize=17)
    f.box(400, 30, 400, 230, 'OpCen', 'Administration and Warning Unit\n1. Receive and log\n2. Verify the source\n3. Relay to Operations\n4. Update the situation picture', fill=NAVY, size=25, bsize=19)
    f.box(970, 30, 400, 230, 'WASAR site', 'Operations, Training and Field Monitoring Unit\n1. Acknowledge the relay\n2. Ready or deploy the team\n3. Report from the field', fill=SKY, stroke=SKY, size=25, bsize=19)
    f.line([(284, 105), (396, 105)]); 
    f.line([(804, 90), (966, 90)]); f.text(885, 78, 'Alert', 18, INK, True); f.text(885, 116, 'GOV-11', 16, MUTED)
    f.line([(966, 200), (804, 200)], SKY); f.text(885, 188, 'Field report', 18, INK, True); f.text(885, 226, 'GOV-12', 16, MUTED)
    f.line([(600, 264), (600, 330), (1170, 330), (1170, 264)], ORANGE, '7 6', both=True); f.text(885, 320, 'Backup channel if the main link fails: GOV-14', 18, ORANGE, True)
    f.line([(520, 264), (520, 396)]); 
    f.box(330, 400, 440, 150, 'Authority to warn and deploy', 'Officials named for day and for night. Decision recorded before the order is sent: GOV-13.', size=20, bsize=17, fill=SOFT)
    f.box(930, 400, 440, 150, 'One training plan', 'Administration and Warning keeps the plan and records. Operations leads technical training: GOV-15.', size=20, bsize=17, fill=SOFT)
    f.box(30, 400, 250, 150, 'No acknowledgement?', 'Escalate to the CDRRMO Head.', size=20, bsize=17, fill=OSOFT, stroke=ORANGE)
    f.line([(400, 220), (155, 220), (155, 396)], ORANGE)
    f.text(700, 596, 'Time limits and the backup channel are to be set by the CDRRMO Head.', 18, MUTED)
    f.save('opcen-wasar')


def eoc_structure():
    f = Fig(1400, 1080)
    f.box(430, 20, 540, 78, 'City Mayor and CDRRMC', 'Responsible Official and policy decisions', fill=SOFT, size=22, bsize=18)
    f.box(520, 142, 360, 84, 'EOC Manager', 'Management function', fill=NAVY, size=25, bsize=18); f.line([(700, 102), (700, 138)])
    for i, t in enumerate(['Public Information Officer', 'Liaison Officer', 'Safety Officer']):
        f.box(1010, 122 + i * 48, 360, 42, t, size=18, r=5)
    f.line([(884, 184), (1006, 184)]); f.text(945, 172, 'Command staff', 15, MUTED)
    f.line([(700, 230), (700, 286)], arrow=False); f.line([(185, 286), (1215, 286)], arrow=False)
    secs = [('Operations', 'Operations Section Chief', ['Multi-agency coordination', '   in support of response', 'Links the cluster desks', '   and the IMT']),
            ('Planning', 'Planning Section Chief', ['Situation Unit (SitReps)', 'PDRA and Anticipatory', '   Action Desk', 'GIS and Geo-COP', 'Documentation Unit', 'Barangay Liaison Desk:', '   six desks, D1 to D6']),
            ('Logistics', 'Logistics Section Chief', ['Supplies and Warehouse', 'Transport and Fuel', 'Facility, Meals and', '   Staff Care', 'Communications and', '   Equipment']),
            ('Finance and Administration', 'Finance and Admin. Section Chief', ['QRF and Anticipatory', '   Action Fund Tracking', 'Procurement, Cost and', '   Donation Records', 'Staff Time and Personnel'])]
    for i, (t, chief, items) in enumerate(secs):
        x = 20 + i * 345
        f.line([(x + 165, 286), (x + 165, 312)])
        f.box(x, 316, 325, 66, t, fill=SKY, stroke=SKY, size=21)
        f.rect(x, 382, 325, 262, WHITE, SKY, r=0); f.text(x + 162, 414, chief, 17, INK, True)
        for k, it in enumerate(items):
            sub = it.startswith('   '); f.text(x + (38 if sub else 20), 446 + k * 27, it.strip() if sub else '•  ' + it, 18, INK, anchor='start')
    f.rect(20, 690, 1015, 218, PALE, NAVY); f.text(528, 722, 'Cluster desks: only the clusters the event needs', 20, INK, True)
    cl = ['Food and Non-Food Items', 'Camp Coordination', 'Protection', 'Health', 'WASH', 'Logistics', 'Emergency Telecoms', 'Education', 'Search and Rescue', 'Law and Order', 'Dead and Missing']
    for k, c in enumerate(cl):
        cx, cy = 34 + (k % 4) * 249, 740 + (k // 4) * 54
        f.box(cx, cy, 239, 46, '', c, stroke=LINE, bsize=16, r=5)
    f.line([(182, 648), (182, 686)], both=True)
    f.box(1085, 690, 295, 218, 'Incident Commander and IMT', 'Command on scene, from an Incident Command Post that is not co-located with the EOC', fill=OSOFT, stroke=ORANGE, size=20, bsize=17)
    f.line([(1039, 800), (1081, 800)], ORANGE, '7 6', both=True)
    f.box(20, 936, 1360, 62, '', 'Seats at Red: 25 a shift (19 in the sections and command, 6 barangay desks), plus the cluster desks activated.', fill=SOFT, stroke=LINE, bsize=19)
    key(f, 1046, [('solid', 'Reporting'), ('dash', 'Coordination and support only: the EOC does not command field operations')])
    f.save('eoc-structure')


def activation_flow():
    f = Fig(1400, 900)
    st = [('1  Trigger', 'Threat, planned event, incident, request for support, or direction of the Responsible Official', 0), ('2  Recommend', 'CDRRMO Head or OpCen, with the PDRA where time allows', 0), ('3  Decide the level', 'Official named in the EOC Executive Order', 1), ('4  Notify', 'Positions, clusters, barangays, Province', 0),
          ('5  Staff and open', 'Check-in, systems, first briefing', 0), ('6  Operate', 'Briefings, SitReps, resources, decisions', 0), ('7  Review the level', 'Raise, hold or lower at each review', 1), ('8  Stand down', 'Handover, records, after-action review', 0)]
    for i, (a, b, d) in enumerate(st):
        r, c = i // 4, i % 4
        x = 20 + (c if r == 0 else 3 - c) * 345; y = 30 + r * 215
        f.box(x, y, 325, 160, a, b, fill=NAVY if d else WHITE, size=22, bsize=18)
        if i in (1, 2, 3): f.line([(x - 19, y + 80), (x - 3, y + 80)])
        if i in (5, 6, 7): f.line([(x + 344, y + 80), (x + 328, y + 80)])
    f.line([(1217, 194), (1217, 241)])
    f.line([(527, 241), (527, 218), (870, 218), (870, 194)], ORANGE, '7 6'); f.text(700, 212, 'Change of level', 17, ORANGE, True)
    y = 440
    lv = [('WHITE', 'Normal monitoring', 'OpCen duty team, two a shift. EOC Manager on call.', 'Routine monitoring and advisories', WHITE, INK), ('BLUE', 'Partial activation', 'EOC Manager, Planning, PDRA desk, GIS and Logistics lead seated. Clusters and barangay desks on standby.', 'At least 50% of resources on standby', LBLUE, WHITE),
          ('RED', 'Full activation', 'All functions, command staff, needed cluster desks and six barangay desks. Two 12-hour shifts.', 'All resources available', LRED, WHITE)]
    for i, (n, t, w1, w2, fc, tc) in enumerate(lv):
        yy = y + i * 126
        f.box(20, yy, 230, 112, n, t, fill=fc, tc=tc, stroke=INK if n == 'WHITE' else fc, size=26, bsize=18)
        f.box(262, yy, 700, 112, '', w1, stroke=LINE, bsize=20, align='start'); f.box(974, yy, 406, 112, '', w2, stroke=LINE, bsize=20)
    f.text(700, 856, 'A level is an operating posture. It is not a hazard threshold and it does not declare a State of Calamity or of Imminent Disaster.', 18, ORANGE, True)
    f.save('eoc-activation-flow')


def scenario_modules():
    from eoc_structure_seed import PLANS, MODULES, CLUSTERS
    f = Fig(1400, 1000)
    cols = [('operations', 'Oper-\nations'), ('planning', 'Planning'), ('pdra_aa_desk', 'PDRA\nand AA'), ('logistics', 'Logis-\ntics'), ('finance_admin', 'Finance\nAdmin.'), ('barangay_liaison', 'Barangay\ndesks'), ('building_assessment_mdm', 'Building\nand MDM')]
    cn = [c[0] for c in CLUSTERS]; lab = dict(FNFI='FNFI', CCCM='CCCM', PROT='Protec.', HEALTH='Health', WASH='WASH', LOG='Logist.', ETC='Telecom', EDUC='Educ.', SRR='SRR', LAO='Law', MDM='MDM')
    x0, w1, w2, y0, h = 300, 66, 56, 182, 92
    f.text(x0 + 7 * w1 / 2, 30, 'EOC modules', 20, INK, True); xc = x0 + 7 * w1 + 14; f.text(xc + 11 * w2 / 2, 30, 'Response clusters', 20, INK, True)
    def vtext(x, y, t):
        f.b.append(f'<text transform="translate({x},{y}) rotate(-60)" font-family="Poppins" font-size="17" fill="{INK}">{escape(t)}</text>')
    for i, (_, t) in enumerate(cols): vtext(x0 + i * w1 + 36, 174, t.replace('-\n', '').replace('\n', ' '))
    for i, c in enumerate(cn): vtext(xc + i * w2 + 32, 174, lab[c])
    col = {'on': (NAVY, 'On', WHITE), 'lead': (ORANGE, 'Lead', WHITE), 'standby': (SOFT, 'Stby', INK)}
    names = {'CP-FLOOD-LUNOP': 'Typhoon with flood and storm surge', 'CP-EARTHQUAKE': 'Earthquake', 'CP-FLASHFLOOD': 'Flash flood', 'CP-LANDSLIDE': 'Landslide, uplands', 'CP-DROUGHT': 'El Niño or drought', 'CP-DISEASE': 'Disease outbreak', 'CP-INDUSTRIAL': 'Industrial incident, fire, planned event'}
    st = dict(adopted='Plan adopted 2021', expired='Plan covered 2020–2025', to_prepare='Plan to prepare')
    for r, p in enumerate(PLANS):
        y = y0 + r * h
        f.box(10, y, 280, h - 8, names[p[0]], st[p[6]], stroke=LINE, size=17, bsize=15, align='start', r=5)
        for i, (m, _) in enumerate(cols):
            s_ = p[11].get(m); a = col.get(s_, (WHITE, '', INK)); f.box(x0 + i * w1, y, w1 - 6, h - 8, '', a[1], fill=a[0], stroke=LINE if not s_ or s_ == 'standby' else a[0], tc=a[2], bsize=16, r=5)
        for i, c in enumerate(cn):
            s_ = p[12].get(c); a = col.get(s_, (WHITE, '', INK)); f.box(xc + i * w2, y, w2 - 5, h - 8, '', a[1], fill=a[0], stroke=LINE if not s_ or s_ == 'standby' else a[0], tc=a[2], bsize=15, r=5)
    yy = y0 + 7 * h + 40
    x = 20
    for k, t in (('on', 'On: seated'), ('lead', 'Lead: leads this scenario'), ('standby', 'Standby: on call')):
        f.rect(x, yy, 40, 26, col[k][0], LINE, r=4); f.text(x + 50, yy + 20, t, 18, INK, anchor='start'); x += 100 + width(t, 18)
    f.text(20, yy + 66, 'FNFI: food and non-food items. CCCM: camp coordination and camp management. SRR: search, rescue and retrieval. MDM: management of the dead and missing.', 16, MUTED, anchor='start')
    f.text(20, yy + 94, 'Proposed activation sets. Each approved contingency plan fixes its own triggers and set.', 16, ORANGE, True, 'start')
    f.save('scenario-modules')


def resource_flow():
    f = Fig(1400, 660)
    f.box(20, 60, 290, 190, 'Incident Management Team', 'Resource employer. States what is needed, where, when and how urgent.', fill=OSOFT, stroke=ORANGE, size=21, bsize=17)
    f.box(440, 30, 480, 250, 'EOC', 'Operations and Logistics\n1. Log and number the request\n2. Check it is complete\n3. Set priority\n4. Match to a cluster or City stock\n5. Track until closed', fill=NAVY, size=25, bsize=19)
    f.box(1050, 60, 330, 190, 'Response Cluster', 'Resource provider. Accepts, assigns and sends people, goods or services.', fill=SKY, stroke=SKY, size=21, bsize=17)
    f.line([(314, 120), (436, 120)]); f.text(375, 106, 'Request', 17, INK, True)
    f.line([(436, 200), (314, 200)], ORANGE, '7 6'); f.text(375, 226, 'Status', 17, ORANGE, True)
    f.line([(924, 120), (1046, 120)]); f.text(985, 106, 'Tasking', 17, INK, True)
    f.line([(1046, 200), (924, 200)], ORANGE, '7 6'); f.text(985, 226, 'Status', 17, ORANGE, True)
    f.line([(1215, 254), (1215, 330), (165, 330), (165, 254)]); f.text(362, 320, 'Resource arrives, checks in', 18, INK, True)
    f.box(20, 390, 640, 130, 'Cannot be met by the City', 'The EOC Manager sends a formal request to a mutual-aid partner, the Province or RDRRMC VIII: SOP 8-02 and 8-03.', fill=OSOFT, stroke=ORANGE, size=21, bsize=18)
    f.box(740, 390, 640, 130, 'Needs money or procurement', 'Finance and Administration checks the fund and the legal ground first: SOP 6-04, 6-05 and 6-07.', fill=SOFT, stroke=SKY, size=21, bsize=18)
    f.line([(560, 284), (560, 386)], ORANGE); f.line([(820, 284), (820, 386)])
    f.box(20, 556, 1360, 70, '', 'One request, one number, one status until it is delivered, returned or declined with a reason. Procedure: SOP 4-07.', fill=PALE, stroke=LINE, bsize=20)
    f.save('resource-request-flow')


def warning_chain():
    f = Fig(1400, 640)
    st = [('1  Monitor', 'OpCen duty officer', 'Warning receipt log'), ('2  Verify', 'OpCen duty officer, with the source agency', 'Verification record'), ('3  Interpret', 'Research and Planning, with sector offices', 'Impact note or PDRA'), ('4  Decide', 'Official named in law, the EOC EO or the plan', 'Decision record'),
          ('5  Disseminate', 'Administration and Warning, with public information', 'Message and acknowledgements'), ('6  Act', 'Lead office, barangay or Incident Commander', 'Action status'), ('7  Coordinate', 'EOC, when activated', 'SitRep and requests'), ('8  Learn', 'CDRRMO with all offices', 'After-action review')]
    for i, (a, b, c) in enumerate(st):
        r, k = i // 4, i % 4; x = 20 + (k if r == 0 else 3 - k) * 345; y = 24 + r * 250
        f.box(x, y, 325, 128, a, b, fill=NAVY if i == 3 else WHITE, size=22, bsize=18); f.box(x, y + 128, 325, 56, '', c, fill=SOFT, bsize=17, r=4)
        if i in (1, 2, 3): f.line([(x - 19, y + 64), (x - 3, y + 64)])
        if i in (5, 6, 7): f.line([(x + 344, y + 64), (x + 328, y + 64)])
    f.line([(1217, 212), (1217, 270)]); f.line([(182, 270), (182, 212)], ORANGE, '7 6')
    f.text(200, 248, 'Lessons change sources, triggers and messages', 17, ORANGE, True, 'start')
    f.box(20, 500, 1360, 62, '', 'The agency’s own wording is kept. A message sent is not proof that people received or understood it: acknowledgement is recorded.', fill=OSOFT, stroke=ORANGE, bsize=19)
    f.text(700, 604, 'The blue panel under each stage names its record.', 17, MUTED)
    f.save('warning-chain')


def risk_layering():
    f = Fig(1400, 640)
    L = [('National funds, contingent credit, partners and ODA', 'Rare, catastrophic events beyond City capacity', NAVY, 700), ('Insurance of public assets (GSIS) and PSF proposals', 'Damage to buildings, equipment and early-warning systems', SKY, 850), ('Anticipatory action line, Special Trust Fund, pre-arranged supply', 'Imminent events: act before impact', SOFT, 1000), ('Quick Response Fund and the 70% component', 'Frequent, smaller events and preparedness', PALE, 1150)]
    for i, (a, b, c, w) in enumerate(L): f.box(600 - w / 2, 40 + i * 132, w, 114, a, b, fill=c, size=22, bsize=19, stroke=NAVY if c in (SOFT, PALE) else c)
    f.line([(1270, 560), (1270, 50)], ORANGE, sw=4); f.text(1262, 600, 'Severity rises, frequency falls', 18, ORANGE, True)
    f.save('risk-layering')


if __name__ == '__main__':
    for fn in (manual_map, who_does_what, declaration_paths, cdrrmo_structure, opcen_wasar, eoc_structure, activation_flow, scenario_modules, resource_flow, warning_chain, risk_layering):
        fn()
    print(*(f'{p.name} {p.stat().st_size // 1024} KB' for p in sorted(OUT.glob('*.webp'))), sep='\n')


# Library images whose printed text cites a section number of Draft 1.0: the line is repainted, the rest is untouched.
PATCHES = [('fig-88', (0, 584, 1400, 622), 'The assessment (IAT) adds the Institutional Maturity Index as the measure of the CDRRMO and the EOC themselves', '#C05A0E', '#FFFFFF', False),
           ('fig-90', (0, 486, 1400, 526), 'Not effective: the finding is reopened with a new cause analysis. Opening an action is never closure.', '#C05A0E', '#FFFFFF', False),
           ('fig-101', (300, 272, 1100, 312), 'Recognition as evidence, not the goal: Gawad KALASAG, SGLG', NAVY, None, True)]


def patch_library_images():
    from PIL import ImageDraw
    for name, box, text, colour, bg, bold in PATCHES:
        im = Image.open(ROOT / 'public' / 'library' / 'moo-consolidated' / f'{name}.webp').convert('RGB'); d = ImageDraw.Draw(im)
        x0, y0, x1, y1 = box; d.rectangle(box, fill=bg or im.getpixel((x0 + 8, y0 + 8)))
        f = ImageFont.truetype(_font(bold), 19); w = f.getlength(text)
        d.text(((x0 + x1 - w) / 2, (y0 + y1) / 2 - 13), text, font=f, fill=colour); im.save(OUT / f'{name}.webp', 'WEBP', quality=90, method=6)


if __name__ == '__main__':
    patch_library_images()
