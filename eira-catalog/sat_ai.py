#!/usr/bin/env python3
"""Generate the AI and Agentic Systems SAT (Solution Architecture Template) as an Archi model.

Built on the EIRA v7.0.0 model: every SAT element is an Archi specialization (profile)
of an EIRA Architecture Building Block (ABB), with the ABB's PURI and dct:type copied.
Where EIRA v7 has no fitting ABB (agents, MCP, skills, A2A, ...), the SAT adds a
"proposed ABB" that specializes the nearest EIRA ABB. Those are the gaps.

    python3 sat_ai.py model/EIRA_v7.0.0.archimate ~/knowledge-base/iop/EIRA/sat-ai/SAT_AI_v0.3.2.archimate

v0.2.0 (12 Dec 2026), after a check against EIRA v7 and the ITB validator rules: MCP and A2A
interfaces specialise Machine to Machine Interface (itself a specialisation of API in EIRA v7);
inference and REST APIs are Machine to Machine Interfaces; a Human Interface for the assistant;
two Interoperability Requirements; the 13 key interoperability enablers of rule EIRA-024.
The two proposed processes keep no parent: EIRA v7 has one Business Process ABB
(Digital-ready Policymaking), which does not fit, and a specialisation needs the same type.

v0.3.0 (12 Dec 2026): the AI-assisted digital public service gets the relations EIRA v7 defines for a
Digital Public Service (asked through the eira MCP server): the deployer (provider role) and the base
registry holder are assigned to it, it realises the AI-enabled case handling capability and a functional
requirement, accesses the case file, the AI register and the privacy framework are associated with it,
and the front door component realises it and serves it through a Digital Solution application service.

v0.3.1: the front door sits inside an Interoperable Digital Solution, which realises the service (EIRA
defines that relation; the Single Window component has none of its own); the front-end application
service specialises Public Administration Single Window (application service) instead of Digital Solution.

v0.3.2: the high level overview is rebuilt on the EIRA v7 High Level viewpoint: its building blocks per
EIRA grouping, each grey EIRA ABB with the SAT elements that specialise it (directly, through a more
specific EIRA ABB, or through a proposed ABB), at most three per ABB. Empty grey boxes are gaps.

Deterministic ids (uuid5 of the element key), so a re-run gives the same ids.
"""
import sys, uuid, html
import xml.etree.ElementTree as ET

XSI = '{http://www.w3.org/2001/XMLSchema-instance}type'
NS = uuid.UUID('6f1c3a52-0d6e-4b7a-9a43-5a7c1e2f0b11')
VERSION = '0.3.2'
TITLE = f'SAT AI and Agentic Systems v{VERSION} (draft)'


def sid(key):
    return 'id-' + uuid.uuid5(NS, key).hex


def celex(c):
    return f'https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:{c}'


def rfc(n):
    return f'https://www.rfc-editor.org/rfc/rfc{n}'


# ---------------------------------------------------------------- proposed ABBs (gaps in EIRA v7.0.0)
# key: (ArchiMate type, name, parent EIRA ABB name, definition)
PROPOSED = {
    'AI Agent': ('ApplicationComponent', 'Artificial Intelligence',
        'AI Agent ABB is an Application Component that pursues a goal on behalf of a principal by planning, calling tools and other agents, and acting on the results, within delegated authority and under human oversight.'),
    'Agent Tool Client': ('ApplicationComponent', 'Artificial Intelligence',
        'Agent Tool Client ABB is an Application Component inside an agent host that discovers tool servers, obtains authorisation and invokes their tools, resources and prompts through a standard protocol (e.g. MCP).'),
    'Agent Tool Server': ('ApplicationComponent', 'Data Exchange',
        'Agent Tool Server ABB is an Application Component that exposes the functions and data of an existing system to AI agents as described tools, resources and prompts through a standard protocol (e.g. MCP).'),
    'Agent Skill Library': ('ApplicationComponent', 'Shared Platform',
        'Agent Skill Library ABB is an Application Component that stores, versions and distributes reusable agent skills (packaged instructions, scripts and references) to agents.'),
    'AI Guardrail': ('ApplicationComponent', 'Artificial Intelligence',
        'AI Guardrail ABB is an Application Component that checks the inputs, outputs and planned actions of AI systems against safety, security, privacy and policy rules (e.g. prompt injection, data leakage, prohibited content).'),
    'Agent Tool Interface': ('ApplicationInterface', 'Machine to Machine Interface',
        'Agent Tool Interface ABB is an Application Interface through which agents call tools and read resources of a tool server, with machine-readable tool descriptions and schemas.'),
    'Agent-to-Agent Interface': ('ApplicationInterface', 'Machine to Machine Interface',
        'Agent-to-Agent Interface ABB is an Application Interface through which autonomous agents of different owners discover each other, delegate tasks and exchange results.'),
    'Agent Tool Service': ('ApplicationService', 'Data Exchange',
        'Agent Tool Service ABB is an Application Service that makes system functions and data usable by AI agents as tools and resources.'),
    'Agent Skill': ('Representation', 'Knowledge',
        'Agent Skill ABB is a Representation of procedural know-how packaged for agents: instructions, scripts and reference material loaded on demand (e.g. SKILL.md).'),
    'Agent Instructions': ('Representation', 'Knowledge',
        'Agent Instructions ABB is a Representation of standing instructions for an agent in a given context, such as a code repository or a service (e.g. AGENTS.md, system prompts).'),
    'Vector Database Manager': ('TechnologyService', 'NoSQL Database Manager',
        'Vector Database Manager ABB is a Technology Service that stores vector embeddings and answers similarity queries, used for retrieval-augmented generation.'),
    'Human Oversight Process': ('BusinessProcess', None,
        'Human Oversight Process ABB is a Business Process in which a competent person monitors, understands, can override and can stop an AI system or agent before its output takes legal effect.'),
    'AI Incident Process': ('BusinessProcess', None,
        'AI Incident Process ABB is a Business Process to detect, handle and report serious incidents and malfunctions of AI systems to the competent authorities.'),
    'AI System Provider': ('BusinessRole', 'Digital Public Service Provider',
        'AI System Provider ABB is a Business Role of the party that develops an AI system or general-purpose AI model, or has it developed, and places it on the market or puts it into service under its own name (AI Act Art. 3(3)).'),
    'Human Overseer': ('BusinessRole', 'Agent',
        'Human Overseer ABB is a Business Role assigned to a natural person with the competence, training and authority to oversee an AI system (AI Act Art. 14 and 26(2)).'),
    'Legal Impact Assessment': ('Assessment', 'Granularity of Legal Requirements',
        'Legal Impact Assessment ABB is an Assessment of a digital public service against legal obligations that require a documented assessment before deployment (e.g. FRIA, DPIA, interoperability assessment).'),
}

# ---------------------------------------------------------------- SAT elements
# (key, ArchiMate type, name, ABB name (EIRA or PROPOSED), url, documentation)
E = []
def el(key, typ, name, abb, url='', doc='', **props):
    E.append(dict(key=key, type=typ, name=name, abb=abb, url=url, doc=doc, props=props))

# ---- Legal view
el('pol_aicont', 'CourseOfAction', 'AI Continent Action Plan (COM(2025) 165)', 'Public Policy',
   doc='Commission plan (April 2025) to scale AI in the EU: AI Factories and Gigafactories, data, skills, adoption in the public sector.')
el('pol_applyai', 'CourseOfAction', 'Apply AI Strategy (Oct 2025)', 'Public Policy',
   doc='Commission strategy to speed up AI uptake in key sectors and the public sector.')
el('goal_trust', 'Goal', 'Trustworthy, human-centric AI in digital public services', 'Public Policy Objective')
el('goal_iop', 'Goal', 'Cross-border interoperable, vendor-neutral AI-enabled public services', 'Public Policy Objective')
el('proc_drp', 'BusinessProcess', 'Digital-ready and AI-ready policymaking', 'Digital-ready Policymaking',
   doc='Check new rules for AI use and interoperability while drafting (IEA Art. 3 assessment, AI Act classification).')

ACTS = [
    ('la_aiact', 'AI Act - Regulation (EU) 2024/1689', '32024R1689', 'Core legal act. Public bodies are deployers (Art. 26-27) and sometimes providers. Annex III point 5 makes AI for access to essential public services and benefits high-risk.'),
    ('la_gdpr', 'GDPR - Regulation (EU) 2016/679', '32016R0679', 'Personal data in prompts, context, logs, training data and outputs.'),
    ('la_eudpr', 'EUDPR - Regulation (EU) 2018/1725', '32018R1725', 'Data protection for EU institutions, bodies, offices and agencies using AI (supervised by the EDPS).'),
    ('la_led', 'Law Enforcement Directive - Directive (EU) 2016/680', '32016L0680', 'Only where the AI service supports law enforcement purposes.'),
    ('la_iea', 'Interoperable Europe Act - Regulation (EU) 2024/903', '32024R0903', 'Interoperability assessment for trans-European digital public services, reuse of solutions, GovTech and regulatory sandboxes.'),
    ('la_dga', 'Data Governance Act - Regulation (EU) 2022/868', '32022R0868', 'Re-use of protected public-sector data, e.g. as training data.'),
    ('la_data', 'Data Act - Regulation (EU) 2023/2854', '32023R2854', 'Data access and switching between cloud and AI data-processing services (Chapter VI), interoperability of data spaces.'),
    ('la_odd', 'Open Data Directive - Directive (EU) 2019/1024', '32019L1024', 'Public-sector data as open, AI-ready data.'),
    ('la_hvd', 'High-Value Datasets - Implementing Regulation (EU) 2023/138', '32023R0138', 'Datasets available via API, free, machine-readable: natural tool sources for agents.'),
    ('la_eidas', 'European Digital Identity - Regulation (EU) 910/2014 as amended by (EU) 2024/1183', '32024R1183', 'EUDI Wallet: identification of the person behind an agent and presentation of mandates and attestations.'),
    ('la_nis2', 'NIS2 - Directive (EU) 2022/2555', '32022L2555', 'Cybersecurity risk management incl. supply chain of models, MCP servers and skills.'),
    ('la_cra', 'Cyber Resilience Act - Regulation (EU) 2024/2847', '32024R2847', 'Products with digital elements: agent software, MCP servers as distributed software.'),
    ('la_csa', 'Cybersecurity Act - Regulation (EU) 2019/881', '32019R0881', 'EU cybersecurity certification (e.g. EUCS for cloud hosting of AI).'),
    ('la_euiba', 'Cybersecurity at EU institutions - Regulation (EU) 2023/2841', '32023R2841', 'Applies when the deployer is an EU institution, body, office or agency.'),
    ('la_pld', 'Product Liability Directive - Directive (EU) 2024/2853', '32024L2853', 'Software, including AI systems, is a product; liability for defects.'),
    ('la_cdsm', 'Copyright in the DSM - Directive (EU) 2019/790', '32019L0790', 'Text and data mining exceptions (Art. 3 and 4) and opt-out, relevant to training data.'),
    ('la_sdg', 'Single Digital Gateway - Regulation (EU) 2018/1724', '32018R1724', 'Once-only technical system: evidence exchange that agents may use on behalf of users.'),
    ('la_wad', 'Web Accessibility Directive - Directive (EU) 2016/2102', '32016L2102', 'Conversational interfaces of public bodies must be accessible.'),
    ('la_eaa', 'European Accessibility Act - Directive (EU) 2019/882', '32019L0882', 'Accessibility of products and services, incl. e-services used by citizens.'),
    ('la_ehds', 'European Health Data Space - Regulation (EU) 2025/327', '32025R0327', 'Sector-specific: secondary use of health data for training and testing AI.'),
    ('la_ddpp', 'Digital Decade Policy Programme 2030 - Decision (EU) 2022/2481', '32022D2481', 'Target: 100% of key public services online by 2030.'),
]
for k, n, c, d in ACTS:
    el(k, 'Requirement', n, 'European Legal Act', celex(c), d, **{'eira:bindingness': 'binding', 'celex': c})
