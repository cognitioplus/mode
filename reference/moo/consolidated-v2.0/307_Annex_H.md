# Annex H. Communications and Reporting Protocol

This annex sets how messages move between the OpCen, the EOC, the field, barangays, higher offices and the public. The reporting deadlines are **[M]** (RDRRMC VIII Resolution No. 12-006, s. 2023; DILG VIII Memorandum R08-LGCDD-2025-02-26-008). Channel order, notification order and internal cut-offs are **[P]**.

## H.1 Principles

1. One verified picture. Reports go to the OpCen at White and to the EOC Situation Unit at Blue and Red.
2. A message sent is not a message received. Each operational message needs an acknowledgement.
3. Life-safety messages go first, by the fastest working channel, before the record is complete.
4. The official wording of a warning is not changed. Local instructions are added separately and need approval.
5. Tactical orders at the scene pass through the Incident Commander. The EOC link carries information, requests and decisions.

## H.2 Channels and Backup Order

Table H.1 lists the channel types named in the Manual’s sources and a proposed order of use. A backup should not depend on the same network or power source as the channel it replaces. The CDRRMO Head is to set the main and backup channel of each link, including the OpCen to WASAR site link, which SOP GOV-14 leaves open.

**Table H.1**

*Channel Types and Proposed Order of Use*

<!-- table annH-channels w=20,32,30,18 -->
| Channel | Use | Limit to Remember | Standing and Order |
|---|---|---|---|
| Telephone, mobile call, SMS and group chat | Daily contact, alerts and call-out of staff | Fails when telecommunications or power is down. A group-chat “seen” mark is not an acknowledgement | Group chat [E]; first [P] |
| VHF radio | OpCen, field teams and barangays; first backup when mobile service fails | Coverage of all 85 barangays, call signs and net control are not yet tested | [E]; second [P] |
| Satellite | Isolated areas, first the D1 upland cluster; EOC data link | No satellite link was recorded in the assessment; to be acquired or confirmed | [P]; where available |
| Email and internet (MODE) | Reports, forms, maps and formal requests | Needs a second internet path. Offline entries are not yet received by the EOC | Reports by email or MODE [P] |
| Public address and megaphone | Warnings to puroks and evacuation areas | Short range; power needed | [E]; barangay level |
| Barangay relay through officials and BDRRMC | Last-mile warning, welfare checks, and contact when other means fail | Confirm the exact wording passed on | Beside every other channel [P] |
| Cell broadcast, local radio, social media and public display | Public information and approved warnings | Release only approved text. Monitor for errors and rumours | Public channels [P] |
| CDRRMO hotline and feedback desk | Public reports, questions and concerns | Each report is verified before it enters the picture | Incoming channel [P] |

*Note.* The IAT v1.7 criterion B3.1 looks for at least three independent channels. The assessment noted that warnings fail when telecommunications are down.

The OpCen keeps the contact directory: positions, alternates, telephone numbers, radio details and email. It is not printed here. Access is limited to authorised staff, a paper copy stays in the EOC, and failed contacts are corrected in the same shift. Test channels with the communications check in Annex G.

## H.3 Message Format

Table H.2 sets the minimum content of an operational message. Send the life-safety line first. Keep one subject to a message.

**Table H.2**

*Minimum Content of an Operational Message*

<!-- table annH-format w=25,45,30 -->
| Element | Content | Why It Is Needed |
|---|---|---|
| Priority | Life safety, urgent or routine | Sets the order of handling |
| Message number and time | Number, date and 24-hour time | Lets the receiver refer to it |
| From and to | Position, office and place | Shows authority and route |
| Status | Official warning, verified, partner report or unverified; new, updated or cancelled | Prevents rumour passing as fact |
| Content | What, where, when and how many, with the source | Gives the receiver enough to act |
| Action required | Who does what and by when | Separates an instruction from information |
| Reply | Acknowledgement needed; next update due | Closes the loop |

A public warning also states the hazard and area, expected timing and threat level, the people at risk, the protective action, the issuing authority, the time issued and next update, and where to get help. Say clearly whether it is an advisory, a recommendation, an evacuation instruction or a legal order.

## H.4 Acknowledgement Rule

1. The receiver repeats or restates the action, place and time, then gives position and time received.
2. The sender logs the acknowledgement on GOV-F17 for relays or EWR-F03 for warnings.
3. With no acknowledgement in the time set, the sender uses the next channel, then an alternate contact, then the barangay relay or liaison desk.
4. The sender keeps the list of places not yet confirmed and escalates it to the shift lead or EOC Manager until each one confirms.
5. The time allowed before escalation is to be set by the CDRRMO Head. A life-safety message is followed up at once.

