"""Whole inherited u64 partition proof specialized to the single60027 addition."""
import hashlib
from pathlib import Path
HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "unified_isfinite_logical_not_v1/routes.py"
ORIGINAL_SHA256 = '204b6089a9fbf854b4e10c3eec428e4d96eb8c32517f51aa7a2961ed26d25411'
DERIVED_SHA256 = 'ff26b060aec41626367ba0a8ace6c9fb7cba488d1fd1e1114f3bf1c6505fd1d7'
EDITS = (('add only logical_not60026', 'add only typed classification60027', 1), ('ALIAS = "rankn_logical_not_previous_command"', 'ALIAS = "rankn_typed_classify_previous_command"', 1), ('set(old["exact_routes"]) == {str(n) for n in range(60010, 60026)}', 'set(old["exact_routes"]) == {str(n) for n in range(60010, 60027)}', 1), ('set(new["exact_routes"]) == {str(n) for n in range(60010, 60027)}', 'set(new["exact_routes"]) == {str(n) for n in range(60010, 60028)}', 1), ('fixed common2662', 'fixed common2671', 1), ('new["all_numeric_branch_census"]["60026"] == ["command"]', 'new["all_numeric_branch_census"]["60027"] == ["command"]', 1), ('one public logical_not60026 router', 'one public classification60027 router', 1), ('len(old["complete_models"]) == 17 and len(new["complete_models"]) == 18', 'len(old["complete_models"]) == 18 and len(new["complete_models"]) == 19', 1), ('new["exact_routes"]["60026"]["handler"] == "rankn_logical_not_command"', 'new["exact_routes"]["60027"]["handler"] == "rankn_typed_classify_command"', 1), ('new["exact_routes"]["60026"]["complete_wrapper_path"] == ["command"]', 'new["exact_routes"]["60027"]["complete_wrapper_path"] == ["command"]', 1), ('logical_not_opcode=60026,', 'logical_not_opcode=60026, typed_classify_opcode=60027,', 1), ('parent_numeric_dispatchers=17, candidate_numeric_dispatchers=18', 'parent_numeric_dispatchers=18, candidate_numeric_dispatchers=19', 1))
raw = ORIGINAL.read_bytes()
if hashlib.sha256(raw).hexdigest() != ORIGINAL_SHA256:
    raise ValueError("complete original common2671 route checker")
source = raw.decode()
for before, after, count in EDITS:
    if source.count(before) != count or after in source:
        raise ValueError("exact additional opcode partition specialization")
    source = source.replace(before, after)
inverse = source
for before, after, count in reversed(EDITS):
    if inverse.count(after) != count:
        raise ValueError("exact route checker inverse site")
    inverse = inverse.replace(after, before)
if inverse.encode() != raw or hashlib.sha256(source.encode()).hexdigest() != DERIVED_SHA256:
    raise ValueError("entire original route checker restores")
scope = dict(__name__="common2678_whole_original_routes", __file__=str(ORIGINAL))
exec(compile(source, str(HERE / "derived-routes.py"), "exec"), scope)
check, original = scope["check"], scope["original"]
DERIVATION = dict(original_sha256=ORIGINAL_SHA256, derived_sha256=DERIVED_SHA256,
                  complete_original_inverse=True, parent_dispatchers=18, candidate_dispatchers=19,
                  complete_u64_partition_parser_unchanged=True,
                  edits=[dict(before=a, after=b, occurrences=n) for a,b,n in EDITS])