el('la_omni', 'Requirement', 'Digital Omnibus on AI (Commission proposal, Nov 2025)', 'European Legal Act',
   doc='Proposal to adjust AI Act timelines and simplify obligations. Status to verify before use.',
   **{'eira:bindingness': 'proposal', 'sat:verify': 'check adoption status'})
el('na_impl', 'Requirement', 'National AI Act implementing law (authorities, sandboxes, penalties)', 'National Legal Act')

NONBIND = [
    ('nb_gpai', 'General-Purpose AI Code of Practice (July 2025)', 'https://digital-strategy.ec.europa.eu/en/policies/contents-code-gpai', 'Voluntary code for GPAI providers (transparency, copyright, safety and security).'),
    ('nb_defg', 'Commission Guidelines on the definition of an AI system (Feb 2025)', '', 'Interprets AI Act Art. 3(1).'),
    ('nb_prohg', 'Commission Guidelines on prohibited AI practices (Feb 2025)', '', 'Interprets AI Act Art. 5.'),
    ('nb_hleg', 'Ethics Guidelines for Trustworthy AI and ALTAI (AI HLEG)', 'https://digital-strategy.ec.europa.eu/en/library/ethics-guidelines-trustworthy-ai', 'Seven requirements for trustworthy AI and the self-assessment list.'),
    ('nb_aiec', 'AI@EC Communication - C(2024) 380', '', 'Strategic vision for lawful, safe and trustworthy AI in the European Commission; basis for its internal AI guidelines.'),
    ('nb_eif', 'European Interoperability Framework - COM(2017) 134', 'https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:52017DC0134', 'Principles: openness, reusability, technological neutrality, security and privacy, multilingualism.'),
]
for k, n, u, d in NONBIND:
    el(k, 'Requirement', n, 'Non-binding Instrument', u, d, **{'eira:bindingness': 'non-binding'})

el('ag_coe', 'Contract', 'Council of Europe Framework Convention on AI (CETS No. 225)', 'Legal Agreement',
   'https://www.coe.int/en/web/artificial-intelligence/the-framework-convention-on-artificial-intelligence',
   'International treaty on AI, human rights, democracy and the rule of law; signed by the EU in Sept 2024.')
el('ag_mcc', 'Contract', 'EU model contractual AI clauses (MCC-AI) for public procurement', 'Legal Agreement',
   'https://public-buyers-community.ec.europa.eu/communities/procurement-ai',
   'Clauses for buying AI systems, aligned with the AI Act (high-risk and non-high-risk versions).')

CLAUSES = [
    ('cl_art4', 'AI Act Art. 4: AI literacy of staff'),
    ('cl_art5', 'AI Act Art. 5: prohibited practices (e.g. social scoring)'),
    ('cl_art6', 'AI Act Art. 6 and Annex III: high-risk classification (pt 5: essential public services)'),
    ('cl_art10', 'AI Act Art. 10: data and data governance'),
    ('cl_art12', 'AI Act Art. 12 and 26(6): automatic logs, kept at least 6 months'),
    ('cl_art14', 'AI Act Art. 14: human oversight'),
    ('cl_art15', 'AI Act Art. 15: accuracy, robustness and cybersecurity'),
    ('cl_art26', 'AI Act Art. 26: obligations of deployers'),
    ('cl_art27', 'AI Act Art. 27: fundamental rights impact assessment by public bodies'),
    ('cl_art49', 'AI Act Art. 49 and 71: registration in the EU database by public deployers'),
    ('cl_art50', 'AI Act Art. 50: tell people they interact with AI, mark synthetic content'),
    ('cl_art53', 'AI Act Art. 53-55: obligations of GPAI model providers'),
    ('cl_art73', 'AI Act Art. 73: reporting of serious incidents'),
    ('cl_gdpr22', 'GDPR Art. 22: automated individual decision-making'),
    ('cl_gdpr25', 'GDPR Art. 25: data protection by design and by default'),
    ('cl_gdpr35', 'GDPR Art. 35: data protection impact assessment'),
    ('cl_iea3', 'IEA Art. 3: interoperability assessment'),
    ('cl_nis21', 'NIS2 Art. 21: cybersecurity risk management, incl. supply chain'),
    ('cl_cra', 'CRA Annex I: essential cybersecurity requirements'),
    ('cl_wad4', 'WAD Art. 4: accessible websites and mobile apps'),
]
for k, n in CLAUSES:
    el(k, 'Requirement', n, 'Legal Clauses')

el('as_fria', 'Assessment', 'Fundamental rights impact assessment (FRIA)', 'Legal Impact Assessment')
el('as_dpia', 'Assessment', 'Data protection impact assessment (DPIA)', 'Legal Impact Assessment')
el('as_ieaa', 'Assessment', 'Interoperability assessment (IEA)', 'Legal Impact Assessment')
el('as_risk', 'Assessment', 'AI Act risk classification of the service', 'Legal Impact Assessment')
el('as_deleg', 'Assessment', 'Legal basis for delegating decisions to an AI agent', 'Delegation of Powers Provisioning Digital Public Services',
   doc='Can the administration let an agent prepare or take this act? Who signs, who is accountable, what can never be delegated.')
el('rep_eli', 'Representation', 'Machine-readable legal acts (ELI, Akoma Ntoso / Formex on EUR-Lex)', 'Legal Act Representation',
   doc='Lets agents cite and reason over the exact legal text.')
el('bo_eurlex', 'BusinessObject', 'EUR-Lex / Cellar as legislation catalogue for AI retrieval', 'Legislation Catalogue')

el('ct_legiop', 'Contract', 'Legal agreement on cross-border use of AI agents (applicable law, AI Act roles)', 'Legal Interoperability Agreement')
el('bo_datalaw', 'BusinessObject', 'Data exchange rules that apply to AI (GDPR, DGA, Data Act, HVD)', 'Legislation on Data Information and Knowledge Exchange')
el('req_open', 'Requirement', 'Agents reach public services only through open, described interfaces (MCP, A2A, OpenAPI)', 'Interoperability Requirement')
el('req_expl', 'Requirement', 'Users get an explanation of any AI-assisted outcome and can ask for human review', 'Digital Solution Functional Requirement')
el('req_desc', 'Requirement', 'Tools, resources and agents are described in shared vocabularies and registered', 'Interoperability Requirement')

# ---- Organisational view
el('st_pa', 'Stakeholder', 'Public administration using AI', 'Public Administration')
el('st_ind', 'Stakeholder', 'Citizen', 'Individual')
el('st_bus', 'Stakeholder', 'Business', 'Business')
el('st_aio', 'Stakeholder', 'European AI Office', 'Public Administration')
el('st_msa', 'Stakeholder', 'Market surveillance authority', 'Public Administration')
el('st_dpa', 'Stakeholder', 'Data protection authority / EDPS', 'Public Administration')
el('st_ieb', 'Stakeholder', 'Interoperable Europe Board', 'Organisation')
el('ac_human', 'BusinessActor', 'Case handler (civil servant)', 'Digital Public Service Human Agent')
el('ac_agent', 'BusinessActor', 'AI agent acting for the administration', 'Digital Public Service Machine Agent')
el('ac_citagent', 'BusinessActor', "Citizen's or business's own AI agent", 'Digital Public Service Machine Agent',
   doc='A new channel: a personal agent that calls public services on behalf of its user, with a wallet-based mandate.')
el('rl_deployer', 'BusinessRole', 'AI system deployer (AI Act Art. 3(4))', 'Digital Public Service Provider')
el('rl_provider', 'BusinessRole', 'AI system or GPAI model provider (AI Act Art. 3(3))', 'AI System Provider')
el('rl_overseer', 'BusinessRole', 'Human overseer (AI Act Art. 14)', 'Human Overseer')
el('rl_delegate', 'BusinessRole', 'Delegated agent (acts within a mandate)', 'Agent')
el('rl_consumer', 'BusinessRole', 'Service user', 'Digital Public Service Consumer')
el('rl_holder', 'BusinessRole', 'Base registry holder', 'Data Holder')
el('bs_dps', 'BusinessService', 'AI-assisted digital public service', 'Digital Public Service')
el('bf_prov', 'BusinessFunction', 'AI-assisted service provision', 'Digital Public Service Provision')
el('bc_model', 'BusinessCollaboration', 'Human-in-the-loop delivery model', 'Digital Public Service Delivery Model')
el('bi_chat', 'BusinessInterface', 'Conversational assistant (web and mobile)', 'Web App')
el('bi_agentch', 'BusinessInterface', 'Agent channel (machine-to-machine for user agents)', 'Service App')
el('cap_ai', 'Capability', 'AI-enabled case handling', 'Digital Business Capability')
el('cap_lit', 'Capability', 'AI literacy of staff', 'Digital Business Capability')
el('bo_aireg', 'BusinessObject', 'Public-sector AI and algorithm register', 'Digital Public Service Catalogue')
el('bo_govplan', 'BusinessObject', 'AI governance plan and AI use policy', 'Digital Governance Plan')
el('bo_secfw', 'BusinessObject', 'AI security framework (agent threat model)', 'Security Framework')
el('bo_privfw', 'BusinessObject', 'Privacy framework for AI processing', 'Privacy Framework')
el('bo_iopfw', 'BusinessObject', 'EIF applied to AI (openness, neutrality, reuse)', 'Interoperability Framework')
el('bo_case', 'BusinessObject', 'Case file and decision', 'Information')
el('ct_ds', 'Contract', 'Data sharing agreement for AI (training and retrieval sources)', 'Agreement on Data Sharing')
el('ct_dps', 'Contract', 'AI service agreement (with MCC-AI clauses)', 'Agreement on Provision of Digital Public Services')
el('ct_priv', 'Contract', 'Controller-processor agreement for AI (GDPR Art. 26/28)', 'Agreement on Privacy')
el('ct_sec', 'Contract', 'Agent security agreement (tool scopes, incident handling)', 'Agreement on Interoperability Security')
el('ct_infra', 'Contract', 'Agreement on shared AI infrastructure (inference, AI Factories)', 'Agreement of the Use on Common Infrastructure')
el('ct_orgiop', 'Contract', 'Organisational agreement on delegating tasks to agents (mandates, oversight, liability)', 'Organisational Interoperability Agreement')
el('goal_strat', 'Goal', 'Open, interoperable AI strategy (open agent standards, no lock-in)', 'Interoperability Strategy')
el('goal_dd', 'Goal', 'Digital Decade 2030: all key public services online', 'Digital Agenda')
el('wp_road', 'WorkPackage', 'AI adoption roadmap', 'Digitalisation Roadmap')
el('proc_ho', 'BusinessProcess', 'Review and approve agent proposals before legal effect', 'Human Oversight Process')
el('proc_inc', 'BusinessProcess', 'Report and handle AI incidents', 'AI Incident Process')

