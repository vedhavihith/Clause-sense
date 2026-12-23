"""Document relationship graph with BFS and DFS traversals."""
from collections import deque
from typing import List, Dict


class DocumentGraph:
    def __init__(self):
        self.nodes = []  # type: List[Dict]
        self.edges = []  # type: List[Dict]
        self.adj = {}    # type: Dict[str, List[str]]

    def add_node(self, node_id: str, label: str, category: str, risk: str = "low"):
        if node_id in self.adj:
            return
        self.nodes.append({
            "id": node_id,
            "label": label,
            "category": category,
            "risk": risk,
        })
        self.adj[node_id] = []

    def add_edge(self, source: str, target: str, relation: str):
        if source not in self.adj or target not in self.adj:
            return
        self.edges.append({
            "source": source,
            "target": target,
            "relation": relation,
        })
        if target not in self.adj[source]:
            self.adj[source].append(target)
        if source not in self.adj[target]:
            self.adj[target].append(source)

    def bfs(self, start_id: str) -> List[str]:
        if start_id not in self.adj:
            return []
        visited = set([start_id])
        order = []
        queue = deque([start_id])
        while queue:
            curr = queue.popleft()
            order.append(curr)
            for nxt in self.adj.get(curr, []):
                if nxt not in visited:
                    visited.add(nxt)
                    queue.append(nxt)
        return order

    def dfs(self, start_id: str) -> List[str]:
        if start_id not in self.adj:
            return []
        visited = set()
        order = []
        stack = [start_id]
        while stack:
            curr = stack.pop()
            if curr in visited:
                continue
            visited.add(curr)
            order.append(curr)
            for nxt in reversed(self.adj.get(curr, [])):
                if nxt not in visited:
                    stack.append(nxt)
        return order

    def export_graph(self) -> Dict:
        return {"nodes": self.nodes, "edges": self.edges}


def build_document_relationship_graph(
    filename: str,
    clauses: List[Dict],
    entities: List[Dict],
    dates: List[Dict],
    inconsistencies: List[Dict],
) -> DocumentGraph:
    g = DocumentGraph()
    g.add_node("DOC_ROOT", "DOC: {}".format(filename), "Document", "low")

    for c in clauses:
        cid = c.get("clause_id", "C000")
        g.add_node(
            cid,
            "{}: {}".format(cid, c.get("clause_type", "Clause")),
            "Clause",
            c.get("risk_level", "low"),
        )
        g.add_edge("DOC_ROOT", cid, "contains_clause")

    for idx, ent in enumerate(entities[:6]):
        eid = "ENT_{:02d}".format(idx + 1)
        g.add_node(eid, "{} ({})".format(ent.get("text", ""), ent.get("label", "ENT")), "Entity", "low")
        linked = False
        ent_lower = (ent.get("text") or "").lower()
        for c in clauses:
            if ent_lower and ent_lower in (c.get("text") or "").lower():
                g.add_edge(c["clause_id"], eid, "references_entity")
                linked = True
                break
        if not linked:
            g.add_edge("DOC_ROOT", eid, "references_entity")

    for idx, d in enumerate(dates[:3]):
        did = "DATE_{:02d}".format(idx + 1)
        g.add_node(did, "Deadline: {}".format(d.get("date", "")), "Date/Deadline", "medium")
        linked = False
        d_raw = (d.get("text") or "").lower()
        for c in clauses:
            if d_raw and d_raw in (c.get("text") or "").lower():
                g.add_edge(c["clause_id"], did, "expires_on")
                linked = True
                break
        if not linked:
            g.add_edge("DOC_ROOT", did, "expires_on")

    for inc in inconsistencies:
        c1 = (inc.get("clause_1") or {}).get("clause_id")
        c2 = (inc.get("clause_2") or {}).get("clause_id")
        if c1 and c2:
            g.add_edge(c1, c2, "conflicts_with")

    return g
