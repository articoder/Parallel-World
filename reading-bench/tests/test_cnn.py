import numpy as np

from readbench.readers.cnn import prototype_answer


def reference(feature, *, layer="apr_rgb", x=None):
    embedding = np.tile([0.0, 1.0], (16, 1))
    embedding[0] = [1, 0]
    x = feature * 200 if x is None else x
    return {"item_id": f"ref_{feature}", "feature": feature, "kind": "feature", "layer_id": layer,
            "bounds_bng": [x, 0, x + 60, 60], "key_strict": ["A1"], "embeddings": embedding}


def setup():
    target = {"item_id": "ref_1", "feature": 1, "layer_id": "apr_rgb", "bounds_bng": [200, 0, 260, 60]}
    query = np.tile([0.0, 1.0], (16, 1))
    query[5] = [1, 0]
    return query, target, [reference(i) for i in range(1, 5)]


def test_leave_one_feature_prototype():
    query, target, references = setup()
    answer, violations = prototype_answer(query, target, references)
    assert [pick.cell for pick in answer.cells] == ["B2"]
    assert violations == []


def test_target_reference_cannot_leak_into_prototype():
    query, target, references = setup()
    before, _ = prototype_answer(query, target, references)
    references[0]["embeddings"][:] = [1e9, -1e9]
    after, _ = prototype_answer(query, target, references)
    assert before == after


def test_too_few_features_or_overlapping_reference_abstain():
    query, target, references = setup()
    for refs in (references[:3], [references[0], reference(2, x=220), *references[2:]]):
        answer, violations = prototype_answer(query, target, refs)
        assert answer.cells == [] and violations == ["no_prototype"]