# ---- Semantic view
el('dp_aidata', 'BusinessObject', 'AI data governance policy (quality, bias, provenance)', 'Data Policy')
el('dp_priv', 'BusinessObject', 'Privacy policy for prompts, logs and outputs', 'Privacy Policy')
el('dp_open', 'BusinessObject', 'Open data policy for AI-ready datasets', 'Open Data Policy')
el('dp_sec', 'BusinessObject', 'Security policy for tool access (least privilege, scopes)', 'Security Policy')
el('sa_tool', 'Contract', 'Semantic agreement on tool and resource descriptions', 'Semantic Interoperability Agreement',
   doc='Shared names, meanings and schemas of tools and resources, so any compliant agent understands them the same way.')
el('do_corevoc', 'DataObject', 'SEMIC Core Vocabularies (Person, Business, Location, Public Organisation)', 'Data Model')
el('do_cpsv', 'DataObject', 'CPSV-AP public service descriptions (for agent service discovery)', 'Data Model')
el('do_dcat', 'DataObject', 'DCAT-AP dataset metadata (training and retrieval sources)', 'Metadata')
el('do_croissant', 'DataObject', 'Croissant ML dataset metadata', 'Metadata')
el('do_modelcard', 'DataObject', 'Model card and technical documentation (AI Act Annex IV, XI)', 'Metadata')
el('do_aibom', 'DataObject', 'AI bill of materials (models, datasets, skills, MCP servers)', 'Metadata')
el('do_agentcard', 'DataObject', 'Agent card (capabilities, endpoints, auth)', 'Metadata')
el('do_mcpmeta', 'DataObject', 'MCP server metadata (registry entry)', 'Metadata')
el('do_prov', 'DataObject', 'Provenance of AI outputs (sources, model, tools used)', 'Metadata')
el('do_toolschema', 'DataObject', 'Tool input and output schemas', 'Data Syntax')
el('do_odrl', 'DataObject', 'Machine-readable usage policies for data and tools', 'Data Model')
el('do_eurovoc', 'DataObject', 'EuroVoc and EU controlled vocabularies', 'Controlled Vocabulary')
el('do_aitax', 'DataObject', 'AI Act risk and role taxonomy', 'Controlled Vocabulary')
el('do_onto', 'DataObject', 'Domain ontology and knowledge graph', 'Ontology')
el('do_base', 'DataObject', 'Base registries (population, business, land)', 'Base Registry')
el('do_train', 'DataObject', 'Training and fine-tuning datasets', 'Dataset')
el('do_eval', 'DataObject', 'Evaluation and red-teaming datasets', 'Dataset')
el('do_embed', 'DataObject', 'Vector embeddings of knowledge sources', 'Data')
el('do_dscat', 'DataObject', 'Catalogue of AI-ready datasets (training, evaluation, retrieval)', 'Dataset Catalogue')
el('do_ontocat', 'DataObject', 'Catalogue of vocabularies and ontologies agents may use (SEMIC)', 'Ontologies Catalogue')
el('do_map', 'DataObject', 'Mapping between administration data models and tool schemas', 'Data Mapping')
el('rep_skill', 'Representation', 'Agent Skill package (SKILL.md)', 'Agent Skill',
   doc='Reusable know-how for agents, e.g. "apply EIRA to a solution", "check a case against the AI Act". Portable across agent platforms that support the Agent Skills standard.')
el('rep_agentsmd', 'Representation', 'Agent instructions (AGENTS.md)', 'Agent Instructions')
el('rep_prompt', 'Representation', 'System prompts and prompt templates', 'Agent Instructions')
el('rep_c2pa', 'Representation', 'Generated content with content credentials', 'Data Representation')

# ---- Technical view - application
el('ap_ids', 'ApplicationComponent', 'AI-assisted public service solution', 'Interoperable Digital Solution')
el('ap_pasw', 'ApplicationComponent', 'Public service front door with AI assistant', 'Public Administration Single Window')
el('ap_agent', 'ApplicationComponent', 'AI agent runtime', 'AI Agent',
   doc='Plans, calls tools via MCP, hands tasks to other agents via A2A, loads skills; acts only within the user mandate and the scopes granted.')
el('ap_genai', 'ApplicationComponent', 'Generative AI model service (LLM)', 'Artificial Intelligence')
el('ap_mcphost', 'ApplicationComponent', 'MCP host and client', 'Agent Tool Client')
el('ap_mcp_reg', 'ApplicationComponent', 'MCP server: base registry', 'Agent Tool Server')
el('ap_mcp_case', 'ApplicationComponent', 'MCP server: case management', 'Agent Tool Server')
el('ap_mcp_kb', 'ApplicationComponent', 'MCP server: knowledge and documents', 'Agent Tool Server')
el('ap_case', 'ApplicationComponent', 'Case management system', 'Data Management')
el('ap_skills', 'ApplicationComponent', 'Agent skill library', 'Agent Skill Library')
el('ap_orch', 'ApplicationComponent', 'Multi-agent orchestrator', 'Orchestration')
el('ap_rag', 'ApplicationComponent', 'Retrieval-augmented generation (RAG)', 'Knowledge Discovery')
el('ap_guard', 'ApplicationComponent', 'Guardrails (prompt injection, leakage, policy)', 'AI Guardrail')
el('ap_privacy', 'ApplicationComponent', 'PII detection and redaction', 'Privacy')
el('ap_eval', 'ApplicationComponent', 'AI evaluation and red-teaming harness', 'Conformance Testing')
el('ap_audit', 'ApplicationComponent', 'Agent action audit log', 'Audit')
el('ap_obs', 'ApplicationComponent', 'AI observability (traces, quality, cost)', 'Observability')
el('ap_iam', 'ApplicationComponent', 'Authorization server (OAuth 2.1, OpenID Connect)', 'Access Management')
el('ap_credver', 'ApplicationComponent', 'Mandate and credential verifier', 'Credential Verifier')
el('ap_wallet', 'ApplicationComponent', 'EUDI Wallet', 'Digital Identity Wallet')
el('ap_mt', 'ApplicationComponent', 'Machine translation (eTranslation)', 'Machine Translation')
el('ap_mcpreg', 'ApplicationComponent', 'MCP registry of approved servers', 'API Catalogue')
el('ap_agreg', 'ApplicationComponent', 'Agent registry (agent cards)', 'API Catalogue')
el('if_mcp', 'ApplicationInterface', 'MCP interface (JSON-RPC 2.0, Streamable HTTP or stdio)', 'Agent Tool Interface')
el('if_a2a', 'ApplicationInterface', 'A2A interface', 'Agent-to-Agent Interface')
el('if_infer', 'ApplicationInterface', 'Model inference API', 'Machine to Machine Interface')
el('if_oauth', 'ApplicationInterface', 'OAuth endpoints (authorize, token, metadata)', 'API')
el('if_rest', 'ApplicationInterface', 'Existing registry REST API (OpenAPI)', 'Machine to Machine Interface')
el('if_chat', 'ApplicationInterface', 'Assistant chat and voice interface', 'Human Interface')
el('sv_ai', 'ApplicationService', 'Reasoning and generation', 'Artificial Intelligence')
el('sv_front', 'ApplicationService', 'AI-assisted public service front end', 'Public Administration Single Window')
el('sv_tool', 'ApplicationService', 'Tools and resources for agents', 'Agent Tool Service')
el('sv_authz', 'ApplicationService', 'Delegated authorisation of agents (scopes, token exchange)', 'Authorisation')
el('sv_authn', 'ApplicationService', 'User and agent authentication', 'Authentication')
el('sv_kd', 'ApplicationService', 'Semantic search and retrieval', 'Knowledge Discovery')
el('sv_orch', 'ApplicationService', 'Agent workflow orchestration', 'Orchestration')
el('sv_audit', 'ApplicationService', 'Audit of agent actions', 'Audit')
el('sv_mt', 'ApplicationService', 'Machine translation', 'Machine Translation')
el('sv_conf', 'ApplicationService', 'Conformance testing of MCP servers and agents (ITB)', 'Conformance Testing')
el('sv_disc', 'ApplicationService', 'Discovery of MCP servers and agents', 'Service Discovery and Registry')
el('sv_apicat', 'ApplicationService', 'Catalogue of approved MCP servers and their tools', 'API Discovery and Catalogue')
el('ct_techiop', 'Contract', 'Agent protocol agreement (MCP, OAuth, A2A)', 'Technical Interoperability Agreement')
el('sv_priv', 'ApplicationService', 'Privacy filtering', 'Privacy')
el('sv_wallet', 'ApplicationService', 'Wallet identification and mandate presentation', 'Digital Identity Wallet Service')
el('sv_cred', 'ApplicationService', 'Mandate and attestation verification', 'Credential Verification Service')

# ---- Technical view - infrastructure
el('ti_infer', 'TechnologyService', 'Model inference endpoint (EU-hosted)', 'AI Model Inference Service')
el('ti_reg', 'TechnologyService', 'Model registry', 'AI Model Registry Service')
el('ti_ft', 'TechnologyService', 'Fine-tuning', 'AI Model Fine-Tuning Service')
el('ti_train', 'TechnologyService', 'Model training', 'AI Model Training Service')
el('ti_mon', 'TechnologyService', 'Model monitoring (drift, quality)', 'AI Model Monitoring Service')
el('ti_gov', 'TechnologyService', 'AI governance (inventory, approvals)', 'AI Governance Service')
el('ti_lcm', 'TechnologyService', 'Model lifecycle management', 'AI Model Lifecycle Management Service')
el('ti_feat', 'TechnologyService', 'Feature store', 'AI Feature Service')
el('ti_gw', 'TechnologyService', 'MCP and LLM gateway (policy, quotas, routing)', 'API Gateway')
el('ti_idp', 'TechnologyService', 'Identity provider', 'Identity Provider')
el('ti_tok', 'TechnologyService', 'Short-lived, audience-bound tokens', 'Token Service')
el('ti_secret', 'TechnologyService', 'Secrets and keys for tool credentials', 'Secrets & Key Management Service')
el('ti_log', 'TechnologyService', 'Agent trace collection', 'Log Collection Service')
el('ti_trail', 'TechnologyService', 'Audit trail and evidence (log retention)', 'Audit Trail & Evidence')
el('ti_tel', 'TechnologyService', 'Telemetry collector (OpenTelemetry)', 'Telemetry')
el('ti_vuln', 'TechnologyService', 'Scanning of MCP servers, skills and models', 'Vulnerability Scanning Service')
el('ti_art', 'TechnologyService', 'Artifact repository (models, skills, server images)', 'Artifact Repository Service')
el('ti_ctr', 'TechnologyService', 'Container orchestration for MCP servers', 'Containers Orchestrator')
el('ti_vec', 'TechnologyService', 'Vector database', 'Vector Database Manager')
el('ti_graph', 'TechnologyService', 'Graph database (knowledge graph)', 'Graph Database Manager')
el('ti_consent', 'TechnologyService', 'Consent management', 'Consent Management Service')
el('ti_fw', 'TechnologyService', 'Traffic protection for AI endpoints', 'Traffic Protection Service')
el('ti_sandbox', 'SystemSoftware', 'Sandboxed code execution for agents', 'Container')
el('ti_node', 'Node', 'Agent and inference hosting cluster', 'Server')
el('ti_gpu', 'Equipment', 'GPU compute (EuroHPC AI Factories or cloud)', 'Physical Computing Infrastructure')
el('ti_cloud', 'Facility', 'Sovereign cloud (EU jurisdiction)', 'Hybrid Cloud Facility')
el('ti_net', 'CommunicationNetwork', 'TESTA-ng (trans-European private network)', 'Private Network')

