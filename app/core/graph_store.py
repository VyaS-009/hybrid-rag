# app/core/graph_store.py
"""
Graph abstraction: uses Neo4j if NEO4J_URI set, otherwise NetworkX fallback.
Nodes are entities, edges are relations with metadata: doc_id, chunk_index, triple_id.
"""

from app.utils.config import settings
from pathlib import Path
import json
from app.core.triple_canonicalizer import canonicalize

# NetworkX fallback
try:
    import networkx as nx
except Exception:
    nx = None

USE_NEO4J = bool(settings.NEO4J_URI)

driver = None
if USE_NEO4J:
    try:
        from neo4j import GraphDatabase
        driver = GraphDatabase.driver(settings.NEO4J_URI, auth=(settings.NEO4J_USER, settings.NEO4J_PASSWORD))
    except ImportError:
        print("neo4j not installed, but NEO4J_URI is set. Please `pip install neo4j`")
        USE_NEO4J = False
else:
    G = nx.MultiDiGraph()
    GRAPH_PATH = Path("data/graph/graph.gml")
    GRAPH_PATH.parent.mkdir(parents=True, exist_ok=True)

def add_triple(tr, doc_id=None, chunk_index=None):
    c = canonicalize(tr)
    if USE_NEO4J:
        with driver.session() as session:
            session.run(
                "MERGE (h:Entity {name:$h}) MERGE (t:Entity {name:$t}) "
                "MERGE (h)-[r:REL {id:$id, rel:$rel, conf:$conf, doc:$doc, chunk:$chunk}]->(t)",
                h=c["head"], t=c["tail"], id=c["id"], rel=c["relation"],
                conf=float(c["confidence"]), doc=doc_id, chunk=chunk_index
            )
    else:
        G.add_node(c["head"])
        G.add_node(c["tail"])
        G.add_edge(c["head"], c["tail"], key=c["id"], relation=c["relation"], confidence=c["confidence"], doc_id=doc_id, chunk_index=chunk_index)
    return c

def persist():
    if USE_NEO4J:
        return "neo4j (persist handled by DB)"
    else:
        import networkx as nx
        nx.write_gml(G, str(GRAPH_PATH))
        return GRAPH_PATH

def load():
    if USE_NEO4J:
        return "neo4j"
    else:
        if GRAPH_PATH.exists():
            import networkx as nx
            global G
            G = nx.read_gml(str(GRAPH_PATH))
        return G

def neighbors(entity, hop=1):
    if USE_NEO4J:
        with driver.session() as session:
            res = session.run(
                "MATCH (e:Entity {name:$name})-[*1..$h]-(n) RETURN DISTINCT n.name as name LIMIT 200",
                name=entity, h=hop
            )
            return [r["name"] for r in res]
    else:
        nodes = set([entity])
        for _ in range(hop):
            next_nodes = set()
            for n in nodes:
                next_nodes.update(G.successors(n))
                next_nodes.update(G.predecessors(n))
            nodes |= next_nodes
        nodes.discard(entity)
        return list(nodes)
