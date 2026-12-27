-- =============================================================================
-- Chapter 2 v1.3 (12 Nov 2026 draft): EOC staffing interface and designation register.
--
-- Brings the EOC structure of 20261106001800 in line with the Manual, Chapter 2 v1.3 sec. 10, 11.2, 15.4,
-- Table 2.6, Table 2.7 and Annex 2-D, and Chapter 1 v1.3 Figure 1.6 (reporting lines) and Table 1.12.
--   1. EOC positions: who each reports to, where its staff come from and what Chapter 2 requires for it.
--   2. Designations: source of the person, the written designation, training and availability (Annex 2-D).
--   3. v_eoc_depth: adds those fields, three_deep and written (designations with a written reference).
--   4. Barangay clusters: backup reporting channel for a cluster that can be cut off (sec. 10.2), and all 85 barangays in
--      their cluster. Before, only the 35 barangays named with a hazard tag were in one, so the Barangay Liaison Desk
--      did not count the other 50 as silent.
--   5. WASH is its own City cluster, split from Health.
--   6. The seats at Red: 25 a shift besides the cluster desks.
-- Decisions and their sources:
--   WASH: docs/Ormoc CDRRMO Structure Agreed Understanding.md and Manual Ch.1 v1.3 sec. 6.3.1 list it separately. Nationally it is a
--     sub-cluster of Health (NDCC MC No. 12, s. 2008 as carried in the NDRP); DOH AO No. 2020-0032, Annex 3 has the City Health
--     Office lead it in independent component cities. So: its own cluster and desk, same lead office, on whenever Health is.
--   Seats: Ch.2 sec. 10.1 gives "about 25" without a list. The 17 positions already here plus the unit boxes of Ch.1 Figure 1.6
--     and a documentation unit make 25. NDRRMC Memorandum No. 131, s. 2018 sec. 9.3.1-9.3.3 sets five functions, no number, and
--     leaves the duty composition to the City. Proposed until the EOC Executive Order adopts it.
--   Lao and San Juan stay in D2 (Table 2.7 condition 1 gives the move as an option only): the six clusters are the six CSWD
--     districts, and the District Camp Coordinators and flash-flood lead clusters work by those districts.
-- Hazard tags still wait for the updated CDRA (Table 2.7, condition 2).
-- The cluster desks have no reports_to: Figure 1.6 draws no reporting line for them.
--
-- Supports MR-07, MR-08, MR-09, MR-11. Indicators B4.1, B4.2, B4.4, B5.2.
-- Text already edited in the database is kept. Safe to run again.
-- =============================================================================

-- ---------------------------------------------------------------- 1. EOC positions
alter table public.eoc_positions add column if not exists reports_to text references public.eoc_positions(code) on update cascade;
alter table public.eoc_positions add column if not exists staffing_source text;
alter table public.eoc_positions add column if not exists designation_control text;
alter table public.eoc_positions drop constraint if exists eoc_positions_reports_to_chk;
alter table public.eoc_positions add constraint eoc_positions_reports_to_chk check (reports_to is null or reports_to <> code);

comment on column public.eoc_positions.reports_to is 'EOC position this one reports to (Manual Ch.1 Figure 1.6; Ch.2 Table 2.7 condition 3).';
comment on column public.eoc_positions.staffing_source is 'Where the staff come from (Manual Ch.2 Table 2.6).';
comment on column public.eoc_positions.designation_control is 'What Chapter 2 requires for this role (Manual Ch.2 Table 2.6).';