# ---- Interoperability specifications
SPECS = [
    # key, name, url, group, camss candidate
    ('is_mcp', 'Model Context Protocol (MCP)', 'https://modelcontextprotocol.io/specification', 'agent', True),
    ('is_mcpauth', 'MCP Authorization (OAuth 2.1 profile)', 'https://modelcontextprotocol.io/specification/latest/basic/authorization', 'agent', True),
    ('is_a2a', 'Agent2Agent (A2A) protocol', 'https://a2a-protocol.org', 'agent', True),
    ('is_skills', 'Agent Skills (SKILL.md)', 'https://agentskills.io', 'agent', True),
    ('is_agentsmd', 'AGENTS.md', 'https://agents.md', 'agent', True),
    ('is_jsonrpc', 'JSON-RPC 2.0', 'https://www.jsonrpc.org/specification', 'agent', False),
    ('is_jsonschema', 'JSON Schema 2020-12', 'https://json-schema.org/draft/2020-12', 'agent', False),
    ('is_openapi', 'OpenAPI Specification 3.1', 'https://spec.openapis.org/oas/v3.1.0', 'agent', False),
    ('is_oauth21', 'OAuth 2.1 (IETF draft-ietf-oauth-v2-1)', 'https://datatracker.ietf.org/doc/draft-ietf-oauth-v2-1/', 'auth', True),
    ('is_pkce', 'PKCE (RFC 7636)', rfc(7636), 'auth', False),
    ('is_asm', 'OAuth Authorization Server Metadata (RFC 8414)', rfc(8414), 'auth', False),
    ('is_prm', 'OAuth Protected Resource Metadata (RFC 9728)', rfc(9728), 'auth', False),
    ('is_ri', 'Resource Indicators for OAuth 2.0 (RFC 8707)', rfc(8707), 'auth', False),
    ('is_dcr', 'OAuth Dynamic Client Registration (RFC 7591)', rfc(7591), 'auth', False),
    ('is_tx', 'OAuth Token Exchange (RFC 8693), on-behalf-of', rfc(8693), 'auth', False),
    ('is_oidc', 'OpenID Connect Core 1.0', 'https://openid.net/specs/openid-connect-core-1_0.html', 'auth', False),
    ('is_oid4vp', 'OpenID for Verifiable Presentations (EUDI Wallet)', 'https://openid.net/specs/openid-4-verifiable-presentations-1_0.html', 'auth', False),
    ('is_dcatap', 'DCAT-AP 3 (SEMIC)', 'https://semiceu.github.io/DCAT-AP/', 'data', False),
    ('is_cpsvap', 'CPSV-AP (SEMIC)', 'https://semiceu.github.io/CPSV-AP/', 'data', False),
    ('is_corevoc', 'SEMIC Core Vocabularies', 'https://semiceu.github.io/', 'data', False),
    ('is_croissant', 'Croissant (MLCommons)', 'https://docs.mlcommons.org/croissant/', 'data', True),
    ('is_odrl', 'ODRL 2.2 (W3C)', 'https://www.w3.org/TR/odrl-model/', 'data', False),
    ('is_prov', 'PROV-O (W3C)', 'https://www.w3.org/TR/prov-o/', 'data', False),
    ('is_onnx', 'ONNX (open model exchange format)', 'https://onnx.ai', 'data', True),
    ('is_otel', 'OpenTelemetry semantic conventions for GenAI', 'https://opentelemetry.io/docs/specs/semconv/gen-ai/', 'trust', True),
    ('is_spdx', 'SPDX 3.0 AI and Dataset profiles', 'https://spdx.github.io/spdx-spec/v3.0.1/', 'trust', True),
    ('is_cdx', 'CycloneDX ML-BOM', 'https://cyclonedx.org/capabilities/mlbom/', 'trust', True),
    ('is_c2pa', 'C2PA content credentials', 'https://c2pa.org/specifications/', 'trust', True),
    ('is_owasp', 'OWASP Top 10 for LLM and agentic applications', 'https://genai.owasp.org', 'trust', False),
    ('is_iso42001', 'ISO/IEC 42001 AI management system', 'https://www.iso.org/standard/81230.html', 'mgmt', False),
    ('is_iso23894', 'ISO/IEC 23894 AI risk management', 'https://www.iso.org/standard/77304.html', 'mgmt', False),
    ('is_iso22989', 'ISO/IEC 22989 AI concepts and terminology', 'https://www.iso.org/standard/74296.html', 'mgmt', False),
    ('is_hs', 'AI Act harmonised standards (CEN-CENELEC JTC 21, in preparation)', '', 'mgmt', False),
    ('is_en301549', 'EN 301 549 accessibility (WCAG 2.1)', '', 'mgmt', False),
]
for k, n, u, g, camss in SPECS:
    el(k, 'Contract', n, 'Interoperability Specification', u,
       **{'sat:specGroup': g, 'camss:assessment': 'candidate, not yet assessed' if camss else 'n/a'})

# ---------------------------------------------------------------- relations (src, type, tgt, name)
R = []
def r(s, t, d, name=''):
    R.append((s, t, d, name))

# legal
for k, _, _, _ in ACTS:
    r(k, 'Influence', 'goal_trust') if k in ('la_aiact', 'la_gdpr', 'la_eudpr') else None
r('la_iea', 'Influence', 'goal_iop'); r('la_data', 'Influence', 'goal_iop'); r('nb_eif', 'Influence', 'goal_iop')
r('pol_aicont', 'Realization', 'goal_trust'); r('pol_applyai', 'Realization', 'goal_trust'); r('pol_applyai', 'Realization', 'goal_iop')
r('la_ddpp', 'Influence', 'goal_iop')
for c in ('cl_art4', 'cl_art5', 'cl_art6', 'cl_art10', 'cl_art12', 'cl_art14', 'cl_art15', 'cl_art26', 'cl_art27', 'cl_art49', 'cl_art50', 'cl_art53', 'cl_art73'):
    r('la_aiact', 'Composition', c)
for c in ('cl_gdpr22', 'cl_gdpr25', 'cl_gdpr35'):
    r('la_gdpr', 'Composition', c)
r('la_iea', 'Composition', 'cl_iea3'); r('la_nis2', 'Composition', 'cl_nis21'); r('la_cra', 'Composition', 'cl_cra'); r('la_wad', 'Composition', 'cl_wad4')
r('la_omni', 'Association', 'la_aiact', 'amends (proposal)')
r('nb_defg', 'Association', 'la_aiact', 'interprets'); r('nb_prohg', 'Association', 'cl_art5', 'interprets')
r('nb_gpai', 'Association', 'cl_art53', 'presumption of conformity')
r('nb_hleg', 'Influence', 'goal_trust'); r('nb_aiec', 'Influence', 'goal_trust')
r('na_impl', 'Association', 'la_aiact', 'implements')
r('ag_coe', 'Influence', 'goal_trust'); r('ag_mcc', 'Association', 'cl_art26', 'contractual flow-down')
r('as_fria', 'Association', 'cl_art27'); r('as_dpia', 'Association', 'cl_gdpr35'); r('as_ieaa', 'Association', 'cl_iea3')
r('as_risk', 'Association', 'cl_art6'); r('as_deleg', 'Association', 'cl_gdpr22')
r('proc_drp', 'Association', 'as_ieaa'); r('proc_drp', 'Association', 'as_risk')
r('rep_eli', 'Realization', 'bo_eurlex')
# organisational
r('ac_human', 'Assignment', 'rl_overseer'); r('ac_agent', 'Assignment', 'rl_delegate'); r('ac_citagent', 'Assignment', 'rl_delegate')
r('st_pa', 'Association', 'rl_deployer', 'acts as')
r('rl_deployer', 'Assignment', 'bf_prov'); r('bf_prov', 'Realization', 'bs_dps'); r('bs_dps', 'Serving', 'rl_consumer')
r('bi_chat', 'Assignment', 'bs_dps'); r('bi_agentch', 'Assignment', 'bs_dps')
r('ac_citagent', 'Association', 'bi_agentch', 'uses')
# v0.3.0: Digital Public Service relations as EIRA v7 defines them
r('rl_deployer', 'Assignment', 'bs_dps'); r('rl_holder', 'Assignment', 'bs_dps')
r('bs_dps', 'Realization', 'cap_ai'); r('bs_dps', 'Realization', 'req_expl'); r('bs_dps', 'Access', 'bo_case')
r('bo_aireg', 'Association', 'bs_dps', 'lists'); r('bo_privfw', 'Association', 'bs_dps', 'governs')
r('ap_ids', 'Composition', 'ap_pasw'); r('ap_ids', 'Realization', 'bs_dps'); r('ap_pasw', 'Realization', 'sv_front'); r('sv_front', 'Serving', 'bs_dps')
r('sv_ai', 'Serving', 'sv_front')
r('rl_overseer', 'Assignment', 'proc_ho'); r('proc_ho', 'Access', 'bo_case')
r('rl_deployer', 'Assignment', 'proc_inc'); r('proc_inc', 'Association', 'st_msa', 'reports to')
r('rl_provider', 'Association', 'st_aio', 'supervised by (GPAI)')
r('bc_model', 'Aggregation', 'rl_overseer'); r('bc_model', 'Aggregation', 'rl_delegate')
r('cap_ai', 'Realization', 'goal_trust'); r('wp_road', 'Realization', 'cap_ai'); r('wp_road', 'Realization', 'cap_lit')
r('goal_strat', 'Association', 'goal_iop'); r('goal_dd', 'Association', 'goal_iop')
r('ct_dps', 'Association', 'rl_provider'); r('ct_dps', 'Association', 'rl_deployer')
r('ct_ds', 'Association', 'rl_holder'); r('rl_holder', 'Association', 'do_base', 'holds')
r('st_dpa', 'Association', 'bo_privfw', 'supervises')
r('st_ieb', 'Association', 'bo_iopfw', 'steers')
# semantic
r('dp_aidata', 'Association', 'do_train'); r('dp_priv', 'Association', 'do_prov'); r('dp_open', 'Association', 'do_dcat')
r('dp_sec', 'Association', 'do_odrl'); r('sa_tool', 'Association', 'do_toolschema'); r('sa_tool', 'Association', 'do_mcpmeta')
r('do_dcat', 'Association', 'do_train', 'describes'); r('do_croissant', 'Association', 'do_train', 'describes')
r('do_dcat', 'Association', 'do_base', 'describes'); r('do_cpsv', 'Association', 'do_corevoc', 'reuses')
r('do_onto', 'Aggregation', 'do_eurovoc'); r('do_onto', 'Aggregation', 'do_corevoc')
r('do_aibom', 'Aggregation', 'do_modelcard'); r('do_aibom', 'Aggregation', 'do_mcpmeta')
r('do_agentcard', 'Association', 'do_toolschema'); r('do_aitax', 'Association', 'do_modelcard')
r('rep_skill', 'Realization', 'bo_iopfw') if False else None
r('rep_c2pa', 'Realization', 'cl_art50')
# application
r('ap_pasw', 'Flow', 'ap_agent', 'user request')
r('ap_agent', 'Composition', 'ap_mcphost'); r('ap_agent', 'Aggregation', 'if_a2a')
r('ap_genai', 'Composition', 'if_infer'); r('if_infer', 'Assignment', 'sv_ai'); r('ap_genai', 'Realization', 'sv_ai'); r('sv_ai', 'Serving', 'ap_agent')
for m in ('ap_mcp_reg', 'ap_mcp_case', 'ap_mcp_kb'):
    r(m, 'Aggregation', 'if_mcp'); r(m, 'Realization', 'sv_tool')
