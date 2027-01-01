from types import SimpleNamespace

import pytest

from graph import build_graph, save_graph_html, strongest_edges, summarize_edges

LABELS = {"aspirin": "CHEMICAL", "ibuprofen": "CHEMICAL", "stroke": "DISEASE", "asthma": "DISEASE"}


def fake_nlp(text):
    """Tags known words, so the graph logic is tested without the real model."""
    words = text.replace(".", "").split()
    return SimpleNamespace(
        ents=[SimpleNamespace(text=w, label_=LABELS[w.lower()]) for w in words if w.lower() in LABELS]
    )


@pytest.fixture
def graph():
    return build_graph(
        ["Ibuprofen and asthma.", "Aspirin for stroke.", "aspirin Aspirin stroke", "No entities here."],
        fake_nlp,
    )


def test_weight_counts_abstracts_not_mentions(graph):
    assert graph["aspirin"]["stroke"]["weight"] == 2
    assert graph["ibuprofen"]["asthma"]["weight"] == 1


def test_entities_from_different_abstracts_are_not_linked(graph):
    assert not graph.has_edge("aspirin", "asthma")


def test_saving_the_map_keeps_edge_weights(graph, tmp_path):
    # Regression: PyVis removed "weight" from the graph it was given, so every
    # link reached the LLM as "1 times" and the ranking had no effect.
    save_graph_html(graph, str(tmp_path / "graph.html"))
    assert graph["aspirin"]["stroke"]["weight"] == 2
    top = strongest_edges(graph, limit=1)
    assert {top[0][0], top[0][1]} == {"aspirin", "stroke"}
    assert summarize_edges(top).endswith("(2 times)")


def test_limit_is_respected(graph):
    assert len(strongest_edges(graph, limit=1)) == 1
