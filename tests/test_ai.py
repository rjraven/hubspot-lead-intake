"""The AI step: checking the answer and trying again."""
import json

import pytest

from ai import check_answer, score_message


def answer(score="Hot", summary=("one", "two")):
    return json.dumps({"score": score, "summary": list(summary)})


@pytest.mark.parametrize("score", ["Hot", "Warm", "Cold"])
def test_good_answer(score):
    assert check_answer(answer(score)) == (score, "one\ntwo")


def test_score_in_small_letters_is_ok():
    assert check_answer(answer("hot"))[0] == "Hot"


@pytest.mark.parametrize("text", [
    "not json",
    "[]",
    answer("Very hot"),
    answer(""),
    answer(summary=["only one line"]),
    answer(summary=["one", "two", "three"]),
])
def test_bad_answer_is_rejected(text):
    with pytest.raises(ValueError):
        check_answer(text)


def test_tries_again_after_a_bad_answer(api):
    api.ai_answers = ["not json"]
    assert score_message("Hi", "key")[0] == "Hot"
    assert len(api.calls) == 2


def test_stops_after_three_bad_answers(api):
    api.ai_answers = ["not json"] * 5
    with pytest.raises(RuntimeError, match="AI step failed"):
        score_message("Hi", "key")
    assert len(api.calls) == 3
