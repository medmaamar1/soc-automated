import os
from typing import List, Dict
from neo4j import GraphDatabase

NEO4J_URI = os.environ.get("NEO4J_URI", "bolt://127.0.0.1:7687")
NEO4J_USER = os.environ.get("NEO4J_USER", "neo4j")
NEO4J_PASS = os.environ.get("NEO4J_PASS", "socgraph123")


class GraphRetriever:
    def __init__(self, uri: str = None, user: str = None, password: str = None):
        self.uri = uri or NEO4J_URI
        self.user = user or NEO4J_USER
        self.password = password or NEO4J_PASS
        self.driver = None
        try:
            self.driver = GraphDatabase.driver(self.uri, auth=(self.user, self.password))
            self.driver.verify_connectivity()
        except Exception as e:
            print(f"Neo4j connection error: {e}")

    def close(self):
        if self.driver:
            self.driver.close()

    def get_related_techniques(self, cve_id: str) -> List[Dict]:
        if not self.driver:
            return []
        with self.driver.session() as session:
            result = session.run(
                """
                MATCH (c:CVE {id: $cve_id})<-[:MITIGATES]-(t:Technique)
                RETURN t.id AS id, t.name AS name, t.tactics AS tactics, 'technique' AS type
                LIMIT 10
                """,
                cve_id=cve_id,
            )
            return [dict(r) for r in result]

    def get_related_cves(self, technique_id: str) -> List[Dict]:
        if not self.driver:
            return []
        with self.driver.session() as session:
            result = session.run(
                """
                MATCH (t:Technique {id: $tid})-[:MITIGATES]->(c:CVE)
                RETURN c.id AS id, c.description AS description, 'cve' AS type
                LIMIT 10
                """,
                tid=technique_id,
            )
            return [dict(r) for r in result]

    def search_by_keywords(self, keywords: List[str], limit: int = 10) -> List[Dict]:
        if not self.driver or not keywords:
            return []
        with self.driver.session() as session:
            result = session.run(
                """
                MATCH (k:Keyword)<-[:MENTIONS]-(n)
                WHERE k.word IN $keywords
                RETURN n.id AS id, n.name AS name,
                       labels(n) AS labels,
                       k.word AS matched_keyword
                LIMIT $limit
                """,
                keywords=[w.lower() for w in keywords],
                limit=limit,
            )
            return [dict(r) for r in result]

    def get_similar_via_keywords(self, cve_id: str, limit: int = 5) -> List[Dict]:
        if not self.driver:
            return []
        with self.driver.session() as session:
            result = session.run(
                """
                MATCH (c:CVE {id: $cve_id})-[:MENTIONS]->(k:Keyword)<-[:MENTIONS]-(other)
                WHERE other.id <> $cve_id
                RETURN other.id AS id,
                       labels(other) AS labels,
                       count(k) AS shared_keywords,
                       collect(k.word) AS keywords
                ORDER BY shared_keywords DESC
                LIMIT $limit
                """,
                cve_id=cve_id,
                limit=limit,
            )
            return [dict(r) for r in result]

    def get_products_for_cve(self, cve_id: str) -> List[str]:
        if not self.driver:
            return []
        with self.driver.session() as session:
            result = session.run(
                "MATCH (c:CVE {id: $cve_id})-[:AFFECTS]->(p:Product) RETURN p.name AS product",
                cve_id=cve_id,
            )
            return [r["product"] for r in result]

    def enrich_query(self, query: str, cve_id: str = None, technique_id: str = None) -> Dict:
        context = {}
        if cve_id:
            context["related_techniques"] = self.get_related_techniques(cve_id)
            context["products"] = self.get_products_for_cve(cve_id)
            context["similar_cves"] = self.get_similar_via_keywords(cve_id)
        if technique_id:
            context["related_cves"] = self.get_related_cves(technique_id)
        if not cve_id and not technique_id and query:
            from sentence_transformers import SentenceTransformer
            import re
            words = [w.lower() for w in re.findall(r'\b\w{3,}\b', query) if w.lower() not in {"the", "and", "for", "are", "but", "not", "you", "all", "can", "had", "her", "was", "one", "our", "out", "has", "have", "been", "some", "what", "which", "this", "that", "with", "from", "they", "will", "would", "about", "their"}}
            if words:
                context["keyword_matches"] = self.search_by_keywords(words)
        return context
