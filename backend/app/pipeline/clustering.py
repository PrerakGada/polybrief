import numpy as np


def cluster_from_votes(final: np.ndarray, ids: list[str]) -> list[list[str]]:
    n = len(ids)
    if final.shape != (n, n):
        raise ValueError("matrix shape mismatch")
    parent = list(range(n))

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a: int, b: int) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb

    for i in range(n):
        for j in range(i + 1, n):
            if final[i, j] == 1:
                union(i, j)
    groups: dict[int, list[str]] = {}
    for i in range(n):
        r = find(i)
        groups.setdefault(r, []).append(ids[i])
    return list(groups.values())
