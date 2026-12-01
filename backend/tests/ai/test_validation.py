"""The shapes we accept from the AI. Pure functions: no database, no network."""
import pytest
from pydantic import ValidationError

from app.core.errors import AIResponseError
from app.models.enums import DiscoveryType
from app.schemas.ai import AIConnection, AIDiscovery, BranchBatch, DiscoveryBatch
from app.services.ai.validation import parse_ai_response
from tests.ai.conftest import item


def test_a_valid_batch_parses():
    batch = DiscoveryBatch.model_validate({"discoveries": [item(), item("Second")]})

    assert [d.title for d in batch.discoveries] == ["A title", "Second"]
    assert batch.discoveries[0].discovery_type is DiscoveryType.QUESTION


@pytest.mark.parametrize("member", list(DiscoveryType))
def test_every_discovery_type_is_accepted(member):
    parsed = AIDiscovery.model_validate(item(discovery_type=member.value))

    assert parsed.discovery_type is member


@pytest.mark.parametrize(
    "bad_item",
    [
        {k: v for k, v in item().items() if k != "title"},
        item(title=""),
        item(title="   "),
        item(content=""),
        item(category=""),
        item(discovery_type="observation"),
        item(discovery_type=None),
        item(title="x" * 301),
        item(content="x" * 5001),
    ],
    ids=[
        "missing title",
        "empty title",
        "blank title",
        "empty content",
        "empty category",
        "unknown type",
        "null type",
        "title too long",
        "content too long",
    ],
)
def test_bad_items_are_rejected(bad_item):
    with pytest.raises(ValidationError):
        AIDiscovery.model_validate(bad_item)


@pytest.mark.parametrize(
    "data",
    [
        {"discoveries": []},
        {"discoveries": [item()] * 21},
        {"discoveries": "not a list"},
        {"wrong_key": [item()]},
        {},
    ],
    ids=["empty list", "too many", "not a list", "wrong key", "empty object"],
)
def test_bad_batches_are_rejected(data):
    with pytest.raises(ValidationError):
        DiscoveryBatch.model_validate(data)


def test_branch_batches_have_their_own_key_and_limit():
    assert BranchBatch.model_validate({"branches": [item()]})
    with pytest.raises(ValidationError):
        BranchBatch.model_validate({"discoveries": [item()]})
    with pytest.raises(ValidationError):
        BranchBatch.model_validate({"branches": [item()] * 11})


def test_connections_need_a_title_and_an_explanation():
    assert AIConnection.model_validate({"title": "t", "explanation": "e"})
    for bad in ({"title": "t"}, {"explanation": "e"}, {"title": "", "explanation": "e"}):
        with pytest.raises(ValidationError):
            AIConnection.model_validate(bad)


def test_extra_keys_from_the_model_are_ignored():
    parsed = AIDiscovery.model_validate(item(confidence=0.9, notes="ignored"))

    assert not hasattr(parsed, "confidence")


def test_surrounding_whitespace_is_stripped():
    assert AIDiscovery.model_validate(item(title="  Padded  ")).title == "Padded"


def test_parse_ai_response_converts_validation_errors():
    with pytest.raises(AIResponseError):
        parse_ai_response(DiscoveryBatch, {"discoveries": []})


def test_parse_ai_response_returns_the_typed_model():
    parsed = parse_ai_response(AIConnection, {"title": "t", "explanation": "e"})

    assert parsed.title == "t"
