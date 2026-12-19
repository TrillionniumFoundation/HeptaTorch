#!/usr/bin/env python3
"""Check the complete original source inverses; no native or Torch execution."""
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import getter_binding as G
policy, rows = G.source_gate()
print(json.dumps(dict(status="PASS_COMPLETE_GETTER_SOURCE_INVERSES_ONLY",
    case_counts=policy["case_counts"], reader_files=len(rows),
    getter_call_sites=sum(e["count"] for r in rows for e in r["edits"] if e["before"]=="self.n.one(13, token)"),
    whole_originals_retained=True, native_executed=False, Torch_executed=False,
    original_assertions_and_expected_values_unchanged=True), sort_keys=True))