-- The support seats at Red (see the header). A new database gets them from operational file 06.
insert into public.eoc_positions (id, code, title, section, min_level, required_depth, reports_to)
select v.id, v.code, v.title, v.section, 'red', 2, v.boss
  from (values
    ('a3c2bd48-02f8-5827-aacf-32c0eb006d1d'::uuid, 'PLAN-DOC', 'Documentation Unit (logbook, decisions, records)', 'planning', 'PLAN-CHIEF'),
    ('3b872e66-8d74-50f7-9684-e3c6f2503c7f'::uuid, 'LOG-SUP', 'Supplies and Warehouse', 'logistics', 'LOG-CHIEF'),
    ('9621b939-6a5d-5c90-b5a8-58e06eccda0c'::uuid, 'LOG-TRN', 'Transport and Fuel', 'logistics', 'LOG-CHIEF'),
    ('5c046ae8-560f-52f8-b475-5221c32ebbe1'::uuid, 'LOG-FAC', 'EOC Facility, Meals and Staff Care', 'logistics', 'LOG-CHIEF'),
    ('456eb23a-1a64-518e-8c75-5ecf32fa251a'::uuid, 'LOG-COM', 'Communications and Equipment', 'logistics', 'LOG-CHIEF'),
    ('2aa024fa-39a1-51a3-a68e-d4b4fc8bc018'::uuid, 'FIN-FUND', 'QRF and Anticipatory Action Fund Tracking', 'finance_admin', 'FIN-CHIEF'),
    ('0a364a5c-3c4a-5d87-a5e2-b73f0059cabe'::uuid, 'FIN-REC', 'Procurement, Cost and Donation Records', 'finance_admin', 'FIN-CHIEF'),
    ('5274453b-6bc9-59b0-967c-f132e6548c7b'::uuid, 'FIN-TIME', 'Staff Time and Personnel', 'finance_admin', 'FIN-CHIEF')
  ) as v(id, code, title, section, boss)
 where exists (select 1 from public.eoc_positions b where b.code = v.boss)
on conflict (code) do nothing;

update public.eoc_positions p set reports_to = v.boss
  from (values ('CMD-PIO','EOC-MGR'), ('CMD-LIAISON','EOC-MGR'), ('CMD-SAFETY','EOC-MGR'),
               ('OPS-CHIEF','EOC-MGR'), ('PLAN-CHIEF','EOC-MGR'), ('LOG-CHIEF','EOC-MGR'), ('FIN-CHIEF','EOC-MGR'),
               ('PLAN-SIT','PLAN-CHIEF'), ('PLAN-PDRA','PLAN-CHIEF'), ('PLAN-GIS','PLAN-CHIEF'),
               ('BRGY-D1','PLAN-SIT'), ('BRGY-D2','PLAN-SIT'), ('BRGY-D3','PLAN-SIT'),
               ('BRGY-D4','PLAN-SIT'), ('BRGY-D5','PLAN-SIT'), ('BRGY-D6','PLAN-SIT')) as v(code, boss)
 where p.code = v.code and p.reports_to is null and exists (select 1 from public.eoc_positions b where b.code = v.boss);

update public.eoc_positions set staffing_source = 'CDRRMO Research and Planning Unit, with OpCen duty staff of the Administration and Warning Unit.'
 where code = 'PLAN-SIT' and staffing_source is null;

update public.eoc_positions p
   set staffing_source = coalesce(p.staffing_source, v.source), designation_control = coalesce(p.designation_control, v.control)
  from (values
    ('command', 'Designated by competent authority; from the CDRRMO or another qualified official as approved.',
                'Written designation, role profile, authority limits and alternate.'),
    ('operations', 'CDRRMO Operations, Training and Field Monitoring Unit and response-agency representatives.',
                   'Competency and role-specific job action sheet.'),
    ('planning', 'CDRRMO Research and Planning Unit, GIS/ICT and agency information focal persons.',
                 'Data access, reporting standards and information-quality requirements.'),
    ('logistics', 'CDRRMO support staff and City supply, property, procurement and transport offices.',
                  'Clear separation of operational request, procurement, custody and financial approval.'),
    ('finance_admin', 'Authorised administrative, budget, accounting and HR personnel.',
                      'Maintain lawful approval and transaction controls.'),
    ('cluster_desk', 'Focal person of the cluster lead office or partner agency.',
                     'Written focal-person designation and alternate; the agency keeps its mandate.'),
    ('barangay_desk', 'Barangay cluster coordinator (proposal for validation, Ch.2 sec. 10.2).',
                      'Advises only: the evacuation decision stays with the Punong Barangay or the Mayor.')
  ) as v(section, source, control)
 where p.section = v.section and (p.staffing_source is null or p.designation_control is null);

-- ---------------------------------------------------------------- 2. designation register (Annex 2-D)
alter table public.eoc_designations add column if not exists staff_source text;
alter table public.eoc_designations add column if not exists designation_ref text;
alter table public.eoc_designations add column if not exists training text;
alter table public.eoc_designations add column if not exists availability text;
alter table public.eoc_designations drop constraint if exists eoc_designations_ch2_chk;
alter table public.eoc_designations add constraint eoc_designations_ch2_chk check (
  (staff_source is null or staff_source in ('cdrrmo','city_augmentee','partner_agency','barangay_coordinator'))
  and coalesce(length(designation_ref), 0) <= 160 and coalesce(length(training), 0) <= 300 and coalesce(length(availability), 0) <= 160);

