"""Bridge selection extracted from rag/multihop.py; default from rag/query_rag.py."""
DEFAULT_CONDITION_CODE = "ANKLE_SPRAIN"


def _find_bridge_relation(ontology: dict, relation_id: str, hop1_evidence_id: str, condition_code: str) -> dict:
    for rel in ontology.get("relations", []):
        if (rel.get("relationId") == relation_id
                and rel.get("conditionCode", DEFAULT_CONDITION_CODE) == condition_code
                and rel.get("approvalStatus") in ("APPROVED", "BASELINE")
                and hop1_evidence_id in (rel.get("evidenceIds") or [])):
            return rel
    raise ValueError(
        f"Approved ontology bridge {relation_id!r} for {hop1_evidence_id!r} not found in ontology"
    )
