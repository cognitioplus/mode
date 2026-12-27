"""1.9.0 City EOC structure seed (operational file 06): response clusters, contingency plans and their
activation sets, EOC positions, barangay clusters and the EOC reference point.

Sources: Manual Ch.1 v1.3 sec. 6.3 (Figures 1.6-1.7, Table 1.12) and Ch.2 v1.3 sec. 10 (Tables 2.6-2.7); CDRRMC Res. Nos. 2-A and 2-B s. 2021 (contingency plans); EO s. 2022 on the CCCM Team; the KML
supplied for the Manual. Everything here is a draft for the 1-4 December 2026 validation workshop and is
edited in the app afterwards; the seed never overwrites a row once loaded."""

# code, name, national lead, City lead office code, mandate
CLUSTERS = [
    ('FNFI', 'Food and Non-Food Items', 'DSWD', 'CSWDO', 'Prepositioning and distribution of family food packs and non-food items.'),
    ('CCCM', 'Camp Coordination and Camp Management', 'DSWD', 'CSWDO', 'Evacuation centre management; City CCCM Team (EO s. 2022).'),
    ('PROT', 'Protection', 'DSWD', 'CSWDO', 'Protection of women, children, older persons and persons with disability in evacuation.'),
    ('HEALTH', 'Health (medical, nutrition, MHPSS)', 'DOH', 'CHO', 'Medical, public health, nutrition and mental health and psychosocial support.'),
    # Its own City cluster (docs/Ormoc CDRRMO Structure Agreed Understanding.md; Manual Ch.1 v1.3 sec. 6.3.1). DOH AO No. 2020-0032,
    # Annex 3: the City Health Office leads WASH in independent component cities.
    ('WASH', 'Water, Sanitation and Hygiene', 'DOH', 'CHO', 'Safe water, sanitation, hygiene and vector control in evacuation centres and affected barangays.'),
    ('LOG', 'Logistics', 'OCD', 'GSO', 'Warehousing, transport, fuel and supply chain.'),
    ('ETC', 'Emergency Telecommunications', 'OCD / DICT', 'CDRRMO', 'Radio, satellite and data links for the EOC, field teams and barangays.'),
    ('EDUC', 'Education', 'DepEd', 'DEPED-SDO', 'School safety, use of schools as evacuation centres and learning continuity.'),
    ('SRR', 'Search, Rescue and Retrieval', 'AFP', 'CDRRMO', 'CDRRMO rescue team with BFP and partners.'),
    ('LAO', 'Law and Order', 'PNP', 'PNP', 'Security of evacuation centres, traffic and relief convoys.'),
    ('MDM', 'Management of the Dead and Missing', 'DILG', 'CHO', 'MDM cluster protocol (CDRRMC Res. No. 06 s. 2021, to be widened to all hazards).'),
]

MODULES = ['operations', 'planning', 'pdra_aa_desk', 'logistics', 'finance_admin', 'cluster_desks', 'barangay_liaison', 'building_assessment_mdm']
BLUE_MODULES = {'planning', 'pdra_aa_desk', 'logistics'}   # seated from Blue; the rest from Red

