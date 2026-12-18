"""Exact source-only candidate for the proven three-source anchor mismatch."""
from pathlib import Path
import ast
import hashlib
import json
import types
import traceback

ROOT = Path("/dev/shm/heptatorch-joint50187419430-inputs-c10d-v1")
DRIVER = ROOT / "original-inputs/controller-inputs"
PROJECTION = Path("/workspace/scratch/c10d27f434b9/build-integration-recovery-v8/original33-execution-source-projection-v1/candidate")
OUT = ROOT / "candidate-fix-v1"
SOURCE = "tools/current_runtime/generator131_full35_tools_v1/source.py"
PREPARER = "tools/current_runtime/successor_image16_v1/prepare_full35_process_sources.py"
BEFORE_SHA = "bb60fc84a4a7400e325755c8029e6ea14a2adb1fa12f7630fa5fe94173356db6"
BEFORE_PREPARER = "cc0dc56ecb49bc7ade44ef1d1e55e0dca19f8eee148045e9e469a4bddfa5291d"
QUALIFICATION = "tests/qualify_current_runtime.py"
def sha(raw): return hashlib.sha256(raw).hexdigest()
def need(value, message):
    if not value: raise ValueError(message)
def encoded(value): return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+"\n").encode()
def save(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as f: f.write(raw)
def identity(raw): return dict(bytes=len(raw), sha256=sha(raw))
def load(path, name):
    m=types.ModuleType(name);m.__file__=str(path)
    exec(compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0),m.__dict__)
    return m
