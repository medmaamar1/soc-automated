import os, sys, time, re, json
os.environ.setdefault('MILVUS_HOST', 'milvus')
os.environ.setdefault('MILVUS_PORT', '19530')
os.environ.setdefault('NEO4J_URI', 'bolt://neo4j:7687')
os.environ.setdefault('NEO4J_USER', 'neo4j')
os.environ.setdefault('NEO4J_PASS', 'socgraph123')

from pymilvus import MilvusClient
from neo4j import GraphDatabase

MILVUS_HOST = os.environ['MILVUS_HOST']
MILVUS_PORT = os.environ['MILVUS_PORT']
NEO4J_URI = os.environ['NEO4J_URI']
NEO4J_USER = os.environ['NEO4J_USER']
NEO4J_PASS = os.environ['NEO4J_PASS']

STOPWORDS = {'the','and','for','are','but','not','you','all','can','had','her','was','one','our','out','has','have','been','some','what','which','this','that','with','from','they','will','would','about','their','there','been','could','other','than','into','also','its','over','such','only','where','when','then','each','than','them','these','those','very','just','because','after','before','while','without','within','between','through','during','under','before','after','above','below','more','most','much','many','some','any','both','each','few','neither','should','against','does','down'}

def extract_keywords(text, min_len=3):
    if not text: return set()
    words = re.findall(r'[a-zA-Z][a-zA-Z0-9_]{2,}', text)
    return {w.lower() for w in words if w.lower() not in STOPWORDS and len(w) >= min_len}

print('=== Neo4j Graph Re-population ===')
print('Connecting to Milvus via MilvusClient...')
client = MilvusClient(uri=f'http://{MILVUS_HOST}:{MILVUS_PORT}')

cves = client.query(collection_name='nvd_cve', filter='cve_id != ""', output_fields=['cve_id', 'description', 'content_hash'], limit=10000)
print(f'nvd_cve: fetched {len(cves)}')
techniques = client.query(collection_name='mitre_attack', filter='attack_id != ""', output_fields=['attack_id', 'name', 'tactics'], limit=10000)
print(f'mitre_attack: fetched {len(techniques)}')

print('Connecting to Neo4j...')
driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASS))
driver.verify_connectivity()
print('  Connected to Neo4j')

with driver.session() as session:
    session.run('MATCH (n) DETACH DELETE n')
    print('  Cleared existing graph')

    # Batch insert CVEs
    BATCH = 100
    print(f'Creating {len(cves)} CVE nodes...')
    for i in range(0, len(cves), BATCH):
        batch = cves[i:i+BATCH]
        with driver.session() as s:
            for cve in batch:
                cve_id = cve.get('cve_id') or cve.get('id', '')
                desc = cve.get('description') or ''
                s.run('MERGE (c:CVE {id: $id}) SET c.description = $desc', id=cve_id, desc=desc[:8000])
        if (i // BATCH) % 5 == 0:
            print(f'  Created {min(i+BATCH, len(cves))}/{len(cves)} CVEs')

    # Batch insert techniques
    print(f'Creating {len(techniques)} Technique nodes...')
    for i in range(0, len(techniques), BATCH):
        batch = techniques[i:i+BATCH]
        with driver.session() as s:
            for tech in batch:
                attack_id = tech.get('attack_id') or tech.get('id', '')
                name = tech.get('name') or ''
                tactics_str = tech.get('tactics') or ''
                s.run('MERGE (t:Technique {id: $id}) SET t.name = $name, t.tactics = $tactics', id=attack_id, name=name, tactics=tactics_str)
        if (i // BATCH) % 5 == 0:
            print(f'  Created {min(i+BATCH, len(techniques))}/{len(techniques)} techniques')

    # Process products and keywords in batches
    print('Processing CVE keywords and products...')
    for i in range(0, len(cves), BATCH):
        batch = cves[i:i+BATCH]
        with driver.session() as s:
            for cve in batch:
                cve_id = cve.get('cve_id') or cve.get('id', '')
                desc = cve.get('description') or ''
                keywords = extract_keywords(desc)
                for kw in keywords:
                    s.run('MERGE (k:Keyword {word: $word}) MERGE (c:CVE {id: $cid}) MERGE (c)-[:MENTIONS]->(k)', word=kw, cid=cve_id)

    print('Processing Technique keywords...')
    for i in range(0, len(techniques), BATCH):
        batch = techniques[i:i+BATCH]
        with driver.session() as s:
            for tech in batch:
                attack_id = tech.get('attack_id') or tech.get('id', '')
                name = tech.get('name') or ''
                tactics_str = tech.get('tactics') or ''
                keywords = extract_keywords(name)
                for kw in keywords:
                    s.run('MERGE (k:Keyword {word: $word}) MERGE (t:Technique {id: $tid}) MERGE (t)-[:MENTIONS]->(k)', word=kw, tid=attack_id)
                for tac_name in tactics_str.split(','):
                    tac_name = tac_name.strip()
                    if tac_name:
                        s.run('MERGE (tc:Tactic {name: $name}) MERGE (t:Technique {id: $tid}) MERGE (t)-[:BELONGS_TO]->(tc)', name=tac_name, tid=attack_id)

    print('Linking CVEs and techniques via shared keywords...')
    result = session.run("""
        MATCH (c:CVE)-[:MENTIONS]->(k:Keyword)<-[:MENTIONS]-(t:Technique)
        WITH c, t, count(k) AS shared
        WHERE shared >= 2
        MERGE (t)-[:MITIGATES]->(c)
        RETURN count(*) AS links
    """)
    for r in result:
        print(f'  Created {r["links"]} MITIGATES relationships')

print('=== Done ===')
driver.close()