# code, title, hazard, scenario, warning time, triggers, status, adopted_ref, adopted_on, valid_until, vault key,
# modules {module: state}, clusters {cluster: state}, min level for everything ('red' unless slow onset)
PLANS = [
    ('CP-FLOOD-LUNOP', 'Enhanced Contingency Plan for flood-affected barangays ("Oplan Lunop")', 'flood',
     'Typhoon with flood and storm surge', '1-3 days (PAGASA)',
     'Blue on forecast landfall; Red at Tropical Cyclone Wind Signal No. 2 or a flood or storm-surge warning. RA 12287 path when the lead time is 72 hours or more.',
     'adopted', 'CDRRMC Res. No. 2-A, s. 2021', '2021-05-03', None, 'cdrrmc-res-2a-2021',
     {m: 'on' for m in MODULES if m != 'building_assessment_mdm'},
     dict(FNFI='on', CCCM='on', PROT='on', HEALTH='on', LOG='on', ETC='on', SRR='on', LAO='on', EDUC='standby', MDM='standby'), 'red'),
    ('CP-EARTHQUAKE', 'Enhanced Contingency Plan for Earthquake (2020-2025)', 'earthquake',
     'Earthquake on the Philippine Fault, with liquefaction, landslides and local tsunami', 'None',
     'Red automatically on strong shaking or a PHIVOLCS bulletin; staff report without being called. Move to the alternate EOC if the primary is damaged.',
     'expired', 'CDRRMC Res. No. 2-B, s. 2021', '2021-05-03', '2025-12-31', 'cdrrmc-res-2b-2021',
     {m: 'on' for m in MODULES if m != 'pdra_aa_desk'},
     dict(SRR='on', HEALTH='on', MDM='on', LOG='on', CCCM='on', FNFI='on', ETC='on', LAO='on', PROT='on', EDUC='standby'), 'red'),
    ('CP-FLASHFLOOD', 'Contingency plan for flash floods (Anilao-Malbasag system)', 'flash_flood',
     'Flash flood', 'Hours', 'Red straight from an orange or red heavy-rainfall warning; usually below the 72-hour declaration floor, so city early action applies.',
     'to_prepare', None, None, None, None,
     dict(operations='on', planning='on', logistics='on', cluster_desks='lead'),
     dict(SRR='lead', CCCM='lead', HEALTH='standby', FNFI='standby'), 'red'),  # 1.33.0: SRR and CCCM lead
    ('CP-LANDSLIDE', 'Contingency plan for landslides in the uplands', 'rain_landslide',
     'Landslide, uplands (rain or earthquake)', 'Hours to none', 'Blue on rainfall thresholds; Red if there are mass casualties or barangays are cut off. The IMT leads on site.',
     'to_prepare', None, None, None, None,
     dict(operations='on', planning='on', logistics='on', cluster_desks='lead'),
     dict(SRR='lead', HEALTH='lead', LOG='standby'), 'red'),
    ('CP-DROUGHT', 'Contingency plan for El Nino / drought', 'drought',
     'El Nino / drought', 'Months', 'White or Blue only; the El Nino Task Force (EO No. 2023-0042) coordinates. No Red.',
     'to_prepare', None, None, None, None,
     dict(planning='on', cluster_desks='lead'), dict(HEALTH='lead', FNFI='standby'), 'blue'),
    ('CP-DISEASE', 'Contingency plan for emerging and re-emerging diseases', None,
     'Disease outbreak', 'Days to weeks', 'Blue; Red at the Health Cluster\'s request. Plan still to be written (CDP PPA 2.15).',
     'to_prepare', None, None, None, None,
     dict(planning='on', logistics='on', finance_admin='on', cluster_desks='lead'), dict(HEALTH='lead', LOG='standby'), 'blue'),
    ('CP-INDUSTRIAL', 'Contingency plan for industrial or geothermal incidents, fire and planned events', 'industrial',
     'Industrial or geothermal incident, fire, planned event', 'None, or scheduled', 'Blue as needed; IMT under CDRRMC Res. No. 09 s. 2024.',
     'to_prepare', None, None, None, None,
     dict(operations='on', planning='on', cluster_desks='lead'), dict(LAO='lead', SRR='lead', HEALTH='standby'), 'red'),
]

# WASH is switched on with Health in every plan, as it was while the two were one cluster.
for _p in PLANS:
    if 'HEALTH' in _p[12]: _p[12]['WASH'] = _p[12]['HEALTH']

# 1.33.0: hazards each plan covers (hazards.code), to suggest a plan for the hazard named when the level is raised.
# Extreme heat and disease have no mapping on purpose (no plan; no biological hazard code).
PLAN_HAZARDS = {
    'CP-FLOOD-LUNOP': ['tropical_cyclone', 'storm_surge', 'flood'],
    'CP-EARTHQUAKE': ['earthquake', 'tsunami'],
    'CP-FLASHFLOOD': ['flash_flood'],
    'CP-LANDSLIDE': ['rain_landslide'],
    'CP-DROUGHT': ['drought'],
    'CP-INDUSTRIAL': ['industrial'],
    'CP-DISEASE': [],
}

# 1.33.0: notes on activation items (plan, kind, item). Flash flood leads are anchored on the CSWD districts and the
# City evacuation centres (CDRRMO "DISTRICT Clusters" and "City Evacuation Center" lists, Nov 2026).
ITEM_NOTES = {
    ('CP-FLASHFLOOD', 'cluster', 'CCCM'): 'Lead. Anchored on the six CSWD districts: each District Camp Coordinator runs the centres in that district. Current City centres: Dolores (District 1), Curva and Margen (District 2), Danhug (District 4). Families move and stay together.',
    ('CP-FLASHFLOOD', 'cluster', 'SRR'): 'Lead. CDRRMO rescue team with BFP and partners, deployed by CSWD district so rescue, transport and centre intake match. Families are moved together.',
}