r('if_mcp', 'Assignment', 'sv_tool'); r('sv_tool', 'Serving', 'ap_mcphost')
r('ap_mcp_reg', 'Flow', 'if_rest', 'wraps') if False else None
r('ap_mcp_case', 'Flow', 'ap_case', 'calls')
r('ap_iam', 'Composition', 'if_oauth'); r('if_oauth', 'Assignment', 'sv_authz'); r('ap_iam', 'Realization', 'sv_authz'); r('ap_iam', 'Realization', 'sv_authn')
r('sv_authz', 'Serving', 'ap_mcphost'); r('sv_authz', 'Serving', 'ap_mcp_reg'); r('sv_authz', 'Serving', 'ap_mcp_case'); r('sv_authn', 'Serving', 'ap_pasw')
r('ap_credver', 'Realization', 'sv_cred'); r('sv_cred', 'Serving', 'ap_iam')
r('ap_wallet', 'Realization', 'sv_wallet'); r('sv_wallet', 'Serving', 'rl_consumer')
r('ap_orch', 'Realization', 'sv_orch'); r('sv_orch', 'Serving', 'ap_agent'); r('if_a2a', 'Assignment', 'sv_orch')
r('ap_rag', 'Realization', 'sv_kd'); r('sv_kd', 'Serving', 'ap_mcp_kb'); r('ap_rag', 'Access', 'do_embed'); r('ap_rag', 'Access', 'do_onto')
r('ap_guard', 'Serving', 'ap_agent'); r('ap_privacy', 'Realization', 'sv_priv'); r('sv_priv', 'Serving', 'ap_guard')
r('ap_audit', 'Realization', 'sv_audit'); r('sv_audit', 'Serving', 'ap_agent')
r('ap_obs', 'Serving', 'ap_eval')
r('ap_eval', 'Realization', 'sv_conf'); r('ap_eval', 'Access', 'do_eval')
r('ap_mcpreg', 'Realization', 'sv_disc'); r('ap_agreg', 'Realization', 'sv_disc'); r('sv_disc', 'Serving', 'ap_mcphost')
r('ap_mcpreg', 'Access', 'do_mcpmeta'); r('ap_agreg', 'Access', 'do_agentcard')
r('ap_mt', 'Realization', 'sv_mt'); r('sv_mt', 'Serving', 'ap_pasw')
r('ap_skills', 'Serving', 'ap_agent'); r('ap_skills', 'Association', 'rep_skill', 'distributes')
r('ap_agent', 'Association', 'rep_agentsmd', 'follows'); r('ap_agent', 'Association', 'rep_prompt', 'follows')
r('ap_mcp_reg', 'Access', 'do_base'); r('ap_mcp_case', 'Access', 'do_toolschema'); r('ap_mcp_reg', 'Access', 'do_toolschema')
r('ap_agent', 'Access', 'do_prov'); r('ap_genai', 'Association', 'do_modelcard', 'documented by')
r('ap_agent', 'Association', 'ac_agent', 'embodies'); r('sv_ai', 'Serving', 'ac_human')
# infrastructure
r('ti_node', 'Realization', 'ti_infer'); r('ti_node', 'Realization', 'ti_ctr'); r('ti_node', 'Realization', 'ti_vec')
r('ti_node', 'Aggregation', 'ti_gpu'); r('ti_node', 'Aggregation', 'ti_sandbox'); r('ti_cloud', 'Aggregation', 'ti_node')
r('ti_node', 'Association', 'ti_net')
r('ti_infer', 'Serving', 'ap_genai'); r('ti_reg', 'Serving', 'ti_infer'); r('ti_lcm', 'Serving', 'ti_reg'); r('ti_ft', 'Serving', 'ti_lcm'); r('ti_train', 'Serving', 'ti_lcm'); r('ti_feat', 'Serving', 'ti_train')
r('ti_gw', 'Serving', 'ap_mcphost'); r('ti_gw', 'Serving', 'ap_agent')
r('ti_idp', 'Serving', 'ap_iam'); r('ti_tok', 'Serving', 'ap_iam'); r('ti_secret', 'Serving', 'ap_mcp_reg'); r('ti_secret', 'Serving', 'ap_mcp_case')
r('ti_log', 'Serving', 'ap_audit'); r('ti_trail', 'Serving', 'ap_audit'); r('ti_tel', 'Serving', 'ap_obs'); r('ti_mon', 'Serving', 'ap_obs')
r('ti_vec', 'Serving', 'ap_rag'); r('ti_graph', 'Serving', 'ap_rag'); r('ti_ctr', 'Serving', 'ap_mcp_reg'); r('ti_ctr', 'Serving', 'ap_mcp_case'); r('ti_ctr', 'Serving', 'ap_mcp_kb')
r('ti_art', 'Serving', 'ap_skills'); r('ti_vuln', 'Serving', 'ap_mcpreg'); r('ti_consent', 'Serving', 'ap_wallet'); r('ti_fw', 'Serving', 'ap_pasw')
r('ti_gov', 'Serving', 'ap_eval'); r('ti_sandbox', 'Association', 'ap_agent', 'runs code for')
# v0.2.0: interfaces, catalogues, agreements, requirements
r('ap_pasw', 'Composition', 'if_chat'); r('if_chat', 'Assignment', 'sv_ai')
r('ap_mcpreg', 'Realization', 'sv_apicat'); r('sv_apicat', 'Serving', 'ap_mcphost'); r('ap_mcpreg', 'Access', 'do_mcpmeta')
r('do_dscat', 'Aggregation', 'do_dcat'); r('do_ontocat', 'Aggregation', 'do_onto'); r('do_ontocat', 'Aggregation', 'do_corevoc')
r('do_map', 'Association', 'do_toolschema', 'maps to'); r('do_map', 'Association', 'do_corevoc', 'maps from')
r('ct_techiop', 'Association', 'is_mcp', 'fixes version and profile of'); r('ct_techiop', 'Association', 'is_a2a', 'fixes version and profile of')
r('ct_orgiop', 'Association', 'rl_delegate'); r('ct_orgiop', 'Association', 'rl_overseer')
r('ct_legiop', 'Association', 'la_aiact', 'allocates roles under'); r('bo_datalaw', 'Association', 'dp_aidata', 'constrains')
r('if_mcp', 'Realization', 'req_open'); r('if_a2a', 'Realization', 'req_open'); r('if_rest', 'Realization', 'req_open')
r('sa_tool', 'Realization', 'req_desc'); r('ap_mcpreg', 'Realization', 'req_desc'); r('ap_agreg', 'Realization', 'req_desc')
r('is_en301549', 'Association', 'if_chat', 'conforms to')

# AI Act / legal traceability: what realises which clause
for s, c in (('cap_lit', 'cl_art4'), ('dp_aidata', 'cl_art10'), ('ap_audit', 'cl_art12'), ('ti_trail', 'cl_art12'),
             ('proc_ho', 'cl_art14'), ('proc_ho', 'cl_gdpr22'), ('ap_eval', 'cl_art15'), ('ap_guard', 'cl_art15'),
             ('rl_deployer', 'cl_art26'), ('bo_aireg', 'cl_art49'), ('ap_pasw', 'cl_art50'), ('do_modelcard', 'cl_art53'),
             ('proc_inc', 'cl_art73'), ('ap_privacy', 'cl_gdpr25'), ('ti_vuln', 'cl_nis21'), ('do_aibom', 'cl_cra'),
             ('bi_chat', 'cl_wad4'), ('bo_govplan', 'cl_art26')):
    r(s, 'Realization', c)
r('as_fria', 'Association', 'bs_dps', 'assesses'); r('as_dpia', 'Association', 'bs_dps', 'assesses')
r('as_ieaa', 'Association', 'bs_dps', 'assesses'); r('as_risk', 'Association', 'bs_dps', 'classifies'); r('as_deleg', 'Association', 'rl_delegate', 'bounds')
# interoperability specifications: aggregation among specs, association to what conforms
r('is_mcp', 'Aggregation', 'is_mcpauth'); r('is_mcp', 'Aggregation', 'is_jsonrpc'); r('is_mcp', 'Aggregation', 'is_jsonschema')
for p in ('is_oauth21', 'is_pkce', 'is_asm', 'is_prm', 'is_ri', 'is_dcr'):
    r('is_mcpauth', 'Aggregation', p)
r('is_a2a', 'Aggregation', 'is_jsonrpc'); r('is_a2a', 'Aggregation', 'is_oauth21')
r('is_oidc', 'Association', 'is_oauth21', 'builds on'); r('is_tx', 'Association', 'is_oauth21', 'extends')
r('is_cpsvap', 'Association', 'is_corevoc', 'reuses')
for s, c in (('is_mcp', 'if_mcp'), ('is_mcp', 'ap_mcphost'), ('is_mcp', 'ap_mcp_reg'), ('is_mcp', 'ap_mcp_case'), ('is_mcp', 'ap_mcp_kb'),
             ('is_mcpauth', 'ap_iam'), ('is_oauth21', 'if_oauth'), ('is_oauth21', 'ap_iam'), ('is_tx', 'sv_authz'),
             ('is_prm', 'ap_mcp_reg'), ('is_oidc', 'sv_authn'), ('is_oid4vp', 'ap_wallet'), ('is_oid4vp', 'ap_credver'),
             ('is_a2a', 'if_a2a'), ('is_a2a', 'do_agentcard'), ('is_skills', 'rep_skill'), ('is_agentsmd', 'rep_agentsmd'),
             ('is_jsonschema', 'do_toolschema'), ('is_openapi', 'if_rest'), ('is_dcatap', 'do_dcat'), ('is_cpsvap', 'do_cpsv'),
             ('is_corevoc', 'do_corevoc'), ('is_croissant', 'do_croissant'), ('is_odrl', 'do_odrl'), ('is_prov', 'do_prov'),
             ('is_onnx', 'ti_reg'), ('is_otel', 'ap_obs'), ('is_otel', 'ti_tel'), ('is_spdx', 'do_aibom'), ('is_cdx', 'do_aibom'),
             ('is_c2pa', 'rep_c2pa'), ('is_owasp', 'ap_guard'), ('is_owasp', 'bo_secfw'), ('is_iso42001', 'bo_govplan'),
             ('is_iso23894', 'as_risk'), ('is_iso22989', 'do_aitax'), ('is_hs', 'cl_art15'), ('is_en301549', 'bi_chat')):
    r(s, 'Association', c, 'conforms to' if not s.startswith('is_iso') else 'applied in')

# numbered interaction flow (MCP + OAuth view)
FLOW = [
    ('f1', 'ap_pasw', 'Flow', 'ap_agent', '1. request, AI disclosed (Art. 50)'),
    ('f2', 'ap_agent', 'Flow', 'ap_genai', '2. plan with the model'),
    ('f3', 'ap_mcphost', 'Flow', 'ap_mcpreg', '3. find approved MCP server'),
    ('f4', 'ap_mcphost', 'Flow', 'ap_iam', '4. OAuth 2.1: PKCE + resource indicator'),
    ('f5', 'ap_mcphost', 'Flow', 'ap_mcp_reg', '5. tools/call with bearer token'),
    ('f6', 'ap_mcp_reg', 'Flow', 'ap_iam', '6. check audience and scopes'),
    ('f7', 'ap_agent', 'Flow', 'ap_audit', '7. log the action (Art. 12)'),
    ('f8', 'ap_agent', 'Association', 'proc_ho', '8. human approves before effect (Art. 14)'),
]

