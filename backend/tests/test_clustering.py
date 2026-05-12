import numpy as np
from app.pipeline.clustering import cluster_from_votes


def test_two_clusters():
    final = np.array([
        [1, 1, 0, 0],
        [1, 1, 0, 0],
        [0, 0, 1, 1],
        [0, 0, 1, 1],
    ], dtype=np.int8)
    clusters = cluster_from_votes(final, ["a", "b", "c", "d"])
    assert len(clusters) == 2
    members = sorted([sorted(c) for c in clusters])
    assert members == [["a", "b"], ["c", "d"]]


def test_one_cluster_all_connected():
    final = np.ones((3, 3), dtype=np.int8)
    clusters = cluster_from_votes(final, ["a", "b", "c"])
    assert len(clusters) == 1
    assert sorted(clusters[0]) == ["a", "b", "c"]


def test_singletons_when_all_disagree():
    final = np.eye(3, dtype=np.int8)
    clusters = cluster_from_votes(final, ["a", "b", "c"])
    assert len(clusters) == 3
