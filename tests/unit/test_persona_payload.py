"""Shapes a persona reply arrives in, and which of them carry personas.

An OpenAI-compatible endpoint in JSON mode (`response_format: json_object`)
can only return an object, never the array the prompt asks for. DeepSeek on
TokenRouter (2026-11-29) answered a batch of one with the persona object
itself, and the parser, which only knew arrays and `{"personas": [...]}`,
dropped the prose without an error.
"""

from __future__ import annotations

import pytest

from personabot.application.generate_personas import persona_entries
from personabot.errors import LLMError

ONE = {"id": "persona_1", "details": {"mood": "خوب"}}
TWO = {"id": "persona_2", "details": {"mood": "خسته"}}


@pytest.mark.parametrize(
    "payload",
    [
        [ONE, TWO],
        {"personas": [ONE, TWO]},
        {"respondents": [ONE, TWO]},
    ],
    ids=["array", "personas-key", "other-key"],
)
def test_a_list_of_personas_is_found_wherever_it_is(payload):
    assert persona_entries(payload) == [ONE, TWO]


def test_a_lone_persona_object_is_a_batch_of_one():
    assert persona_entries(ONE) == [ONE]


def test_an_object_with_several_lists_is_ambiguous():
    with pytest.raises(LLMError):
        persona_entries({"a": [ONE], "b": [TWO]})


def test_anything_else_is_refused():
    with pytest.raises(LLMError):
        persona_entries("prose")