## H.5 Reporting Deadlines

Table H.3 gives the regional deadlines by level. The City’s own deadline is the first row in each level. All times are “on or before”.

**Table H.3**

*Reporting Deadlines by Alert Level*

<!-- table annH-deadlines w=16,34,18,18,14 -->
| Level | From and To | Morning | Evening | Standing |
|---|---|---|---|---|
| White | City to Province | 06:00 | 18:00 | [M] |
| White | Province to Region | 07:00 | 19:00 | [M] |
| White | Region to NDRRMC | 08:00 | 20:00 | [M] |
| Blue and Red | City to Province | 09:00 | 19:00 | [M] |
| Blue and Red | Province to Region | 10:00 | 22:00 | [M] |
| Blue and Red | Region to NDRRMC | 12:00 | 24:00 | [M] |
| White | Barangay to OpCen | 05:00 | 17:00 | [P] |
| Blue and Red | Barangay to EOC | 08:00 | 18:00 | [P] |

*Note.* Regional times: Table 3 of the DILG VIII reporting SOP, as reproduced in Chapter 4. Barangay times are the current MODE settings, one hour before the City deadline; the CDRRMO Head confirms or changes them. At Red the City also reports as events require. The harmonised template applies from Blue; pre-disaster reports start when the CDRRMC calls a PDRA. Confirm with DILG VIII that these times remain current.

Send a report on time even when some inputs are missing, and list who has not reported. Do not enter zero for them. Table H.4 lists reports that follow an event and not the clock.

**Table H.4**

*Reports That Follow an Event*

<!-- table annH-other w=32,24,44 -->
| Report | To | When |
|---|---|---|
| Notice of a change of level | Province, OCD VIII, DILG and recipients of the Situation Report | At once after the authorised decision; time logged [P] |
| Terminal report | Province, through the reporting route | After all response and early recovery assistance, including cash assistance, is completed. If the EOC has closed by then, the CDRRMO Head has it sent (SOP 4-08 and 4-09) |
| Request for augmentation (PTN-F03) | Province, copied to OCD VIII where national assets are needed | As soon as the shortfall is confirmed and the City Mayor approves (SOP 8-03) |
| Request concerning a State of Imminent Disaster (GOV-F10) | RDRRMC VIII, through OCD VIII | In time for a declaration with at least three days of lead time. The RDRRMC replies within 24 hours [M] |
| Post-lifting report (GOV-F13) | OCD | Within 45 days from lifting [M] (RA 12287; IRR Rule VI Sec. 1) |

Ormoc is an independent component city. The regional SOP routes LGU reports through the Province. Ask OCD VIII to confirm in writing whether the City reports to the Province, directly to the Region, or to both. Until then, use the Province route and copy OCD VIII.

## H.6 Notification Order for Blue and Red

After the authorised decision, the OpCen and the EOC Manager notify in the order of Table H.5. Work down several lines at once when staff allow. Record each contact on EOC-F01. For a life-threatening event, warnings to barangays and responders do not wait for this list.

**Table H.5**

*Notification Order When the Level Is Raised*

<!-- table annH-notify w=8,46,46 -->
| Order | Blue | Red |
|---|---|---|
| 1 | EOC Manager; CDRRMO Head; City Mayor and Executive Secretary | The same, with the CDRRMC Vice-Chairperson for response where designated |
| 2 | Situation Unit, PDRA and Anticipatory Action Desk, and GIS staff; Logistics lead | All section chiefs and command staff, then the full roster for two 12-hour shifts |
| 3 | Operations, Training and Field Monitoring Unit at the WASAR site: resources on standby (at least 50%) | The same unit: all resources available |
| 4 | Cluster focal persons: on standby | Clusters named in the contingency plan: report to the EOC desk |
| 5 | Six barangay desk coordinators on standby; barangays receive the advisory | Six barangay desks report; all affected barangays acknowledge |
| 6 | Incident Commander or IMT, if one is deployed | Incident Commander or IMT; command post and channel confirmed |
| 7 | Province, OCD VIII and DILG: notice of the level | The same, with the first report time |
| 8 | Hospitals, schools, utilities, port and transport operators at risk | The same, and partners with agreements |
| 9 | Public advisory, once cleared | Public advisory, once cleared; next update time stated |

*Note.* Call the primary, then the first alternate, then the second. Record non-response and the fallback. Resource postures follow the National Disaster Response Plan as restated in RDRRMC VIII Resolution No. 12-006, s. 2023.

## H.7 Clearance of Public Information

Table H.6 shows who supplies and who clears each kind of public message. The Public Information Officer releases only cleared text and records the clearance on EWR-F03 or ER-F04. The City Mayor names the clearing officials in the risk communication plan (SOP 9-05).