# code, title, section, min level, cluster
POSITIONS = [
    ('EOC-MGR', 'EOC Manager', 'command', 'blue', None),
    ('CMD-PIO', 'Public Information Officer', 'command_staff', 'red', None),
    ('CMD-LIAISON', 'Liaison Officer', 'command_staff', 'red', None),
    ('CMD-SAFETY', 'Safety Officer', 'command_staff', 'red', None),
    ('OPS-CHIEF', 'Operations Section Chief', 'operations', 'red', None),
    ('PLAN-CHIEF', 'Planning Section Chief', 'planning', 'red', None),
    ('PLAN-SIT', 'Situation Unit (SitReps)', 'planning', 'blue', None),
    ('PLAN-PDRA', 'PDRA and Anticipatory Action Desk', 'planning', 'blue', None),
    ('PLAN-GIS', 'GIS and Information Management (Geo-COP)', 'planning', 'blue', None),
    ('PLAN-DOC', 'Documentation Unit (logbook, decisions, records)', 'planning', 'red', None),
    ('LOG-CHIEF', 'Logistics Section Chief', 'logistics', 'blue', None),
    ('LOG-SUP', 'Supplies and Warehouse', 'logistics', 'red', None),
    ('LOG-TRN', 'Transport and Fuel', 'logistics', 'red', None),
    ('LOG-FAC', 'EOC Facility, Meals and Staff Care', 'logistics', 'red', None),
    ('LOG-COM', 'Communications and Equipment', 'logistics', 'red', None),
    ('FIN-CHIEF', 'Finance and Administration Section Chief', 'finance_admin', 'red', None),
    ('FIN-FUND', 'QRF and Anticipatory Action Fund Tracking', 'finance_admin', 'red', None),
    ('FIN-REC', 'Procurement, Cost and Donation Records', 'finance_admin', 'red', None),
    ('FIN-TIME', 'Staff Time and Personnel', 'finance_admin', 'red', None),
] + [(f'DESK-{c[0]}', f'{c[1]} cluster desk', 'cluster_desk', 'red', c[0]) for c in CLUSTERS] \
  + [(f'BRGY-D{i}', f'Barangay Liaison Desk, cluster D{i}', 'barangay_desk', 'red', None) for i in range(1, 7)]

# Seats at Red: 25 besides the cluster desks, the "about 25 a shift" of Ch.2 sec. 10.1. The Manual gives the total, not a list.
# These follow the unit boxes of Ch.1 Figure 1.6 and the five functions of NDRRMC Memorandum No. 131, s. 2018, sec. 9.3.1; sec. 9.3.3
# leaves the duty composition to the City. Support seats are two deep (two 12-hour shifts, Ch.1 Table 1.12); the rest three deep.
SUPPORT_SEATS = ['PLAN-DOC', 'LOG-SUP', 'LOG-TRN', 'LOG-FAC', 'LOG-COM', 'FIN-FUND', 'FIN-REC', 'FIN-TIME']

