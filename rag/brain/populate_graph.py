"""Populate Neo4j knowledge graph from Milvus CVE and MITRE data."""
import os
import re
import time
from typing import Set, List
from neo4j import GraphDatabase
from pymilvus import connections, Collection, utility

MILVUS_HOST = os.environ.get("MILVUS_HOST", "127.0.0.1")
MILVUS_PORT = os.environ.get("MILVUS_PORT", "19530")
NEO4J_URI = os.environ.get("NEO4J_URI", "bolt://127.0.0.1:7687")
NEO4J_USER = os.environ.get("NEO4J_USER", "neo4j")
NEO4J_PASS = os.environ.get("NEO4J_PASS", "socgraph123")

STOPWORDS = {
    "the", "and", "for", "are", "but", "not", "you", "all", "can", "had",
    "her", "was", "one", "our", "out", "has", "have", "been", "some", "what",
    "which", "this", "that", "with", "from", "they", "will", "would", "about",
    "their", "there", "been", "could", "other", "than", "into", "also", "its",
    "over", "such", "only", "where", "when", "then", "each", "than", "them",
    "these", "those", "very", "just", "because", "after", "before", "while",
    "without", "within", "between", "through", "during", "under", "before",
    "after", "above", "below", "more", "most", "much", "many", "some", "any",
    "both", "each", "few", "neither", "should", "against", "does", "down",
}
PRODUCT_PATTERNS = [
    re.compile(r"(?:in|for|on|of)\s+([A-Z][a-zA-Z0-9_.]+(?:\s+[A-Z][a-zA-Z0-9_.]+)?(?: \d+(?:\.\d+)*)?)"),
    re.compile(r"([A-Z][a-zA-Z0-9]+(?:\s+[A-Z][a-zA-Z0-9]+)?)\s+(\d+(?:\.\d+)*)"),
]


def connect_milvus():
    connections.connect(host=MILVUS_HOST, port=MILVUS_PORT, timeout=10)


def fetch_all(collection_name: str, fields: List[str]) -> List[dict]:
    if not utility.has_collection(collection_name):
        print(f"  Collection {collection_name} not found")
        return []
    col = Collection(collection_name)
    col.load()
    count = col.num_entities
    if count <= 0:
        print(f"  {collection_name}: 0 entities in Milvus, trying query fallback")
        try:
            results = col.query(expr="", output_fields=fields, limit=10000)
            print(f"  {collection_name}: got {len(results)} via query")
            return results
        except Exception as e:
            print(f"  {collection_name} query error: {e}")
            return []
    limit = min(count, 5000)
    results = col.query(expr="", output_fields=fields, limit=limit)
    print(f"  {collection_name}: fetched {len(results)} entities")
    return results


def extract_keywords(text: str, min_len: int = 3) -> Set[str]:
    if not text:
        return set()
    words = re.findall(r"[a-zA-Z][a-zA-Z0-9_]{2,}", text)
    return {w.lower() for w in words if w.lower() not in STOPWORDS and len(w) >= min_len}


def extract_products(text: str) -> Set[str]:
    if not text:
        return set()
    products = set()
    for pat in PRODUCT_PATTERNS:
        for m in pat.finditer(text):
            name = m.group(1).strip()
            if 3 <= len(name) <= 60:
                products.add(name.lower())
    return products


