"""Graph retrieval over explicitly structured synthetic evidence, no LLM extraction."""

from collections import defaultdict, deque


class EvidenceGraph:
    def __init__(self):
        self.edges = defaultdict(list)

    def add(self, source, relation, target, evidence):
        if not all(
            isinstance(v, str) and v for v in (source, relation, target, evidence)
        ):
            raise ValueError("Edge fields required")
        edge = (relation, target, evidence)
        if edge not in self.edges[source]:
            self.edges[source].append(edge)

    def retrieve(self, start, max_hops=2):
        if max_hops < 0:
            raise ValueError("Negative traversal bound")
        q = deque([(start, 0)])
        seen = {start}
        result = []
        while q:
            node, depth = q.popleft()
            if depth >= max_hops:
                continue
            for rel, target, evidence in sorted(self.edges[node]):
                result.append(
                    {
                        "source": node,
                        "relation": rel,
                        "target": target,
                        "evidence_id": evidence,
                        "hop": depth + 1,
                    }
                )
                if target not in seen:
                    seen.add(target)
                    q.append((target, depth + 1))
        return result


def demo():
    g = EvidenceGraph()
    g.add("service-a", "uses", "database-b", "synthetic-01")
    g.add("database-b", "hosted-on", "node-c", "synthetic-02")
    return g.retrieve("service-a")


if __name__ == "__main__":
    import json

    print(json.dumps(demo(), indent=2))