def definitions(raw):
    tree=ast.parse(raw);lines=raw.splitlines(keepends=True)
    return {n.name:b"".join(lines[n.lineno-1:n.end_lineno]) for n in tree.body
            if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
def inverse(raw, proof):
    for row in reversed(proof["edits"]):
        before, after=row["before"].encode(),row["after"].encode()
        need(row["count"]==1 and raw.count(after)==1,"unique full inverse")
        raw=raw.replace(after,before,1)
    need(identity(raw)==proof["original"],"whole predecessor identity")
    return raw

need(not OUT.exists(),"new candidate evidence root")
OUT.mkdir()
old=(DRIVER/SOURCE).read_bytes()
need(sha(old)==BEFORE_SHA,"complete original executed producer")
before=b"""         'LINKER = "' + COLD_LINKER + '"', 'LINKER = "' + ENTROPY + '"')"""
after=b"""         'LINKER = "' + OLD_ENTROPY + '"', 'LINKER = "' + ENTROPY + '"')"""
need(old.count(before)==1 and after not in old,"exact incorrect source anchor expression")
new=old.replace(before,after,1)
need(new.count(after)==1 and new.replace(after,before,1)==old,"entire producer inverse")
old_defs,new_defs=definitions(old),definitions(new)
need(old_defs.keys()==new_defs.keys(),"same complete helper definition population")
changed=[n for n in old_defs if old_defs[n]!=new_defs[n]]
need(changed==["repository_sources"],"one source-admission expression only")
old_p=(DRIVER/PREPARER).read_bytes()
need(sha(old_p)==BEFORE_PREPARER and old_p.count(BEFORE_SHA.encode())==1,"whole original caller and one exact dependency")
new_p=old_p.replace(BEFORE_SHA.encode(),sha(new).encode(),1)
need(new_p.replace(sha(new).encode(),BEFORE_SHA.encode(),1)==old_p,"whole caller pin relation inverse")
need(definitions(old_p)==definitions(new_p),"every caller function body unchanged")
for rel,old_raw,new_raw in [(SOURCE,old,new),(PREPARER,old_p,new_p)]:
    save(OUT/"basis"/rel,old_raw);save(OUT/"repository"/rel,new_raw)
    ast.parse(new_raw)
candidate=load(OUT/"repository"/SOURCE,"corrected_exact_source_anchor")
historical=load(DRIVER/SOURCE,"executed_incorrect_source_anchor")
lock=json.loads((DRIVER/"tools/ci/full35_image16_v1/inputs.json").read_bytes())
subjects={}
for rel in candidate.REPOSITORY_CHANGED:
    raw=(PROJECTION/rel).read_bytes()
    row=lock["source33"]["candidate"][rel]
    need(identity(raw)=={k:row[k] for k in ("bytes","sha256")},"exact complete original source33 predecessor")
    subjects[rel]=raw;save(OUT/"predecessors"/rel,raw)
try:
    historical.repository_sources(subjects,sha(old))
except ValueError as error:
    old_error=str(error)
    need("one whole original anchor:" in old_error,"same original source-anchor refusal")
else: raise ValueError("the fixed old producer must reject the exact actual predecessor")
derived,proof=candidate.repository_sources(subjects,sha(new))
need(set(derived)==set(subjects) and set(proof["files"])==set(subjects),"all three complete derived subjects")
for rel,raw in derived.items():
    need(inverse(raw,proof["files"][rel])==subjects[rel],"every exact original predecessor restored")
    save(OUT/"derived"/rel,raw)
old_qualification=subjects[QUALIFICATION]
new_qualification=derived[QUALIFICATION]
need(old_qualification.count(('LINKER = "'+candidate.OLD_ENTROPY+'"').encode())==1,
     "actual historical tool field uses761a entropy rather than the cold63ccc tool")
need(new_qualification==old_qualification.replace(
    ('LINKER = "'+candidate.OLD_ENTROPY+'"').encode(),
    ('LINKER = "'+candidate.ENTROPY+'"').encode(),1),"one original tool identity replacement")
need(definitions(old_qualification)==definitions(new_qualification),"all original35 numerical and Owner function bodies unchanged")
save(OUT/"three-subject-source-inverse.json",encoded(proof))
controls=[]
def refused(name, values, digest):
    try: candidate.repository_sources(values,digest)
    except (ValueError,AssertionError) as error:
        controls.append(dict(name=name,status="REJECTED",error=str(error)))
    else: raise ValueError("control unexpectedly accepted: "+name)
wrong=dict(subjects);wrong[QUALIFICATION]=old_qualification.replace(
    ('LINKER = "'+candidate.OLD_ENTROPY+'"').encode(),('LINKER = "'+candidate.COLD_LINKER+'"').encode(),1)
refused("wrongly_presenting_cold_tool_as_original_entropy",wrong,sha(new))
duplicate=dict(subjects);duplicate[QUALIFICATION]=old_qualification+('\nLINKER = "'+candidate.OLD_ENTROPY+'"\n').encode()
refused("duplicate_original_tool_anchor",duplicate,sha(new))
already=dict(subjects);already[QUALIFICATION]=new_qualification
refused("already_derived_tool_identity",already,sha(new))
refused("wrong_executing_producer_identity",subjects,sha(old))
report=dict(schema="heptatorch.joint501874.exact-source-anchor-candidate.v1",
    status="PASS_ACTUAL_THREE_PREDECESSOR_SOURCE_INVERSES_AND_FOUR_REFUSALS",
    hosted_first_traceback_observed=False,
    not_a_full_preparer_or_numerical_reexecution=True,
    original_native_or_Torch_reexecution=False, original_counts_timeouts_predicates_changed=False,
    old_actual_source_refusal=old_error,
    production_source_change=dict(before=identity(old),after=identity(new),
        before_expression=before.decode(),after_expression=after.decode(),
        full_inverse_exact=True,changed_definition="repository_sources",
        unchanged_definitions=sorted(set(old_defs)-{"repository_sources"})),
    caller_dependency_change=dict(before=identity(old_p),after=identity(new_p),
        whole_inverse_exact=True,all_function_bodies_unchanged=True),
    exact_actual_predecessors={k:identity(v) for k,v in subjects.items()},
    exact_derived_subjects={k:identity(v) for k,v in derived.items()},
    original_qualifier_function_bodies_unchanged=len(definitions(old_qualification)),
    cold_linker_sha256_unchanged=candidate.COLD_LINKER,
    actual_previous_entropy_sha256=candidate.OLD_ENTROPY,
    intended_new_independent_entropy_sha256=candidate.ENTROPY,
    refusal_controls=controls,
    controller_lock_rows_requiring_explicit_update={SOURCE:identity(new),PREPARER:identity(new_p)})
save(OUT/"report.json",encoded(report))
print(json.dumps(report,indent=2))
