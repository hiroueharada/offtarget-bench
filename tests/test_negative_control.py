"""Negative controls: the screen must report mismatch when it should.

A checker validated only on artifacts that match is untested in the direction
that matters. These controls pair a real weights file with the architecture of
a different real model, so the comparison is performed on genuine recovered
structure and must fail.

The pairing is synthetic; both sides of it are not.
"""

import json
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "analysis"))
from inspect_hdf5 import (inspect, layer_names_from_config,  # noqa: E402
                          PARAMETERLESS, KNOWN_PARAMETRIC)
from paths import artifact_root  # noqa: E402

# Resolved from --artifacts, OFFTARGET_ARTIFACTS or ./artifacts. Populate with
# harvest/fetch_artifacts.py; the controls skip rather than fail when absent.
WEIGHTS = artifact_root(required=False) or ""


def compare(artifact_path, config_json):
    info = inspect(artifact_path)
    declared = layer_names_from_config(config_json)
    groups = set(info["layer_groups"])
    parametric = [(n, c) for n, c in declared if n and c in KNOWN_PARAMETRIC]
    missing = [n for n, _ in parametric if n not in groups]
    extra = sorted(groups - {n for n, _ in declared if n})
    return ("match" if not missing and not extra else "mismatch"), missing, extra


def config_of(path):
    cfg = inspect(path).get("model_config")
    if not cfg:
        pytest.skip(f"{path} carries no model_config")
    return cfg


A = os.path.join(WEIGHTS, "JasonLinjc/CRISPR-Net/code/aggregate_models/CRISPR_Net_weights.h5")
A_CFG = os.path.join(WEIGHTS, "JasonLinjc/CRISPR-Net/code/aggregate_models/CRISPR_Net_model.json")
B = os.path.join(WEIGHTS, "LQYoLH/CnnCrispr/CnnCrispr_final/Model_save/CnnCrispr_model.h5")
C = os.path.join(WEIGHTS, "yuuuuzhang/DL-CRISPR_offtarget_prediction/model/m0.h5")


def available(*paths):
    return bool(WEIGHTS) and all(os.path.exists(p) for p in paths)


# Where the caller states that the artifacts are supposed to be present, their
# absence is a failure rather than a skip. A suite that skips its negative controls
# reports success while testing nothing, which is the outcome these controls exist
# to make impossible. Continuous integration sets this; a working copy need not.
REQUIRE = os.environ.get("OFFTARGET_REQUIRE_ARTIFACTS") == "1"
PRESENT = available(A, A_CFG, B, C)

if REQUIRE and not PRESENT:
    missing = [p for p in (A, A_CFG, B, C) if not WEIGHTS or not os.path.exists(p)]
    raise RuntimeError(
        "OFFTARGET_REQUIRE_ARTIFACTS=1 but the artifacts are absent, so the negative "
        "controls would have been skipped. Missing: "
        + ", ".join(os.path.relpath(p, WEIGHTS) if WEIGHTS else p for p in missing[:4])
        + ". Run: python3 -I harvest/fetch_artifacts.py --artifacts ./artifacts"
    )

pytestmark = pytest.mark.skipif(
    not PRESENT,
    reason="artifacts absent; run harvest/fetch_artifacts.py --artifacts ./artifacts",
)


def test_positive_control_still_matches():
    """The paired reference must still report match, or nothing below means anything."""
    verdict, missing, extra = compare(A, open(A_CFG, encoding="utf-8").read())
    assert verdict == "match", (missing, extra)


def test_weights_against_another_models_architecture():
    """CRISPR-Net's weights, compared with CnnCrispr's architecture."""
    verdict, missing, extra = compare(A, config_of(B))
    assert verdict == "mismatch"
    assert missing, "the foreign architecture declares layers the artifact cannot have"


def test_the_pairing_fails_in_both_directions():
    """And CnnCrispr's weights against CRISPR-Net's architecture."""
    verdict, missing, extra = compare(B, open(A_CFG, encoding="utf-8").read())
    assert verdict == "mismatch"


def test_a_third_pairing():
    """A third model's weights against CnnCrispr's architecture."""
    verdict, _missing, _extra = compare(C, config_of(B))
    assert verdict == "mismatch"


def test_a_model_matches_only_its_own_architecture():
    """Every artifact matches its own carried architecture and no other's."""
    own = config_of(C)
    assert compare(C, own)[0] == "match"
    assert compare(B, own)[0] == "mismatch"


def test_removing_a_declared_layer_is_detected():
    """A reference missing one parametric layer must read as mismatch, not match.

    This is the direction a lenient checker fails in: the artifact carries a
    weight group the architecture does not declare.
    """
    cfg = json.loads(config_of(C))
    layers = cfg["config"]["layers"]
    kept = [l for l in layers
            if (l.get("class_name") not in KNOWN_PARAMETRIC)]
    dropped = [l for l in layers if l.get("class_name") in KNOWN_PARAMETRIC]
    assert dropped, "the control needs at least one parametric layer to drop"
    cfg["config"]["layers"] = kept + dropped[1:]
    verdict, _missing, extra = compare(C, json.dumps(cfg))
    assert verdict == "mismatch"
    assert extra, "the dropped layer's weight group must show as undeclared"


def test_an_unrecognised_class_cannot_cause_a_mismatch():
    """R5: novelty must not read as defect."""
    cfg = json.loads(config_of(C))
    cfg["config"]["layers"].append(
        {"class_name": "SomeLayerInventedAfterThisToolWasWritten",
         "name": "novel_1", "config": {"name": "novel_1"}})
    assert compare(C, json.dumps(cfg))[0] == "match"


def test_a_known_parametric_class_added_does_cause_a_mismatch():
    """The same insertion with a class the tool knows is parametric must fail."""
    cfg = json.loads(config_of(C))
    cfg["config"]["layers"].append(
        {"class_name": "Dense", "name": "ghost_dense",
         "config": {"name": "ghost_dense"}})
    verdict, missing, _extra = compare(C, json.dumps(cfg))
    assert verdict == "mismatch"
    assert "ghost_dense" in missing
