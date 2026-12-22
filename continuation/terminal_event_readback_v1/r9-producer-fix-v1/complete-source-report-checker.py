import hashlib, json
from pathlib import Path
def unique(rows):
    value={}
    for key,item in rows:
        assert key not in value
        value[key]=item
    return value
raw=Path("build/terminal-event-readback-source/report.json").read_bytes()
report=json.loads(raw.decode("utf-8","strict"),object_pairs_hook=unique,
    parse_constant=lambda x: (_ for _ in ()).throw(ValueError("nonfinite "+x)))
assert report["schema"]=="heptatorch.public.runtime.terminal-event-readback.source-controls.v1"
assert report["status"]=="PASS_ACTUAL_CPYTHON_EVENT_JOURNAL_SOURCE_ONLY"
assert report["actual_CPython"] is True
assert all(report[k] is False for k in ("actual_native","actual_Torch","Runtime_constructor_executed",
    "Owner_constructed","numeric_qualification","full_PyTorch_qualified","primary_present"))
assert report["complete_primary"] is None and report["whole_literal_inverse_verified"] is True
assert report["complete_inputs_before"]==report["complete_inputs_after"]
assert len(report["complete_inputs_before"])==8
assert report["case_count"]==len(report["cases"])==8
assert [r["name"] for r in report["cases"]]==["empty-live","empty-closed","terminal-mix-live",
    "terminal-mix-closed","growing-complete-history","stale-identity-rejection",
    "unfinished-strict-rejection","finished-after-pending"]
assert all(r["status"]=="PASS" for r in report["cases"])
assert report["check_count"]==len(report["checks"]) and all(x["passed"] is True for x in report["checks"])
reads=[r for case in report["cases"] for r in case["complete_history_reads"]]
assert len(reads)==report["complete_history_observations"]==report["old_loss_reproduced"]==33
assert sum(len(c["complete_expected_errors"]) for c in report["cases"])==3
for row in reads:
    fresh=row["complete_independent_fresh_return"]
    assert row["complete_candidate_return"]==fresh
    assert fresh["complete_request_events"]==row["complete_expected_history"]
    assert row["complete_original_before_return"]=={
        k:v for k,v in fresh.items() if k!="complete_request_events"}
    assert set(row["actual_original_consumer_predicates"])=={"training_worker","view_worker","permute_worker"}
    assert all(p["before"] is False and p["candidate"] is row["require_terminal"]
        for p in row["actual_original_consumer_predicates"].values())
print("COMPLETE_EVENT_JOURNAL_SOURCE_OBSERVATION "+json.dumps(dict(
    status=report["status"],cases=8,complete_history_observations=33,
    strict_original_rejections=3,checks=report["check_count"],
    whole_report=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),
    actual_native=False,actual_Torch=False,numeric_qualification=False),sort_keys=True),flush=True)
