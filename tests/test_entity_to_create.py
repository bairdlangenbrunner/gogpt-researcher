import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from build_review_package import entity_to_create  # noqa: E402


def keep(text, name="Acme LLC"):
    return entity_to_create({"entity_name": name, "lookup_result": text})


def test_only_companies_someone_has_to_create_are_kept():
    assert keep("no match")
    assert keep("entity_lookup --pg found no match. New entity. Parent is X, entity 100001000208, which already exists.")
    assert keep("Local lookup found nothing for Acme LLC. Invenergy exists on 7 units.")
    assert not keep("Already the owner in the database; no new entity needed.")
    assert not keep("Existing entity found with 45 units. Reuse it.")
    assert not keep("Not run. No new owner is proposed, so no lookup was needed.")
    assert not keep("Bare lookup found nothing; raised as a question.")