# ---------------------------------------------------------------- views
# view: name, doc, rows: list of rows; row: list of (group title, [keys], columns)
G = lambda t, ks, c=4: (t, ks, c)
keys_of = lambda pfx: [e['key'] for e in E if e['key'].startswith(pfx)]
legal_acts = [k for k, *_ in ACTS] + ['la_omni']
VIEWS = [
    ('Legal view', 'Legal acts, clauses and assessments that bind an AI-enabled digital public service. Orange = proposed ABB, not in EIRA v7.0.0.', [
        [G('Public policy', ['pol_aicont', 'pol_applyai', 'goal_trust', 'goal_iop', 'proc_drp'], 5)],
        [G('European legal acts (binding)', legal_acts, 6)],
        [G('Non-binding instruments and agreements', keys_of('nb_') + ['ag_coe', 'ag_mcc', 'na_impl'], 3),
         G('Assessments and machine-readable law', ['as_fria', 'as_dpia', 'as_ieaa', 'as_risk', 'as_deleg', 'rep_eli', 'bo_eurlex'], 2)],
        [G('Legal interoperability', ['ct_legiop', 'bo_datalaw'], 2)],
    ], False),
    ('Legal view - clauses', 'The clauses of the AI Act, GDPR, IEA, NIS2, CRA and WAD that shape the design.', [
        [G('Acts', ['la_aiact', 'la_gdpr', 'la_iea', 'la_nis2', 'la_cra', 'la_wad', 'la_omni', 'nb_defg', 'nb_prohg', 'nb_gpai'], 5)],
        [G('Clauses', [k for k, _ in CLAUSES], 5)],
        [G('Assessments', ['as_fria', 'as_dpia', 'as_ieaa', 'as_risk', 'as_deleg'], 5)],
    ], False),
    ('Organisational view', 'Who provides, deploys, oversees and uses the AI-assisted service, and the agreements between them.', [
        [G('Stakeholders', keys_of('st_'), 7)],
        [G('Actors and roles', ['ac_human', 'ac_agent', 'ac_citagent', 'rl_deployer', 'rl_provider', 'rl_overseer', 'rl_delegate', 'rl_consumer', 'rl_holder'], 5),
         G('Service', ['bs_dps', 'bf_prov', 'bc_model', 'bi_chat', 'bi_agentch', 'proc_ho', 'proc_inc', 'bo_case', 'req_expl'], 2)],
        [G('Strategy and governance', ['goal_strat', 'goal_dd', 'wp_road', 'cap_ai', 'cap_lit', 'bo_aireg', 'bo_govplan', 'bo_secfw', 'bo_privfw', 'bo_iopfw'], 5),
         G('Organisational agreements', [k for k in keys_of('ct_') if k not in ('ct_legiop', 'ct_techiop')], 2)],
    ], False),
    ('Semantic view', 'Vocabularies, metadata, policies and knowledge that agents and models use. Agent Skills and AGENTS.md are modelled as knowledge representations.', [
        [G('Data policies and agreements', ['dp_aidata', 'dp_priv', 'dp_open', 'dp_sec', 'sa_tool'], 5)],
        [G('Vocabularies and models', ['do_corevoc', 'do_cpsv', 'do_eurovoc', 'do_aitax', 'do_onto', 'do_odrl', 'do_toolschema'], 4),
         G('Metadata', ['do_dcat', 'do_croissant', 'do_modelcard', 'do_aibom', 'do_agentcard', 'do_mcpmeta', 'do_prov'], 3)],
        [G('Data and catalogues', ['do_base', 'do_train', 'do_eval', 'do_embed', 'do_dscat', 'do_ontocat', 'do_map'], 4),
         G('Knowledge for agents', ['rep_skill', 'rep_agentsmd', 'rep_prompt', 'rep_c2pa'], 4)],
    ], False),
    ('Technical view - application', 'Agent, tool servers (MCP), authorisation, retrieval, guardrails and registries.', [
        [G('Channels', ['ap_ids', 'ap_pasw', 'sv_front', 'if_chat', 'ap_wallet', 'ap_mt', 'sv_mt', 'sv_wallet'], 6)],
        [G('Agent', ['ap_agent', 'ap_mcphost', 'ap_genai', 'if_infer', 'sv_ai', 'ap_orch', 'sv_orch', 'if_a2a', 'ap_skills'], 3),
         G('Tool servers (MCP)', ['ap_mcp_reg', 'ap_mcp_case', 'ap_mcp_kb', 'if_mcp', 'sv_tool', 'ap_case', 'if_rest'], 3),
         G('Identity and authorisation', ['ap_iam', 'if_oauth', 'sv_authz', 'sv_authn', 'ap_credver', 'sv_cred'], 2)],
        [G('Trust, safety and knowledge', ['ap_guard', 'ap_privacy', 'sv_priv', 'ap_rag', 'sv_kd', 'ap_audit', 'sv_audit', 'ap_obs', 'ap_eval', 'sv_conf'], 5),
         G('Registries and agreements', ['ap_mcpreg', 'ap_agreg', 'sv_disc', 'sv_apicat', 'ct_techiop'], 3)],
    ], False),
    ('Technical view - infrastructure', 'Model lifecycle (EIRA v7 AI enablers), gateway, identity, logging and hosting.', [
        [G('AI infrastructure enablers (EIRA v7)', ['ti_infer', 'ti_reg', 'ti_lcm', 'ti_ft', 'ti_train', 'ti_feat', 'ti_mon', 'ti_gov'], 4),
         G('Data stores', ['ti_vec', 'ti_graph', 'ti_art'], 1)],
        [G('Security and identity', ['ti_gw', 'ti_fw', 'ti_idp', 'ti_tok', 'ti_secret', 'ti_consent', 'ti_vuln'], 4),
         G('Logging and telemetry', ['ti_log', 'ti_trail', 'ti_tel'], 1)],
        [G('Hosting', ['ti_cloud', 'ti_node', 'ti_gpu', 'ti_sandbox', 'ti_ctr', 'ti_net'], 6)],
    ], False),
    ('Interoperability specifications', 'Open specifications the SAT relies on. Property camss:assessment marks candidates for a CAMSS assessment.', [
        [G('Agent protocols and formats', [k for k, *_, g, _ in SPECS if g == 'agent'], 4),
         G('Identity and authorisation (OAuth family)', [k for k, *_, g, _ in SPECS if g == 'auth'], 3)],
        [G('Interoperability requirements', ['req_open', 'req_desc'], 2)],
        [G('Data and metadata', [k for k, *_, g, _ in SPECS if g == 'data'], 4),
         G('Trust and observability', [k for k, *_, g, _ in SPECS if g == 'trust'], 3),
         G('Management and harmonised standards', [k for k, *_, g, _ in SPECS if g == 'mgmt'], 2)],
    ], False),
    ('AI Act and GDPR traceability', 'Which part of the solution realises which clause.', [
        [G('Clauses', ['cl_art4', 'cl_art10', 'cl_art12', 'cl_art14', 'cl_art15', 'cl_art26', 'cl_art49', 'cl_art50', 'cl_art53', 'cl_art73', 'cl_gdpr22', 'cl_gdpr25', 'cl_nis21', 'cl_cra', 'cl_wad4'], 8)],
        [G('Realised by', ['cap_lit', 'dp_aidata', 'ap_audit', 'ti_trail', 'proc_ho', 'ap_eval', 'ap_guard', 'rl_deployer', 'bo_govplan', 'bo_aireg', 'ap_pasw', 'rep_c2pa', 'do_modelcard', 'proc_inc', 'ap_privacy', 'ti_vuln', 'do_aibom', 'bi_chat'], 9)],
    ], False),
    ('Proposed ABBs (gaps in EIRA v7.0.0)', 'New ABBs this SAT needs, each specialising the nearest EIRA v7.0.0 ABB of the same type (grey). The two processes have none: the only Business Process ABB in EIRA v7.0.0 does not fit.', None, True),
]


