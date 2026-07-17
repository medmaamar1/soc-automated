1. MITRE ATT&CK
What It Is
MITRE ATT&CK is a globally accessible knowledge base of adversary tactics and techniques based
on real-world observations. It is organized into a matrix where columns are Tactics (the
adversary's goal) and rows are Techniques (how they achieve it). It is the backbone of the
entire RAG system — every other source is supplementary to it.
What Data It Contains
Techniques
Each technique has a unique ID (e.g. T1059.001), a full name, a plain-language description of
what the attacker does, and the kill chain phase it belongs to: Initial Access, Execution,
Persistence, Privilege Escalation, Defense Evasion, Credential Access, Discovery, Lateral
Movement, Collection, C2, Exfiltration, or Impact.
Detection Guidance
For each technique, ATT&CK documents what logs, signals, and data sources a defender should
monitor to catch it in action. This is what the explanation role uses to tell an analyst what
to look for next after a detection fires.
Mitigations
Specific countermeasures and security controls mapped to each technique. Used by the response
role to recommend defensive actions beyond just reactive containment.
Platforms
Which operating systems and environments each technique applies to: Windows, Linux, macOS,
Cloud, Network, Containers. Used for asset-context filtering — a technique that only applies
to Windows is less relevant if the alerted host runs Linux.
Threat Actor Groups
Real-world APT groups and criminal actors known to use each technique, with references to
specific campaigns. This is what gives the explanation role the "who likely did this" context.
Software / Malware
Specific tools and malware families that implement each technique. Useful for correlating
behavioral detections with known threat tooling.
Technique Relationships
Which techniques are commonly chained together in the same attack. Used to generate the
"related indicators to look for" section of the explanation output.
What It Does for Your System
For the explanation role: ATT&CK transforms a raw detection label into a meaningful narrative.
When the model fires T1498, ATT&CK tells the system what a network DoS means tactically, what
the attacker is trying to accomplish, which threat actors use this technique, and what the
defender should check next.
For the response role: ATT&CK technique IDs are the index keys that link every detected event
to the correct response playbook. Without this mapping, the other sources have no way to know
which playbook is relevant.
How to Access It
bashpip install mitreattack-python
pythonfrom mitreattack.stix20 import MitreAttackData

# Load the local STIX file (download once, sync weekly)
attack = MitreAttackData("enterprise-attack.json")

# Get a technique by ATT&CK ID
technique = attack.get_technique_by_attack_id("T1498")

# Get all techniques for a tactic
techniques = attack.get_techniques_by_tactic("impact", "enterprise-attack")

# Get threat actor groups that use this technique
groups = attack.get_groups_using_technique(technique.id)

# Get mitigations for this technique
mitigations = attack.get_mitigations_mitigating_technique(technique.id)

# Get software/malware that implements this technique
software = attack.get_software_using_technique(technique.id)
Download the STIX file from:
https://github.com/mitre/cti/raw/master/enterprise-attack/enterprise-attack.json
Sync Schedule
MITRE releases ATT&CK updates every 6 months (versioned). Run a weekly job that checks the
latest commit hash on the GitHub repo and re-ingests changed objects only.



2. NIST SP 800-61 — Incident Response Guide
What It Is
NIST Special Publication 800-61 is the US government's Computer Security Incident Handling
Guide. It defines a structured four-phase incident response lifecycle and provides concrete
guidance on what actions to take at each stage. Because the system has no internal runbooks
yet, this document serves as the runbook substitute for the response role.
What Data It Contains
IR Lifecycle Framework
The four phases with detailed sub-steps:

Preparation: Building IR capability, establishing policies, setting up tools and contacts
Detection & Analysis: Identifying incidents, assessing scope, prioritizing response
Containment / Eradication / Recovery: Stopping the spread, removing the threat, restoring
normal operations
Post-Incident Activity: Lessons learned, documentation, process improvement

Incident Prioritization Criteria
How to score incident severity based on three dimensions: functional impact (effect on
business operations), information impact (data sensitivity affected), and recoverability
(how long and how hard it is to restore).
Containment Strategies
Guidance on choosing between immediate containment (disconnect and isolate now) versus
monitored containment (watch and gather evidence first) based on the attack type, asset
criticality, and whether attribution is needed.
Evidence Collection
Procedures for preserving forensic artifacts in the correct order of volatility, maintaining
chain of custody, and documenting the state of the system before any remediation actions.
Notification and Escalation
Who to notify, at what point, and what information to include — covering internal escalation,
management reporting, law enforcement contact, and regulatory disclosure considerations.
Attack-Specific Handling
Dedicated sections for: DoS and DDoS attacks, unauthorized access, malicious code incidents,
and inappropriate usage — directly matching the attack categories covered by your detection
model.
What It Does for Your System
NIST 800-61 gives the response role a structured, defensible framework. Rather than
ad-hoc recommendations, the system grounds its response suggestions in a recognized IR
methodology. It also informs the sequencing of semi-automated actions — containment before
eradication, evidence collection before remediation — which is important for the human
approval workflow to present actions in the right order.
How to Access It
Free direct download, no registration required:
https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-61r2.pdf
Parse the PDF at ingestion time using unstructured or docling. Split chunks at section
headings and tag each chunk with the IR phase it covers and the relevant attack categories.
Sync Schedule
NIST 800-61 is updated infrequently (r2 has been current since 2012). Re-ingest manually
when a new revision is published. Monitor https://csrc.nist.gov/publications for updates.



3. Community Incident Response Playbooks
What They Are
Open-source, community-maintained collections of incident response procedures contributed by
security practitioners. Unlike NIST which is framework-level guidance, these are operational
step-by-step procedures for specific attack types — much closer to what an internal runbook
looks like.

Source A: CERT Société Générale — IRM
Repository: https://github.com/certsocietegenerale/IRM
bashgit clone https://github.com/certsocietegenerale/IRM
What It Contains
DDoS Response Playbook:

Detection and traffic pattern analysis
Upstream ISP / CDN provider coordination and traffic scrubbing requests
On-premise rate limiting and ACL configuration
Service degradation communication procedures
Recovery validation and traffic normalization checks

Brute Force Response Playbook:

Account lockout threshold review and enforcement
Source IP blocking and geo-restriction procedures
Affected account credential reset workflow
Log analysis to determine if any attempt succeeded
MFA enforcement recommendations post-incident

Web Application Attack Response Playbook:

WAF rule creation and deployment for active attack signatures
HTTP request log analysis to identify attack payload patterns
Vulnerable parameter and endpoint identification
Emergency patching or virtual patching via WAF
Developer notification and code remediation guidance

Malware / Botnet Response Playbook:

Host isolation and network quarantine procedures
C2 domain and IP blocking at firewall / DNS level
Memory and disk artifact collection
Persistence mechanism identification and removal
Reimage vs. remediate decision criteria

Each playbook is structured consistently with five phases: Identification, Containment,
Eradication, Recovery, and Lessons Learned.

Source B: Counteractive — Incident Response Plan Template
Repository: https://github.com/counteractive/incident-response-plan-template
bashgit clone https://github.com/counteractive/incident-response-plan-template
What It Contains
Role-Based Procedures:

Incident Commander responsibilities: declaring incidents, coordinating response, making
containment/escalation decisions
Technical Responder procedures: hands-on investigation, log analysis, system actions
Communications Lead: internal stakeholder updates, external notifications, PR handling

Communication Templates:

Internal escalation message templates for different severity levels
External customer and partner notification templates
Regulatory disclosure draft language

Decision Trees:

When to involve legal counsel
When to notify regulators (GDPR, sector-specific)
When to engage law enforcement
When to bring in external IR retainer

Attack-Specific Playbooks:

Unauthorized access and account compromise
Data breach and exfiltration
Ransomware and destructive attack
Service disruption (overlaps with your DoS/DDoS coverage)

What These Playbooks Do for Your System
These are the primary source for the response role's concrete action recommendations. When
the detection model fires a DDoS alert, the RAG retrieves the DDoS playbook from IRM,
extracts the applicable actions (rate limiting, upstream coordination, ACL changes), and
presents them as the semi-automated response plan with the appropriate risk levels and
approval gates. They are more operationally useful than NIST for the response role because
they contain actual actions rather than frameworks.
Sync Schedule
Weekly git pull. Use git diff to identify changed playbooks and re-ingest only those.



4. CISA Known Exploited Vulnerabilities (KEV)
What It Is
The CISA KEV catalog is a curated list maintained by the US Cybersecurity and Infrastructure
Security Agency of CVEs that have been confirmed exploited in real-world attacks. It is
updated continuously as new exploitation evidence emerges and is considered the most
authoritative signal for vulnerability prioritization available publicly.
What Data It Contains
Each entry in the catalog contains:
FieldDescriptioncveIDThe CVE identifier (e.g. CVE-2024-12345)vendorProjectThe vendor or project affected (e.g. Apache, Microsoft, Cisco)productThe specific product namevulnerabilityNameShort human-readable name for the vulnerabilitydateAddedWhen CISA confirmed active exploitationshortDescriptionPlain-language explanation of what the vulnerability enablesrequiredActionWhat organizations must do to remediatedueDateRemediation deadline (originally for federal agencies)knownRansomwareCampaignUseWhether ransomware groups have actively used this CVE
What It Does for Your System
CISA KEV is a severity escalation signal for the explanation role. If a detected attack
correlates to a CVE on the KEV list, the system knows this is not just theoretically
dangerous but actively exploited right now. This changes the explanation output:
Without KEV: "This technique exploits a known vulnerability in the target service."
With KEV: "This technique exploits CVE-2024-XXXX, which CISA has confirmed is actively
exploited by real attackers as of [dateAdded]. Ransomware groups are known to use this
vulnerability. Immediate patching is required."
That is a materially different explanation that changes analyst urgency and response priority.
How to Access It
Single HTTP call, returns the complete JSON catalog:
pythonimport requests

url = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"
kev_data = requests.get(url).json()

# kev_data["vulnerabilities"] is the list of all entries
for entry in kev_data["vulnerabilities"]:
    print(entry["cveID"], entry["vendorProject"], entry["dateAdded"])
The file is small (~2MB). Pull it daily. Use the dateAdded field to diff against your
current index and re-ingest only new entries.
When It Is and Is Not Useful
Useful: When the detection model fires on an exploit-based attack and a CVE can be correlated
to the target service or observed payload. Most relevant for Web Attack detections (T1190)
where a specific vulnerable application version is involved.
Not useful: For purely behavioral detections like DDoS (T1498), port scans (T1046), or
brute force (T1110) where no specific CVE is involved. Do not retrieve KEV data for these
alert types — it adds noise with no signal.
Sync Schedule
Daily pull. The catalog is updated frequently during periods of active threat activity.

5. Summary
What Each Source Contributes
SourcePrimary RoleAttack Types CoveredUpdate FrequencyCostMITRE ATT&CKExplanationAll (DoS, BruteForce, Scan, Web, Botnet)Every 6 monthsFreeNIST SP 800-61Response structureAll (generic IR framework)InfrequentFreeIRM PlaybooksResponse actionsDoS, BruteForce, Web, BotnetCommunity-drivenFreeCounteractive IRResponse roles/commsAll (generic)Community-drivenFreeCISA KEVSeverity signalVulnerability-correlated onlyContinuousFree
Retrieval Priority Order
When an alert arrives, the RAG retrieves from sources in this order:

MITRE ATT&CK — always retrieved first, regardless of alert type
Community playbooks — response actions specific to the detected attack category
NIST 800-61 — IR phase guidance to structure the response workflow
CISA KEV — only when the alert includes a CVE correlation (Web Attacks primarily)


6. Ingestion Pipeline
Step 1: Fetch and Parse
SourceMethodMITRE ATT&CKmitreattack-python — no PDF parsing needed, native STIX objectsNIST 800-61PDF parsed with unstructured or docling, split at section headingsIRM PlaybooksMarkdown files from git clone, split at heading boundariesCounteractiveMarkdown files from git clone, split at heading boundariesCISA KEVStructured JSON — each entry becomes one chunk directly
Step 2: Metadata Tagging
Each chunk is tagged at ingestion time. Native metadata comes from the source directly.
Derived metadata is extracted by a lightweight LLM call during ingestion.
pythondef extract_metadata(chunk_text: str) -> dict:
    prompt = f"""
    Given this cybersecurity document chunk, extract as JSON only:
    - technique_ids: list of relevant ATT&CK IDs (e.g. ["T1498", "T1499"])
    - attack_categories: list from [ddos, bruteforce, portscan, webattack, botnet, infiltration]
    - ir_phase: one of [preparation, detection, containment, eradication, recovery, postincident]
    - severity: one of [critical, high, medium, low, informational]
    - platforms: list from [windows, linux, macos, cloud, network]

    Chunk: {chunk_text}
    """
    # call LLM here, parse JSON response
Full metadata schema per chunk:
FieldTypeSourcesourcestringHardcoded per sourcetechnique_idslist[string]ATT&CK native / LLM-derivedattack_categorieslist[string]LLM-derivedir_phasestringLLM-derivedseveritystringATT&CK impact fields / CVSS / LLMplatformslist[string]ATT&CK native / LLM-derivedlast_updateddateSource publication / file mod dateconfidencestringhigh (native) / medium (LLM-derived)
Step 3: Chunk and Embed

Chunk size: 400–600 tokens with 80-token overlap
Each chunk stored in vector store with all metadata fields attached
Metadata fields used as filters at retrieval time to narrow results to relevant attack type

Step 4: Sync Schedule
SourceFrequencyMethodMITRE ATT&CKWeeklyCheck GitHub commit hash, re-ingest changed objectsNIST 800-61ManualOn new revision publicationIRM PlaybooksWeeklygit pull + diff, re-ingest changed filesCounteractiveWeeklygit pull + diff, re-ingest changed filesCISA KEVDailyFull pull, diff on dateAdded field