#!/usr/bin/env python3
"""Bind the complete sealed1009 source and invert it through original800."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT_SHA256 = "ae047a3ad9414f49aa48db937dfcbe70f03a5f9de5fa054e0bd0f7c57501a419"
CONTRACT_SHA256 = "a93348e2254e511154cb3a4e15908878ad21a5874aa6d0b2fa59b84cbfb4b8b6"
SOURCE_SHA256 = "5bdff662d4e4b77d360f67c8e634d1c09430b42748c1a18924e31a21bb3acec7"


def verify(actual, bind):
    if not isinstance(actual, bytes) or hashlib.sha256(actual).hexdigest() != SOURCE_SHA256:
        raise ValueError("the complete sealed actual1009 source is required")
    path = HERE / "project.py"
    raw = bind(path, PROJECT_SHA256)
    if hashlib.sha256(raw).hexdigest() != PROJECT_SHA256:
        raise ValueError("complete source-project bytes")
    contract = bind(HERE / "source-contract.json", CONTRACT_SHA256)
    if hashlib.sha256(contract).hexdigest() != CONTRACT_SHA256:
        raise ValueError("complete source-contract bytes")
    spec = importlib.util.spec_from_file_location("sealed1009_complete_source_inverse", path)
    project = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), project.__dict__)
    canonical, proof = project.verify_source(actual, bind)
    if (proof["source_sha256"] != SOURCE_SHA256 or proof["functions"] != 1009
            or proof["whole_actual_to_original800_source_chain_verified"] is not True
            or proof["numerical_qualification_transferred"] is not False):
        raise ValueError("complete actual1009 source-only ancestry")
    return canonical, proof
