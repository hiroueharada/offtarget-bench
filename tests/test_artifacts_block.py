"""The artifacts block added in protocol v1.2.

The validation worth having is the one that catches a record claiming a
match that its own digests contradict.
"""

import copy
import os
import sys

import pytest
import yaml

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "analysis"))
from aggregate import validate  # noqa: E402

RECORD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "audits",
                      "cclmoff", "audit.yml")


@pytest.fixture
def rec():
    with open(RECORD, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def test_the_cclmoff_record_is_valid(rec):
    assert validate(rec) == []


def test_a_claimed_match_that_the_digests_contradict_is_caught(rec):
    rec["artifacts"][0]["publisher_digest"] = {"md5": "0" * 32}
    problems = validate(rec)
    assert any("but the md5 values differ" in p for p in problems)


def test_a_claimed_mismatch_that_the_digests_contradict_is_caught(rec):
    rec["artifacts"][0]["match"] = False
    rec["artifacts"][0]["note"] = "placeholder"
    assert any("but the md5 values agree" in p for p in validate(rec))


def test_digests_in_different_algorithms_were_never_compared(rec):
    rec["artifacts"][0]["publisher_digest"] = {"sha256": "a" * 64}
    assert any("share no algorithm" in p for p in validate(rec))


def test_a_real_mismatch_needs_a_note(rec):
    art = rec["artifacts"][0]
    art["digest"] = {"md5": "0" * 32}
    art["match"] = False
    assert any("needs a note" in p for p in validate(rec))
    art["note"] = "the deposit was revised on ..."
    assert validate(rec) == []


def test_each_artifact_must_say_where_the_published_digest_came_from(rec):
    del rec["artifacts"][1]["publisher_digest_source"]
    assert any("publisher_digest_source is absent" in p for p in validate(rec))


def test_match_must_be_stated(rec):
    rec["artifacts"][0]["match"] = None
    assert any("match must be true or false" in p for p in validate(rec))


def test_a_separate_deposit_without_an_artifacts_list_is_caught(rec):
    del rec["artifacts"]
    assert any("deposit_doi is set but no artifacts" in p for p in validate(rec))


def test_a_tool_with_nothing_deposited_separately_needs_no_artifacts(rec):
    bare = copy.deepcopy(rec)
    del bare["artifacts"]
    del bare["deposit_doi"]
    assert validate(bare) == []