comment on column public.eoc_designations.staff_source is
  'cdrrmo, city_augmentee (the 15 to 20 trained augmentees of Ch.2 sec. 10.1), partner_agency or barangay_coordinator.';
comment on column public.eoc_designations.designation_ref is 'Written designation, e.g. office order number and date. Blank means record not obtained.';
comment on column public.eoc_designations.training is 'Relevant training or competence (Annex 2-D).';
comment on column public.eoc_designations.availability is 'Availability only; no health or family details (RA 10173).';

-- ---------------------------------------------------------------- 3. roster depth
drop view if exists public.v_eoc_depth;
create view public.v_eoc_depth with (security_invoker = true) as
select p.id as position_id, p.code, p.title, p.section, p.min_level, p.cluster_code, p.required_depth, p.sort,
       count(d.id) filter (where d.live) as approved,
       count(d.id) filter (where d.status = 'proposed') as proposed,
       bool_or(d.rank = 1 and d.status = 'approved') is true as has_primary,
       count(d.id) filter (where d.live) >= 2 as two_deep,
       count(d.id) filter (where d.live) >= 3 as three_deep,
       count(d.id) filter (where d.live and nullif(trim(d.designation_ref), '') is not null) as written,
       p.reports_to, p.staffing_source, p.designation_control
from public.eoc_positions p
left join (select x.*, (x.status = 'approved' and (x.valid_until is null or x.valid_until >= current_date)) as live
             from public.eoc_designations x) d on d.position_id = p.id
where p.is_active
group by p.id;
revoke all on public.v_eoc_depth from anon;
grant select on public.v_eoc_depth to authenticated;

-- ---------------------------------------------------------------- 4. barangay clusters
alter table public.barangay_clusters add column if not exists backup_comms text;
comment on column public.barangay_clusters.backup_comms is 'Reporting channel when the cluster is cut off (Manual Ch.2 sec. 10.2).';
update public.barangay_clusters set backup_comms = 'Radio or satellite: this cluster can be cut off.' where code = 'D1' and backup_comms is null;

-- Chapter 2 v1.3 renumbered its tables: the conditions are now Table 2.7 (was 2.4). Only text still as seeded changes.
update public.barangay_clusters set note = 'Pilot cluster, June-November 2027 (Manual Ch.2 sec. 10.2)'
 where note = 'Pilot cluster, June-November 2027 (MOO Ch.2 sec. 10.2)';
update public.barangays set hazard_tag_source = 'Cluster proposal (CDRRMO internal paper, 2026); replace with the updated CDRA (Manual Ch.2 Table 2.7, condition 2)'
 where hazard_tag_source = 'Cluster proposal (CDRRMO internal paper, 2026); replace with the updated CDRA (MOO Ch.2 Table 2.4, condition 2)';

-- Put every barangay in its cluster. The clusters follow the six CSWD districts: the same six sizes (17, 18, 6, 14, 18, 12), and all
-- 35 barangays named in the cluster proposal match. A cluster already set is kept.
update public.barangays b set cluster_id = c.id
  from public.barangay_clusters c
 where b.cluster_id is null and c.code = 'D' || b.district_id;

-- ---------------------------------------------------------------- 5. WASH cluster and cluster profiles
-- The Agreed Understanding asks each cluster profile for its members, activation trigger and reporting schedule. Lead office is
-- lead_office_id; the EOC liaison and alternate are the designations of its desk (DESK-<code>).
alter table public.response_clusters add column if not exists members text;
alter table public.response_clusters add column if not exists activation_trigger text;
alter table public.response_clusters add column if not exists reporting_schedule text;

insert into public.response_clusters (id, code, name, national_lead, lead_office_id, mandate, sort)
select '6d821a3c-0bbb-5f41-9c7a-b5f8c0c48b4b'::uuid, 'WASH', 'Water, Sanitation and Hygiene', 'DOH', h.lead_office_id,
       'Safe water, sanitation, hygiene and vector control in evacuation centres and affected barangays.', 5
  from public.response_clusters h where h.code = 'HEALTH'