def main():
    print("=== Graph Population Script ===")
    connect_milvus()
    driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASS))
    driver.verify_connectivity()
    print("Connected to Neo4j")

    with driver.session() as session:
        session.run("MATCH (n) DETACH DELETE n")
        print("Cleared existing graph")

    # Load CVE data
    print("\nFetching CVEs from Milvus...")
    cve_fields = ["cve_id", "description", "content_hash"]
    cves = fetch_all("nvd_cve", cve_fields)
    # Some fields may have different names; try alternate
    if not cves:
        cves = fetch_all("nvd_cve", ["cve_id", "description", "content_hash"])

    # Load MITRE data
    print("\nFetching MITRE techniques from Milvus...")
    mitre_fields = ["attack_id", "name", "tactics"]
    techniques = fetch_all("mitre_attack", mitre_fields)

    cve_count = 0
    tech_count = 0
    product_count = 0
    keyword_count = 0

    batch = []
    BATCH_SIZE = 500

    def flush_batch():
        nonlocal batch
        if not batch:
            return
        with driver.session() as session:
            for q in batch:
                session.run(q)
        batch = []

    with driver.session() as session:
        # Create CVEs
        print(f"\nCreating {len(cves)} CVE nodes...")
        for cve in cves:
            cve_id = cve.get("cve_id") or cve.get("id", "")
            desc = cve.get("description") or ""
            q = (
                f"MERGE (c:CVE {{id: $cve_id}}) "
                f"SET c.description = $desc"
            )
            session.run(q, cve_id=cve_id, desc=desc[:8000])
            cve_count += 1

            # Products from description
            products = extract_products(desc)
            for prod in products:
                session.run(
                    "MERGE (p:Product {name: $name})",
                    name=prod,
                )
                session.run(
                    "MATCH (c:CVE {id: $cve_id}), (p:Product {name: $name}) "
                    "MERGE (c)-[:AFFECTS]->(p)",
                    cve_id=cve_id, name=prod,
                )
                product_count += 1

            # Keywords from description
            keywords = extract_keywords(desc)
            for kw in keywords:
                session.run(
                    "MERGE (k:Keyword {word: $word})",
                    word=kw,
                )
                session.run(
                    "MATCH (c:CVE {id: $cve_id}), (k:Keyword {word: $word}) "
                    "MERGE (c)-[:MENTIONS]->(k)",
                    cve_id=cve_id, word=kw,
                )

        # Create MITRE techniques
        print(f"Creating {len(techniques)} Technique nodes...")
        for tech in techniques:
            attack_id = tech.get("attack_id") or tech.get("id", "")
            name = tech.get("name") or ""
            tactics_str = tech.get("tactics") or ""
            q = (
                f"MERGE (t:Technique {{id: $id}}) "
                f"SET t.name = $name, t.tactics = $tactics"
            )
            session.run(q, id=attack_id, name=name, tactics=tactics_str)
            tech_count += 1

            # Link to tactics
            for tac_name in tactics_str.split(","):
                tac_name = tac_name.strip()
                if tac_name:
                    session.run("MERGE (tc:Tactic {name: $name})", name=tac_name)
                    session.run(
                        "MATCH (t:Technique {id: $tid}), (tc:Tactic {name: $tname}) "
                        "MERGE (t)-[:BELONGS_TO]->(tc)",
                        tid=attack_id, tname=tac_name,
                    )

            # Keywords from name + description
            text = f"{name}"
            keywords = extract_keywords(text)
            for kw in keywords:
                session.run("MERGE (k:Keyword {word: $word})", word=kw)
                session.run(
                    "MATCH (t:Technique {id: $tid}), (k:Keyword {word: $word}) "
                    "MERGE (t)-[:MENTIONS]->(k)",
                    tid=attack_id, word=kw,
                )

        # Link CVEs and techniques via shared keywords
        print("Linking CVEs and techniques via shared keywords...")
        result = session.run(
            """
            MATCH (c:CVE)-[:MENTIONS]->(k:Keyword)<-[:MENTIONS]-(t:Technique)
            WITH c, t, count(k) AS shared
            WHERE shared >= 2
            MERGE (t)-[:MITIGATES]->(c)
            RETURN count(*) AS links
            """
        )
        for r in result:
            print(f"  Created {r['links']} MITIGATES relationships")

    print("\n=== Population Complete ===")
    print(f"  CVE nodes: {cve_count}")
    print(f"  Technique nodes: {tech_count}")
    print(f"  Product nodes: {product_count}")
    print(f"  Keyword nodes: linked via shared keywords")

    driver.close()


if __name__ == "__main__":
    main()