**Table H.6**

*Clearance of Public Information*

<!-- table annH-clear w=30,30,40 -->
| Message | Source of Fact | Clearance [P] |
|---|---|---|
| Official warning, relayed in its own words | PAGASA, PHIVOLCS, MGB, NDRRMC or OCD | No clearance needed to relay: it is OpCen duty work and goes out at once, wording unchanged. Any added local instruction needs the official named under SOP GOV-13 |
| Local protective action or advisory | CDRRMO with technical offices | Official named in the approved contingency plan or EOC Executive Order |
| Evacuation instruction | CDRRMC recommendation and authorised order | Authority named by law and City ordinance; text matches the order |
| Suspension of work or classes | Signed City issuance | Official named in Ordinance No. 135, s. 2023, as amended by Ordinance No. 189, s. 2025, and national rules |
| Declaration or lifting | Signed resolution or Executive Order | Office of the City Mayor or Sangguniang Panlungsod, as issuer |
| Dead, missing and injured | Competent office for management of the dead and missing; CHO; PNP | City Mayor or designated spokesperson, after confirmation and after families are informed |
| Service interruption and restoration | Utility or asset owner | Asset owner confirms; Public Information Officer releases |
| Correction of a rumour | Competent source for the subject | Public Information Officer, with the approving authority of the original message |

State what is known, what is not yet known and when the next update comes. Do not guess. Do not name affected persons. Correct an error openly and keep the earlier version on file.

## H.8 When Communications Fail

1. Log the time, link and likely cause on GOV-F17. Tell the EOC Manager or shift lead.
2. Change to the backup channel named for that link. For the OpCen to WASAR site link, follow SOP GOV-14. Announce the change to all stations that can hear.
3. Test contact with the WASAR site, the Incident Command Post, the barangay desks and the Province. List who cannot be reached.
4. Use radio for life-safety traffic and short status reports. Hold routine traffic.
5. Reach silent barangays through neighbouring barangays, officials and teams already in the area. Do not send a team into danger only to collect a report.
6. Treat silence from an exposed barangay as a possible emergency, not as “nothing to report”.
7. Continue on paper forms and offline MODE. Enter and number the records when the link returns. A decision that needs an online authority action in MODE is recorded on GOV-F19 and confirmed later.
8. Ask the Emergency Telecommunications cluster, utilities and, where needed, the Province or OCD VIII for support.
9. Send the scheduled report by any working route. State the outage and the data cut-off.
10. When service returns, test, announce, clear pending traffic, reconcile the logs and record the time restored.

Barangays and field teams should agree beforehand what they do on their own when they cannot reach the EOC. Those instructions belong in each contingency plan. Loss of contact does not transfer legal authority; barangay officials keep the powers they already have.

## H.9 Language and Accessibility

- Write public messages in Ormocanon (Bisaya), with Filipino or English where the audience needs it and Waray where needed.
- Use short sentences and name the place and the action. Avoid unexplained technical terms.
- Give each warning in at least one visual and one audible form.
- Provide Filipino Sign Language for televised or video briefings where available (RA 11106), and captions or text for audio.
- Use large type, plain symbols and text that a screen reader can read.
- Arrange a direct contact for persons who are deaf, blind, living alone or dependent on a carer, through the barangay, PDAO and OSCA. Keep that list with the authorised office.
- Test messages with the people who will use them, and record what changed (SOP 9-04 and 9-09).

## H.10 Radio Discipline

No approved City radio procedure was obtained. The assessment criterion B3.2 asks for call signs, a net-control procedure and coverage of all 85 barangays. The CDRRMO Head, with the Emergency Telecommunications cluster, is to set these under National Telecommunications Commission licences. Until then, only the rules in this annex on message content, acknowledgement and logging apply. The OpCen records a radio net check at each handover (HR-F04).

## H.11 Points for Validation

Table H.7 lists what is still open.

**Table H.7**

*Points for Validation on Communications and Reporting*

<!-- table annH-valid w=10,58,32 -->
| Ref | Point to Settle | Decision Owner |
|---|---|---|
| New | Main and backup channel of each link; time allowed for acknowledgement (SOP GOV-11 and GOV-14) | CDRRMO Head |
| New | Barangay reporting times and the harmonised template now in force | CDRRMO Head; DILG VIII |
| New | Reporting route of an independent component city | OCD VIII; DILG VIII |
| New | Written authority to issue local warnings, by day and by night (SOP GOV-13) | City Mayor |
| New | Radio call signs, net control, licences and coverage test | CDRRMO Head; Emergency Telecommunications cluster |
| New | Designated Public Information Officer, spokesperson and clearing officials | City Mayor |
