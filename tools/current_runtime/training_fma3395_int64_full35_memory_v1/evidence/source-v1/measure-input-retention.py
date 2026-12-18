#!/usr/bin/env python3
"""Measure the complete original recheck with equal immutable file inputs."""
import argparse
import hashlib
import json
from pathlib import Path
import resource
import sys
import time
import types

p = argparse.ArgumentParser()
p.add_argument("--module", type=Path, required=True)
p.add_argument("--expected-sha256", required=True)
p.add_argument("--fixtures", type=Path, required=True)
p.add_argument("--output", type=Path, required=True)
a = p.parse_args()
raw = a.module.read_bytes()
assert hashlib.sha256(raw).hexdigest() == a.expected_sha256
m = types.ModuleType("complete_input_retention_measure")
m.__file__ = str(a.module.resolve())
sys.modules[m.__name__] = m
exec(compile(raw, str(a.module), "exec", dont_inherit=True, optimize=0), m.__dict__)
ledger = json.loads((a.fixtures / "manifest.json").read_bytes())
inputs = m.Inputs()
start = time.monotonic()
for row in ledger:
    value = inputs.bind((a.fixtures / row["name"]).resolve(), row["sha256"])
    assert len(value) == row["bytes"]
first = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
snapshots = dict(inputs.values)
inputs.recheck()
after = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
assert len(inputs.records) == len(ledger)
for row in ledger:
    path = (a.fixtures / row["name"]).resolve()
    assert inputs.values[path] == snapshots[path]
    assert inputs.records[str(path)]["bytes"] == row["bytes"]
    assert inputs.records[str(path)]["sha256"] == row["sha256"]
report = dict(schema="heptatorch.original206.retention-measurement.v1", module=str(a.module),
              module_sha256=a.expected_sha256, complete_inputs=len(ledger),
              bytes=sum(row["bytes"] for row in ledger), full_records=inputs.records,
              all_complete_bytes_and_identities_rechecked=True,
              unchanged_snapshot_object_count=sum(inputs.values[path] is value for path,value in snapshots.items()),
              max_rss_before_recheck_kib=first, max_rss_after_recheck_kib=after,
              elapsed_seconds=time.monotonic()-start, native_executed=False, Torch_executed=False)
with a.output.open("x") as stream:
    json.dump(report, stream, indent=2, sort_keys=True)
    stream.write("\n")
print(json.dumps({k:report[k] for k in ("complete_inputs","bytes","max_rss_before_recheck_kib","max_rss_after_recheck_kib","unchanged_snapshot_object_count")}))