on conflict (code) do nothing;

update public.response_clusters set name = 'Health (medical, nutrition, MHPSS)'
 where code = 'HEALTH' and name = 'Health (WASH, nutrition, MHPSS)';
update public.response_clusters set mandate = 'Medical, public health, nutrition and mental health and psychosocial support.'
 where code = 'HEALTH' and mandate = 'Medical, public health, WASH, nutrition and mental health and psychosocial support.';
update public.response_clusters c set sort = v.sort
  from (values ('FNFI',1), ('CCCM',2), ('PROT',3), ('HEALTH',4), ('WASH',5), ('LOG',6), ('ETC',7), ('EDUC',8), ('SRR',9), ('LAO',10), ('MDM',11)) as v(code, sort)
 where c.code = v.code and c.sort <> v.sort;

-- On, lead or standby exactly where Health is, in the plans and in an activation that is open now.
insert into public.cp_activation_items (plan_id, item_kind, item_code, state, min_level)
select i.plan_id, 'cluster', 'WASH', i.state, i.min_level from public.cp_activation_items i
 where i.item_kind = 'cluster' and i.item_code = 'HEALTH' and exists (select 1 from public.response_clusters where code = 'WASH')
on conflict (plan_id, item_kind, item_code) do nothing;
insert into public.activation_clusters (activation_id, item_kind, item_code, state, changed_by)
select x.activation_id, 'cluster', 'WASH', x.state, x.changed_by
  from public.activation_clusters x join public.eoc_activations a on a.id = x.activation_id and a.ended_at is null
 where x.item_kind = 'cluster' and x.item_code = 'HEALTH' and exists (select 1 from public.response_clusters where code = 'WASH')
on conflict (activation_id, item_kind, item_code) do nothing;

update public.eoc_positions set title = 'Health (medical, nutrition, MHPSS) cluster desk'
 where code = 'DESK-HEALTH' and title = 'Health (WASH, nutrition, MHPSS) cluster desk';
insert into public.eoc_positions (id, code, title, section, min_level, cluster_code, staffing_source, designation_control)
select '65bbe849-514d-5ff6-8964-bd1653327c6d'::uuid, 'DESK-WASH', 'Water, Sanitation and Hygiene cluster desk', 'cluster_desk', 'red', 'WASH',
       h.staffing_source, h.designation_control
  from public.eoc_positions h where h.code = 'DESK-HEALTH' and exists (select 1 from public.response_clusters where code = 'WASH')
on conflict (code) do nothing;

update public.eoc_positions p set sort = v.sort
  from (values ('EOC-MGR',1), ('CMD-PIO',2), ('CMD-LIAISON',3), ('CMD-SAFETY',4), ('OPS-CHIEF',5), ('PLAN-CHIEF',6), 
               ('PLAN-SIT',7), ('PLAN-PDRA',8), ('PLAN-GIS',9), ('PLAN-DOC',10), ('LOG-CHIEF',11), ('LOG-SUP',12), 
               ('LOG-TRN',13), ('LOG-FAC',14), ('LOG-COM',15), ('FIN-CHIEF',16), ('FIN-FUND',17), ('FIN-REC',18), 
               ('FIN-TIME',19), ('DESK-FNFI',20), ('DESK-CCCM',21), ('DESK-PROT',22), ('DESK-HEALTH',23), ('DESK-WASH',24), 
               ('DESK-LOG',25), ('DESK-ETC',26), ('DESK-EDUC',27), ('DESK-SRR',28), ('DESK-LAO',29), ('DESK-MDM',30), 
               ('BRGY-D1',31), ('BRGY-D2',32), ('BRGY-D3',33), ('BRGY-D4',34), ('BRGY-D5',35), ('BRGY-D6',36)) as v(code, sort)
 where p.code = v.code and p.sort <> v.sort;

-- The cluster lists in the draft forms (activation, stand-down). A run already started keeps its own copy of the form.
update public.form_templates
   set schema = replace(schema::text, '"Health (WASH, nutrition, MHPSS)"', '"Health (medical, nutrition, MHPSS)", "Water, Sanitation and Hygiene (WASH)"')::jsonb
 where status = 'draft' and schema::text like '%"Health (WASH, nutrition, MHPSS)"%';
