from evaluate_ner import gold_spans, read_iob, scores


def test_read_iob_splits_on_blank_lines():
    assert read_iob("a\tO\nb\tB-Disease\n\nc\tO\n") == [[("a", "O"), ("b", "B-Disease")], [("c", "O")]]


def test_gold_spans_handles_adjacent_and_final_entities():
    tags = ["B-Disease", "I-Disease", "B-Disease", "O", "B-Chemical"]
    assert gold_spans(tags) == {(0, 2, "DISEASE"), (2, 3, "DISEASE"), (4, 5, "CHEMICAL")}


def test_scores():
    result = scores(tp=8, fp=2, fn=8)
    assert (result["precision"], result["recall"], result["f1"]) == (0.8, 0.5, 0.6154)
    assert scores(0, 0, 0)["f1"] == 0.0