# ---------------------------------------------------------------- build
def main(src, out):
    eira = ET.parse(src).getroot()
    abbs = {}
    for e in eira.iter('element'):
        p = {q.get('key'): (q.get('value') or '') for q in e.findall('property')}
        if p.get('eira:concept') == 'eira:ArchitectureBuildingBlock':
            abbs[((e.get('name') or '').strip(), e.get(XSI).replace('archimate:', ''))] = e

    # every standard EIRA view of each ABB (some ABBs, e.g. Interoperability Specification, sit in several views);
    # the ITB rules EIRA-011 to 017 want each one as an eira:view value on the SBB
    STD_VIEWS = ('Legal view', 'Organisational view', 'Semantic view', 'Technical view - application', 'Technical view - infrastructure')
    views_by_type = {}
    for e in eira.iter('element'):
        t = [q.get('value') for q in e.findall('property') if q.get('key') == 'dct:type' and q.get('value')]
        v = [q.get('value').strip() for q in e.findall('property') if q.get('key') == 'eira:view' and q.get('value')]
        for tt in t:
            views_by_type.setdefault(tt.strip(), set()).update(x for x in v if x in STD_VIEWS)

    byk = {e['key']: e for e in E}
    # resolve ABBs
    used_abbs = {}   # (name,type) -> ET element (EIRA)
    profiles = {}    # (name,type) -> profile id
    for e in E:
        k = (e['abb'], e['type'])
        if e['abb'] in PROPOSED:
            assert PROPOSED[e['abb']][0] == e['type'], (e['key'], e['abb'])
            par = PROPOSED[e['abb']][1]
            if par:
                pk = (par, e['type'])
                assert pk in abbs, ('missing parent ABB', pk)
                used_abbs[pk] = abbs[pk]
        else:
            assert k in abbs, ('missing EIRA ABB', e['key'], k)
            used_abbs[k] = abbs[k]
        profiles[k] = sid('profile:' + '|'.join(k))

    # ---- EIRA High Level viewpoint: its ABBs, grouped by the EIRA grouping that holds them, and the SAT
    # elements that specialise each one (directly, via a more specific EIRA ABB, or via a proposed ABB)
    eid = {e.get('id'): e for e in eira.iter('element')}
    key_of = {a.get('id'): k for k, a in abbs.items()}
    # walk specialisations over all EIRA elements (a chain can pass through a non-ABB, e.g. European Legal Act ->
    # Jurisdiction -> Legal Act), keyed by (name, type)
    ekey = lambda i: key_of.get(i) or ((eid[i].get('name') or '').strip(), eid[i].get(XSI).replace('archimate:', ''))
    children = {}
    for e in eira.iter('element'):
        if e.get(XSI) == 'archimate:SpecializationRelationship' and e.get('source') in eid and e.get('target') in eid:
            children.setdefault(ekey(e.get('target')), set()).add(ekey(e.get('source')))
    def below(k):   # {descendant ABB: distance} along EIRA specialisations
        dist, todo = {k: 0}, [k]
        while todo:
            n = todo.pop(0)
            for c in children.get(n, ()):
                if c not in dist:
                    dist[c] = dist[n] + 1; todo.append(c)
        return dist
    hl = next(e for e in eira.iter('element') if e.get(XSI) == 'archimate:ArchimateDiagramModel' and e.get('name') == 'High Level viewpoint')
    hl_cells = []   # (grouping, y, x, abb key)
    def walk(node, grp, ox, oy):
        for c in node.findall('child'):
            b = c.find('bounds'); x, y = ox + int(b.get('x', 0)), oy + int(b.get('y', 0))
            el = eid.get(c.get('archimateElement'))
            g = grp
            if el is not None:
                t = el.get(XSI).replace('archimate:', '')
                if t == 'Grouping':
                    g = el.get('name') if el.get('name', '').endswith(' content') else grp   # keep the outer EIRA content grouping
                elif t != 'Junction' and el.get('id') in key_of:
                    hl_cells.append((grp, y, x, key_of[el.get('id')]))
            walk(c, g, x, y)
    walk(hl, 'Other', 0, 0)
    hl_keys = {k for *_, k in hl_cells}
    hl_map = {k: [] for k in hl_keys}
    for e in E:
        k = (e['abb'], e['type'])
        if e['abb'] in PROPOSED:
            par = PROPOSED[e['abb']][1]
            k = (par, e['type']) if par else None
        if k is None:
            continue
        cand = sorted((below(h)[k], h) for h in hl_keys if k in below(h))   # the most specific HL ABB wins
        if cand:
            h = cand[0][1]
            hl_map[h].append((e['key'], cand[0][0] == 0 and k == (e['abb'], e['type'])))
    for h in hl_keys:
        hl_map[h].sort(key=lambda kv: not kv[1])   # direct specialisations first
    for h in hl_keys:
        used_abbs.setdefault(h, abbs[h])
        profiles.setdefault(h, sid('profile:' + '|'.join(h)))

    X = []
    w = X.append
    q = lambda s: html.escape(s or '', quote=True)
    w('<?xml version="1.0" encoding="UTF-8"?>')
    w(f'<archimate:model xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xmlns:archimate="http://www.archimatetool.com/archimate" name="{q(TITLE)}" id="{sid("model")}" version="5.0.0">')

    FOLDER = {
        'BusinessActor': 'business', 'BusinessRole': 'business', 'BusinessCollaboration': 'business', 'BusinessInterface': 'business',
        'BusinessProcess': 'business', 'BusinessFunction': 'business', 'BusinessService': 'business', 'BusinessObject': 'business',
        'Contract': 'business', 'Representation': 'business',
        'ApplicationComponent': 'application', 'ApplicationInterface': 'application', 'ApplicationService': 'application', 'DataObject': 'application',
        'TechnologyService': 'technology', 'SystemSoftware': 'technology', 'Node': 'technology', 'Equipment': 'technology',
        'Facility': 'technology', 'CommunicationNetwork': 'technology',
        'Requirement': 'motivation', 'Goal': 'motivation', 'Assessment': 'motivation', 'Stakeholder': 'motivation',
        'Capability': 'strategy', 'CourseOfAction': 'strategy', 'WorkPackage': 'implementation_migration',
        'Location': 'other', 'Constraint': 'motivation', 'Principle': 'motivation', 'DataObject': 'application', 'Artifact': 'technology',
    }
    FNAME = {'strategy': 'Strategy', 'business': 'Business', 'application': 'Application', 'technology': 'Technology & Physical',
             'motivation': 'Motivation', 'implementation_migration': 'Implementation & Migration', 'other': 'Other'}

    def props_xml(d):
        return ''.join(f'<property key="{q(k)}" value="{q(v)}"/>' for k, v in d.items())

    # element XML per folder
    sat_xml, abb_xml, prop_xml = {f: [] for f in FNAME}, {f: [] for f in FNAME}, {f: [] for f in FNAME}
    eira_ids = {}
    for k, a in used_abbs.items():
        f = FOLDER[k[1]]
        eira_ids[k] = a.get('id')
        doc = a.findtext('documentation') or ''
        pr = ''.join(f'<property key="{q(p.get("key"))}" value="{q(p.get("value"))}"/>' for p in a.findall('property'))
        abb_xml[f].append(f'<element xsi:type="archimate:{k[1]}" name="{q(k[0])}" id="{a.get("id")}" profiles="{profiles.get(k) or sid("profile:"+"|".join(k))}"><documentation>{q(doc)}</documentation>{pr}</element>')
        profiles.setdefault(k, sid('profile:' + '|'.join(k)))
    prop_ids = {}
    for name, (typ, par, d) in PROPOSED.items():
        f = FOLDER[typ]
        i = sid('proposed:' + name); prop_ids[name] = i
        pr = props_xml({'eira:concept': 'eira:ArchitectureBuildingBlock', 'sat:status': 'proposed ABB, not in EIRA v7.0.0',
                        'skos:definition': d, 'skos:broader': par or '', 'eira:PURI': 'to be assigned',
                        **({} if par else {'sat:parentNote': 'No parent: EIRA v7.0.0 has one Business Process ABB (Digital-ready Policymaking), which does not fit.'})})
        prop_xml[f].append(f'<element xsi:type="archimate:{typ}" name="{q(name)}" id="{i}" profiles="{profiles[(name, typ)]}"><documentation>{q(d)}</documentation>{pr}</element>')

    VIEWNAME = {'Requirement': 'Legal view', 'CourseOfAction': 'Legal view', 'Assessment': 'Legal view'}
    for e in E:
        f = FOLDER[e['type']]
        k = (e['abb'], e['type'])
        a = used_abbs.get(k)
        ap = {q2.get('key'): (q2.get('value') or '') for q2 in a.findall('property')} if a is not None else {}
        # ITB EIRA validator convention: an SBB has eira:concept = eira:SolutionBuildingBlock and eira:ABB = the
        # ABB's dct:type (e.g. eira:InteroperabilitySpecificationContract); the PURI is kept in sat:abbPURI.
        # Elements on proposed ABBs are not EIRA SBBs (yet), so the validator does not treat them as such.
        prop_abb = e['abb'] in PROPOSED
        p = {'eira:concept': 'sat:ProposedSpecialisation' if prop_abb else 'eira:SolutionBuildingBlock',
             'sat:status': 'proposed ABB specialisation' if prop_abb else 'EIRA ABB specialisation',
             'eira:ABB': 'proposed: ' + e['abb'] if prop_abb else ap['dct:type'],
             'sat:abbPURI': ap.get('eira:PURI', ''), 'dct:type': ap.get('dct:type', 'proposed'),
             'eira:eifLayer': ap.get('eira:eifLayer', '')}
        sbb_views = [] if prop_abb else [v for v in STD_VIEWS if v in views_by_type.get(ap.get('dct:type', ''), set())]
        if not sbb_views and not prop_abb and ap.get('eira:view'):
            sbb_views = [ap['eira:view']]
        if not p['sat:abbPURI']:
            del p['sat:abbPURI']
        if e['url']:
            p['dct:source'] = e['url']
        p.update(e['props'])
        views_xml = ''.join(f'<property key="eira:view" value="{q(v)}"/>' for v in sbb_views)   # one value per EIRA view
        sat_xml[f].append(f'<element xsi:type="archimate:{e["type"]}" name="{q(e["name"])}" id="{sid(e["key"])}" profiles="{profiles[k]}"><documentation>{q(e["doc"])}</documentation>{props_xml(p)}{views_xml}</element>')

    for f, label in FNAME.items():
        w(f'<folder name="{q(label)}" id="{sid("folder:"+f)}" type="{f}">')
        if sat_xml[f]:
            w(f'<folder name="SAT AI" id="{sid("folder:sat:"+f)}">' + ''.join(sat_xml[f]) + '</folder>')
        if prop_xml[f]:
            w(f'<folder name="Proposed ABBs" id="{sid("folder:prop:"+f)}">' + ''.join(prop_xml[f]) + '</folder>')
        if abb_xml[f]:
            w(f'<folder name="EIRA v7.0.0 ABBs (reference)" id="{sid("folder:abb:"+f)}">' + ''.join(abb_xml[f]) + '</folder>')
        w('</folder>')

    # relations
    rel = []  # (id, type, srcid, tgtid, name, srckey, tgtkey)
    def ident(x):
        return sid(x) if x in byk else x
    seen = set()
    for s, t, d, n in R:
        key = f'rel:{s}:{t}:{d}'
        if key in seen:
            continue
        seen.add(key)
        assert s in byk and d in byk, ('unknown key', s, d)
        rel.append((sid(key), t, sid(s), sid(d), n, s, d))
    for fk, s, t, d, n in FLOW:
        rel.append((sid('flow:' + fk), t, sid(s), sid(d), n, s, d))
    # specialisations: SAT element -> ABB (EIRA or proposed); proposed -> EIRA parent
    spec = []
    for e in E:
        k = (e['abb'], e['type'])
        tgt = prop_ids[e['abb']] if e['abb'] in PROPOSED else eira_ids[k]
        spec.append((sid('spec:' + e['key']), 'Specialization', sid(e['key']), tgt, '', e['key'], None))
    for name, (typ, par, _) in PROPOSED.items():
        if par:
            spec.append((sid('spec:p:' + name), 'Specialization', prop_ids[name], eira_ids[(par, typ)], '', 'P:' + name, 'A:' + par + '|' + typ))
    w(f'<folder name="Relations" id="{sid("folder:relations")}" type="relations">')
    for i, t, s, d, n, *_ in rel + spec:
        extra = ' accessType="1"' if t == 'Access' else ''
        w(f'<element xsi:type="archimate:{t}Relationship" name="{q(n)}" id="{i}" source="{s}" target="{d}"{extra}/>')
    w('</folder>')

    # diagrams
    W, H, GX, GY, PAD, HEAD = 190, 80, 18, 18, 12, 28
    LABEL = '${name}\n«${specialization}»'
    PROPFILL = '#f9cb9c'
    proposed_keys = {e['key'] for e in E if e['abb'] in PROPOSED}

    def obj(oid, elid, x, y, w_=W, h_=H, fill=None):
        f = f' fillColor="{fill}"' if fill else ''
        return [f'<child xsi:type="archimate:DiagramObject" id="{oid}" targetConnections="__TC_{oid}__" archimateElement="{elid}"{f}>',
                f'<bounds x="{x}" y="{y}" width="{w_}" height="{h_}"/>',
                f'<feature name="labelExpression" value="{q(LABEL).replace(chr(10), "&#10;")}"/>', f'__SC_{oid}__', '</child>']

    w(f'<folder name="Views" id="{sid("folder:diagrams")}" type="diagrams">')
    for vname, vdoc, rows, is_gap in VIEWS:
        vid = sid('view:' + vname)
        parts = [f'<element xsi:type="archimate:ArchimateDiagramModel" name="{q(vname)}" id="{vid}"><documentation>{q(vdoc)}</documentation>']
        placed = {}  # element id -> diagram object id
        body = []
        y = 70
        body.append(f'<child xsi:type="archimate:Note" id="{sid("note:"+vname)}" textAlignment="1"><bounds x="12" y="12" width="900" height="48"/><content>{q(TITLE + " - " + vname + chr(10) + vdoc)}</content></child>')
        if is_gap:
            x = 12
            for i, (name, (typ, par, _)) in enumerate(PROPOSED.items()):
                col, row = i % 4, i // 4
                bx, by = 12 + col * (2 * W + 60), 70 + row * (H + 40)
                oid = sid(f'do:{vname}:{name}')
                body += obj(oid, prop_ids[name], bx, by, fill=PROPFILL)
                placed[prop_ids[name]] = oid
                if par:
                    pid = eira_ids[(par, typ)]
                    if pid not in placed:
                        poid = sid(f'do:{vname}:abb:{par}:{typ}')
                        body += obj(poid, pid, bx + W + 40, by, fill='#e6e6e6')
                        placed[pid] = poid
        else:
            for row in rows:
                x, rowh = 12, 0
                for title, ks, cols in row:
                    n = len(ks); rws = (n + cols - 1) // cols
                    gw = PAD * 2 + cols * W + (cols - 1) * GX
                    gh = HEAD + PAD + rws * H + (rws - 1) * GY + PAD
                    gid = sid(f'group:{vname}:{title}')
                    body.append(f'<child xsi:type="archimate:Group" id="{gid}" name="{q(title)}"><bounds x="{x}" y="{y}" width="{gw}" height="{gh}"/>')
                    for i, kk in enumerate(ks):
                        c, rr = i % cols, i // cols
                        oid = sid(f'do:{vname}:{kk}')
                        body += obj(oid, sid(kk), PAD + c * (W + GX), HEAD + rr * (H + GY), fill=PROPFILL if kk in proposed_keys else None)
                        placed[sid(kk)] = oid
                    body.append('</child>')
                    x += gw + 30
                    rowh = max(rowh, gh)
                y += rowh + 30
        # connections
        sc, tc = {}, {}
        allrel = rel + (spec if is_gap else [])
        is_flowview = False
        for i, t, s, d, n, sk, dk in allrel:
            if is_gap and t != 'Specialization':
                continue
            if not is_gap and i.startswith(sid('flow:')[:0]) and sk and str(sk).startswith('f') and False:
                pass
            if s in placed and d in placed:
                if not is_gap and (i in {sid('flow:' + f[0]) for f in FLOW}):
                    continue
                cid = sid(f'conn:{vname}:{i}')
                sc.setdefault(placed[s], []).append(f'<sourceConnection xsi:type="archimate:Connection" id="{cid}" source="{placed[s]}" target="{placed[d]}" archimateRelationship="{i}"/>')
                tc.setdefault(placed[d], []).append(cid)
        txt = '\n'.join(body)
        for oid in placed.values():
            txt = txt.replace(f'__SC_{oid}__', ''.join(sc.get(oid, [])))
            t_ = ' '.join(tc.get(oid, []))
            txt = txt.replace(f' targetConnections="__TC_{oid}__"', f' targetConnections="{t_}"' if t_ else '')
        parts.append(txt)
        parts.append('</element>')
        w('\n'.join(parts))

    # hand-laid views: high-level overview and the MCP + OAuth interaction
    def manual_view(vname, vdoc, layout, rel_filter):
        vid = sid('view:' + vname)
        body = [f'<child xsi:type="archimate:Note" id="{sid("note:"+vname)}" textAlignment="1"><bounds x="12" y="12" width="1100" height="48"/><content>{q(TITLE + " - " + vname + chr(10) + vdoc)}</content></child>']
        placed = {}
        for kk, x, y in layout:
            oid = sid(f'do:{vname}:{kk}')
            body += obj(oid, sid(kk), x, y, fill=PROPFILL if kk in proposed_keys else None)
            placed[sid(kk)] = oid
        sc, tc = {}, {}
        for i, t, s, d, n, sk, dk in rel:
            if s in placed and d in placed and rel_filter(i, t):
                cid = sid(f'conn:{vname}:{i}')
                sc.setdefault(placed[s], []).append(f'<sourceConnection xsi:type="archimate:Connection" id="{cid}" source="{placed[s]}" target="{placed[d]}" archimateRelationship="{i}"/>')
                tc.setdefault(placed[d], []).append(cid)
        txt = '\n'.join(body)
        for oid in placed.values():
            txt = txt.replace(f'__SC_{oid}__', ''.join(sc.get(oid, [])))
            t_ = ' '.join(tc.get(oid, []))
            txt = txt.replace(f' targetConnections="__TC_{oid}__"', f' targetConnections="{t_}"' if t_ else '')
        w(f'<element xsi:type="archimate:ArchimateDiagramModel" name="{q(vname)}" id="{vid}"><documentation>{q(vdoc)}</documentation>' + txt + '</element>')

    flow_ids = {sid('flow:' + f[0]) for f in FLOW}
    X0 = 12
    col = lambda c: X0 + c * (W + 80)
    manual_view('MCP and OAuth interaction', 'How an agent reaches a base registry through MCP with OAuth 2.1 authorisation, numbered 1 to 8, with the specifications that apply.', [
        ('rl_consumer', col(0), 110), ('bi_chat', col(0), 270), ('ap_pasw', col(0), 450),
        ('ap_agent', col(1), 450), ('ap_genai', col(1), 270), ('ap_mcphost', col(2), 450), ('ap_mcpreg', col(2), 270),
        ('ap_iam', col(3), 110), ('if_oauth', col(4), 110), ('is_tx', col(5), 110),
        ('if_mcp', col(4), 640), ('ap_mcp_reg', col(4), 450), ('do_base', col(5), 450),
        ('proc_ho', col(0), 640), ('ap_audit', col(1), 640), ('rl_overseer', col(0), 800), ('ac_human', col(1), 800),
        ('is_mcp', col(3), 640), ('is_pkce', col(5), 640),
        ('is_jsonrpc', col(2), 800), ('is_mcpauth', col(3), 800), ('is_oauth21', col(4), 800), ('is_ri', col(5), 800),
        ('is_dcr', col(3), 960), ('is_asm', col(4), 960), ('is_prm', col(5), 960),
    ], lambda i, t: i in flow_ids or t in ('Aggregation', 'Association', 'Assignment', 'Access', 'Serving') and i not in ())
    # ---- High level overview on the EIRA v7 High Level viewpoint
    vname = 'High level overview'
    vdoc = ('The EIRA v7.0.0 High Level viewpoint, filled in: each grey box is an EIRA ABB of that viewpoint, with below it '
            'the SAT elements that specialise it (at most three). Arrow = direct specialisation; no arrow = through a more '
            'specific EIRA ABB or a proposed ABB (orange), named in the label. An empty grey box is a gap in the SAT. Only relations inside one EIRA grouping are drawn.')
    body = [f'<child xsi:type="archimate:Note" id="{sid("note:"+vname)}" textAlignment="1"><bounds x="12" y="12" width="1300" height="80"/><content>{q(TITLE + " - " + vname + chr(10) + vdoc)}</content></child>']
    placed = {}
    MAXN, NOTEH = 3, 36
    LAYOUT = [['Legal Governance content', 'Legal Functional content'],
              ['Organisational Governance content', 'Organisational Functional content'],
              ['Semantic Governance content', 'Semantic Functional content'],
              ['Technical Governance content', 'Technical Application Functional content', 'Technical Infrastructure Functional content', 'Other']]
    groups = {}
    for g, y_, x_, k in sorted(hl_cells, key=lambda c: (c[1], c[2])):
        groups.setdefault(g, []).append(k)
    assert set(groups) <= {g for row in LAYOUT for g in row}, set(groups)
    y = 110
    for row in LAYOUT:
        x, rowh = 12, 0
        for title in row:
            ks = groups.get(title, [])
            if not ks:
                continue
            cols = min(len(ks), 4)
            rws = (len(ks) + cols - 1) // cols
            def cell_h(k):
                n = len(hl_map[k])
                return H + (GY + min(n, MAXN) * (H + 8) if n else 0) + (NOTEH if n > MAXN else 0)
            rowhs = [max(cell_h(k) for k in ks[r * cols:(r + 1) * cols]) for r in range(rws)]
            rowys = [HEAD + sum(rowhs[:r]) + r * GY for r in range(rws)]
            gw = PAD * 2 + cols * W + (cols - 1) * (GX + 20)
            gh = HEAD + PAD + sum(rowhs) + (rws - 1) * GY + PAD
            gid = sid(f'group:{vname}:{title}')
            body.append(f'<child xsi:type="archimate:Group" id="{gid}" name="{q(title)}"><bounds x="{x}" y="{y}" width="{gw}" height="{gh}"/>')
            for i, k in enumerate(ks):
                cx, cy = PAD + (i % cols) * (W + GX + 20), rowys[i // cols]
                aid = eira_ids[k]
                oid = sid(f'do:{vname}:abb:{k[0]}|{k[1]}')
                body += obj(oid, aid, cx, cy, fill='#e6e6e6')
                placed[aid] = oid
                sats = hl_map[k]
                for j, (kk, _) in enumerate(sats[:MAXN]):
                    soid = sid(f'do:{vname}:{kk}')
                    body += obj(soid, sid(kk), cx, cy + H + GY + j * (H + 8), fill=PROPFILL if kk in proposed_keys else None)
                    placed[sid(kk)] = soid
                if len(sats) > MAXN:
                    more = ', '.join(byk[kk]['name'] for kk, _ in sats[MAXN:])
                    body.append(f'<child xsi:type="archimate:Note" id="{sid(f"note:{vname}:{k}")}" textAlignment="1"><bounds x="{cx}" y="{cy + H + GY + MAXN * (H + 8)}" width="{W}" height="{NOTEH}"/><content>{q(f"and {len(sats) - MAXN} more: {more}")[:300]}</content></child>')
            body.append('</child>')
            x += gw + 30
            rowh = max(rowh, gh)
        y += rowh + 30
    grp_of = {}
    for g, ks in groups.items():
        for k in ks:
            grp_of[eira_ids[k]] = g
            for kk, _ in hl_map[k][:MAXN]:
                grp_of[sid(kk)] = g
    sc, tc = {}, {}
    direct = {sid(kk) for h in hl_keys for kk, d in hl_map[h][:MAXN] if d}
    for i, t, s_, d, n, *_ in rel + spec:
        if s_ in placed and d in placed and i not in flow_ids and (t != 'Specialization' or s_ in direct) and grp_of.get(s_) == grp_of.get(d):
            cid = sid(f'conn:{vname}:{i}')
            sc.setdefault(placed[s_], []).append(f'<sourceConnection xsi:type="archimate:Connection" id="{cid}" source="{placed[s_]}" target="{placed[d]}" archimateRelationship="{i}"/>')
            tc.setdefault(placed[d], []).append(cid)
    txt = '\n'.join(body)
    for oid in placed.values():
        txt = txt.replace(f'__SC_{oid}__', ''.join(sc.get(oid, [])))
        t_ = ' '.join(tc.get(oid, []))
        txt = txt.replace(f' targetConnections="__TC_{oid}__"', f' targetConnections="{t_}"' if t_ else '')
    w(f'<element xsi:type="archimate:ArchimateDiagramModel" name="{q(vname)}" id="{sid("view:" + vname)}"><documentation>{q(vdoc)}</documentation>' + txt + '</element>')
    w('</folder>')

    # profiles (Archi specializations)
    for (name, typ), pid in profiles.items():
        w(f'<profile name="{q(name)}" id="{pid}" conceptType="{typ}"/>')
    w(f'<purpose>{q("Solution Architecture Template for AI and agentic systems in digital public services, built on EIRA v7.0.0. Draft for discussion, not an official EIRA release. Reuses EIRA ABB definitions under the ISA Product License v1.4 (internal use).")}</purpose>')
    w('</archimate:model>')
    open(out, 'w').write('\n'.join(X))
    print(f'{len(E)} SAT elements, {len(PROPOSED)} proposed ABBs, {len(used_abbs)} EIRA ABBs, {len(rel)} relations, {len(spec)} specialisations, {len(VIEWS)+2} views -> {out}')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