# Manual Ch.2 v1.3 Table 2.6: section -> (staffing source, Chapter 2 control). Same text as migration 20261227004200.
STAFFING = {
    'command': ('Designated by competent authority; from the CDRRMO or another qualified official as approved.',
        'Written designation, role profile, authority limits and alternate.'),
    'operations': ('CDRRMO Operations, Training and Field Monitoring Unit and response-agency representatives.',
        'Competency and role-specific job action sheet.'),
    'planning': ('CDRRMO Research and Planning Unit, GIS/ICT and agency information focal persons.',
        'Data access, reporting standards and information-quality requirements.'),
    'logistics': ('CDRRMO support staff and City supply, property, procurement and transport offices.',
        'Clear separation of operational request, procurement, custody and financial approval.'),
    'finance_admin': ('Authorised administrative, budget, accounting and HR personnel.',
        'Maintain lawful approval and transaction controls.'),
    'cluster_desk': ('Focal person of the cluster lead office or partner agency.',
        'Written focal-person designation and alternate; the agency keeps its mandate.'),
    'barangay_desk': ('Barangay cluster coordinator (proposal for validation, Ch.2 sec. 10.2).',
        'Advises only: the evacuation decision stays with the Punong Barangay or the Mayor.'),
}
# The Situation Unit works beside the OpCen, which the Administration and Warning Unit runs (Agreed Understanding; Memo 131 sec. 9.2.3).
STAFFING_BY_CODE = {'PLAN-SIT': 'CDRRMO Research and Planning Unit, with OpCen duty staff of the Administration and Warning Unit.'}
# Who each position reports to (Ch.1 v1.3 Figure 1.6; Ch.2 Table 2.7, condition 3). Cluster desks: no line is drawn.
REPORTS_TO = {
    'CMD-PIO': 'EOC-MGR', 'CMD-LIAISON': 'EOC-MGR', 'CMD-SAFETY': 'EOC-MGR', 'OPS-CHIEF': 'EOC-MGR',
    'PLAN-CHIEF': 'EOC-MGR', 'LOG-CHIEF': 'EOC-MGR', 'FIN-CHIEF': 'EOC-MGR', 'PLAN-SIT': 'PLAN-CHIEF',
    'PLAN-PDRA': 'PLAN-CHIEF', 'PLAN-GIS': 'PLAN-CHIEF', 'PLAN-DOC': 'PLAN-CHIEF',
    'LOG-SUP': 'LOG-CHIEF', 'LOG-TRN': 'LOG-CHIEF', 'LOG-FAC': 'LOG-CHIEF', 'LOG-COM': 'LOG-CHIEF',
    'FIN-FUND': 'FIN-CHIEF', 'FIN-REC': 'FIN-CHIEF', 'FIN-TIME': 'FIN-CHIEF',
    'BRGY-D1': 'PLAN-SIT', 'BRGY-D2': 'PLAN-SIT',
    'BRGY-D3': 'PLAN-SIT', 'BRGY-D4': 'PLAN-SIT', 'BRGY-D5': 'PLAN-SIT', 'BRGY-D6': 'PLAN-SIT',
}

# Barangay clusters from the internal proposal (Manual Ch.2 sec. 10.2). They follow the six CSWD districts, so Lao and San Juan
# stay in D2: the District Camp Coordinators and the flash-flood lead clusters (SRR, CCCM) work by those districts. Pilot: D1 and D3, June-November 2027.
BRGY_CLUSTERS = [
    ('D1', 'East: uplands and city fringe', True), ('D2', 'Western plain', False), ('D3', 'West coast by the poblacion', True),
    ('D4', 'Southeast coast and hills', False), ('D5', 'Northwest', False), ('D6', 'City center', False),
]
BACKUP_COMMS = {'D1': 'Radio or satellite: this cluster can be cut off.'}
# Hazard tags recorded in the proposal (only the tagged barangays are named there). Source noted on each row;
# condition 2 of Table 2.7 replaces them with tags from the updated CDRA.
BRGY_TAGS = {
    'D1': {'landslide': ['Cabaon-an', 'Cabintan', 'Danao', 'Gaas', 'Liberty', 'Milagro', 'Nueva Vista', 'Tongonan']},
    'D2': {'storm_surge': ['San Juan'], 'landslide': ['Domonar', 'Manlilinao', 'San Vicente']},
    'D3': {'flood': ['Linao', 'Naungan', 'Punta', 'Tambulilid'], 'storm_surge': ['Alegria', 'Batuan', 'Linao', 'Naungan', 'Punta']},
    'D4': {'storm_surge': ['Bantigue', 'Camp Downes', 'Can-adieng', 'Danhug', 'Ipil', 'Macabug', 'San Antonio'],
           'landslide': ['Hugpa', 'Mabini', 'Mahayahay', 'Quezon Jr.']},
    'D5': {'landslide': ['Alta Vista']},
    'D6': {'flood': ['North', 'San Isidro'], 'storm_surge': ['East', 'South'], 'landslide': ['Mahayag']},
}
TAG_SOURCE = 'Cluster proposal (CDRRMO internal paper, 2026); replace with the updated CDRA (Manual Ch.2 Table 2.7, condition 2)'

EOC_POINT = dict(code='EOC', name='Ormoc City EOC', kind='eoc', lat=11.01389600057808, lng=124.6042871572453,
                 altitude_m=7.471268260529933,
                 source='KML placemark 0A9E71EA9142E2E2B044 (Google Earth) supplied for MOO development, 6 Nov 2026',
                 note='Initial Geo-COP reference. Not the verified facility footprint; confirm the entrance and building '
                      'by field survey (EOC Module safeguard 1).', vault='eoc-kml')
