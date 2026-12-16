"""Complete original104 producer custody with the explicit corrected real-operand mathematical consumer."""
import gzip
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import stat

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
REFERENCE_DIR=ROOT/"tests/typed_triangle_direct_layout_v1"
MODEL_DIR=ROOT/"tests/typed_triangle_direct_layout_ieee_v1"
_receiver_path=HERE/"reference_admission.py"
_receiver_raw=_receiver_path.read_bytes()
assert hashlib.sha256(_receiver_raw).hexdigest()=="8bd399690b370c59751d751846a984563b932e99947fca7cb277cbf97c8099b7"
_receiver_spec=importlib.util.spec_from_file_location("direct104_current_pure_consumer_admission",_receiver_path)
receiver=importlib.util.module_from_spec(_receiver_spec)
exec(compile(_receiver_raw,str(_receiver_path),"exec",dont_inherit=True,optimize=0),receiver.__dict__)
assert _receiver_path.read_bytes()==_receiver_raw
ANCHOR_SHA="0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0"
WHEEL=dict(bytes=209530490,sha256="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3")
VERSION="2.15.0+cpu"
GIT="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
SOURCES=(
    "tests/typed_triangle_direct_layout_v1/cases.py",
    "tests/typed_triangle_direct_layout_v1/reference.py",
    "tests/typed_triangle_direct_layout_v1/reference_rows.py",
    "tests/typed_triangle_direct_layout_v1/model.py",
    "tests/typed_triangle60011_v2/cases.py",
    "tests/typed_triangle60011_v2/reference.py",
    "tests/typed_triangle60011_v2/model.py",
    "tests/typed_triangle60011_layout_probe_v1/observe.py",
    "tests/typed_triangle60011_native_v1/negative.py",
    "tests/typed_backward_ieee_v1/scenarios.py",
    "tests/rankn_triangle_autograd_v1/cases.py",
    "tests/rankn_triangle_v1/cases.py",
    "tests/rankn_expand_v1/reference.py",
    "compatibility/pytorch-oracle-lock.json",
    "compatibility/pytorch-official-wheel-members.json"
)
ARTIFACTS=("population.json","installed-before.json","installed-after.json",
           "maps-before.txt","maps-after.txt")

def need(ok,message):
    if not ok:
        raise ValueError(message)

def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False)

def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()

def identity(path):
    path=Path(path).resolve(strict=True)
    before=path.stat()
    need(stat.S_ISREG(before.st_mode),"ordinary retained file")
    size,state=0,hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda:stream.read(1<<20),b""):
            size+=len(block)
            state.update(block)
    after=path.stat()
    fields=("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns","st_mode")
    need(all(getattr(before,key)==getattr(after,key) for key in fields)
         and size==before.st_size,"file changed during complete read")
    return dict(bytes=size,sha256=state.hexdigest())

def load_json(path):
    with path.open("r",encoding="utf-8") as stream:
        return json.load(stream)

def validate_snapshot(snapshot):
    fields=("dtype","shape","strides","offset","numel","width","storage_bytes",
            "logical_hex","physical_hex","version")
    need(all(key in snapshot for key in fields),"complete observed Tensor snapshot")
    shape,strides=snapshot["shape"],snapshot["strides"]
    need(len(shape)==len(strides) and all(type(n) is int and n>=0 for n in shape)
         and all(type(s) is int and s>=0 for s in strides),"observed nonnegative geometry")
    width=snapshot["width"]
    need(snapshot["dtype"] in (0,1,2,4,5,6)
         and width=={0:4,1:1,2:8,4:8,5:2,6:2}[snapshot["dtype"]],"observed dtype width")
    need(type(snapshot["offset"]) is int and snapshot["offset"]>=0
         and type(snapshot["version"]) is int and snapshot["version"]>=0,
         "observed offset and Version")
    physical=bytes.fromhex(snapshot["physical_hex"])
    logical=bytes.fromhex(snapshot["logical_hex"])
    need(len(physical)==snapshot["storage_bytes"]
         and snapshot["numel"]==math.prod(shape)
         and len(logical)==snapshot["numel"]*width,"complete physical and logical byte counts")
    rebuilt=bytearray()
    if snapshot["numel"]:
        active=[(n,s) for n,s in zip(shape,strides) if n!=1]
        for coordinate in itertools.product(*(range(n) for n,s in active)):
            at=width*(snapshot["offset"]+sum(i*item[1] for i,item in zip(coordinate,active)))
            need(0<=at and at+width<=len(physical),"observed address is inside complete Storage")
            rebuilt.extend(physical[at:at+width])
    need(bytes(rebuilt)==logical,"observed logical bytes equal full observed physical projection")

class Rows:
    """Repeatable complete streaming reader; large raw16 populations never accumulate in memory."""
    def __init__(self, directory, recipes, expected, model):
        self.directory, self.recipes = directory, recipes
        self.expected, self.model = expected, model

    def __len__(self):
        return len(self.recipes)

    def __iter__(self):
        path = self.directory / "cases.jsonl.gz"
        need(identity(path) == self.expected, "complete original observation bytes before streaming")
        seen = set()
        count = 0
        with gzip.open(path, "rt", encoding="utf-8") as stream:
            for line in stream:
                need(bool(line.strip()) and count < len(self.recipes),
                     "no empty or surplus observed records")
                row = json.loads(line)
                recipe = self.recipes[count]
                need(row["id"] not in seen and row["id"] == recipe["id"],
                     "complete unique observed population in original input order")
                self.model.validate_row(recipe, row, validate_snapshot)
                seen.add(row["id"])
                count += 1
                yield row
        need(count == len(self.recipes) and len(seen) == count,
             "complete observed population without missing records")
        need(identity(path) == self.expected,
             "complete original observation bytes remain unchanged after streaming")


def observed_controls(model, recipe, original):
    """Reject mutations of an actual complete small observed row; preserve its original bytes."""
    import copy
    before = canonical(original)
    model.validate_row(recipe, original, validate_snapshot)

    def phases(row):
        return {value["label"]: value for value in row["outcome"]["phases"]}

    def first_values(row):
        phase = phases(row)["backward-0"]
        return (phase["gradient"], phase["old_public_gradient"],
                row["outcome"]["backward"][0]["gradient"])

    def corrupt_bits(row):
        for value in first_values(row):
            for field in ("physical_hex", "logical_hex"):
                raw = bytearray.fromhex(value[field])
                raw[0] ^= 1
                value[field] = raw.hex()

    def corrupt_version(row):
        for value in first_values(row):
            value["version"] += 1
            value["identity"]["version"] += 1

    def corrupt_layout(row):
        for value in first_values(row):
            value["strides"][0] += 1

    controls = (
        ("complete_first_raw16_changed", corrupt_bits),
        ("complete_first_Version_changed", corrupt_version),
        ("positive_singleton_gradient_layout_changed", corrupt_layout),
        ("one_lifetime_phase_missing", lambda r: r["outcome"]["phases"].pop(3)),
        ("actual_target_changed", lambda r: r["outcome"]["backward"][0].update(target="compat")),
        ("clear_still_bound", lambda r: phases(r)["cleared-root"].update(
            gradient=copy.deepcopy(phases(r)["backward-3"]["gradient"]))),
        ("old_export_lifetime_lost", lambda r: phases(r)["backward-0"].update(old_public_retained=False)),
        ("surplus_public_forward_role", lambda r: phases(r)["constructed"]["public_forward"].update(
            surplus=copy.deepcopy(r["input_before"]))),
        ("source_backing_changed", lambda r: phases(r)["constructed"].update(source_external_hex="00")),
        ("new_gradient_reuses_old_Tensor_identity", lambda r:
            phases(r)["backward-4"]["new_public_gradient"]["identity"].update(
                tensor_impl=phases(r)["backward-0"]["old_public_gradient"]["identity"]["tensor_impl"])),
        ("seed_aliases_root_Storage", lambda r: r["seeds_before"][0]["identity"].update(
            storage_impl=r["input_before"]["identity"]["storage_impl"])),
        ("new_object_not_reclaimed", lambda r: r["outcome"]["phases"][-1].update(new_python_weak_alive=True)),
    )
    outcomes = []
    for name, mutate in controls:
        changed = copy.deepcopy(original)
        mutate(changed)
        try:
            model.validate_row(recipe, changed, validate_snapshot)
        except ValueError as error:
            outcomes.append(dict(name=name, rejected=True, exception_type=type(error).__name__, message=str(error)))
        else:
            raise ValueError("actual complete observed-row corruption accepted: " + name)
    need(len(outcomes) == 12 and canonical(original) == before,
         "all12 actual complete-observation corruptions rejected without altering the original")
    model.validate_row(recipe, original, validate_snapshot)
    return dict(status="PASS_COMPLETE_OBSERVED_DIRECT_LAYOUT104_NEGATIVE_CONTROLS",
                rejected=len(outcomes), controls=outcomes, original_unchanged=True)

def read(reference_dir,recipes):
    """Return (ordered observed rows, provenance); execute neither Torch nor HIA."""
    current_consumer=receiver.actual(globals())
    current_source_controls=json.loads(receiver.canonical(receiver.source_controls()))
    directory=Path(reference_dir).resolve(strict=True)
    report_identity=identity(directory/"report.json")
    report=load_json(directory/"report.json")
    need(report["schema"]=="heptatorch.typed-triangle-direct-layout.lifecycle-reference.v1"
         and report["status"]=="PASS_ACTUAL_PINNED_TORCH_TYPED_DIRECT_LAYOUT104_LIFECYCLE_REFERENCE",
         "completed actual Torch reference")
    need(report["actual_torch_executed"] is True and report["torch_executed"] is True
         and report["native_executed"] is False
         and report["whole_pytorch_contract_qualified"] is False
         and report["full_pytorch_rewrite_complete"] is False,
         "actual reference execution and bounded scope")
    need(report["cases"]==report["planned_cases"]==len(recipes)
         and report["population_sha256"]==digest(recipes),"complete exact input population")
    need(set(report["sources_before"])==set(SOURCES)
         and report["sources_before"]==report["sources_after"],"exact source census and stable sources")
    sources={name:identity(ROOT/name) for name in SOURCES}
    need(sources==report["sources_before"],"complete reference sources match the current fixed reader")
    need(sources["tests/rankn_expand_v1/reference.py"]["sha256"]==
         "37946d1ecd281a439c4e7cba8a5ad14beb0af687fb708b9416851ca28417dccd",
         "unchanged complete raw-storage/custody helper")
    need(sources["compatibility/pytorch-official-wheel-members.json"]["sha256"]==ANCHOR_SHA,
         "independently pinned official member anchor")
    need(report["wheel_before"]==report["wheel_after"]==WHEEL,
         "exact complete original wheel before and after")
    need(set(report["artifacts"])==set(ARTIFACTS),"complete required retained artifact census")
    artifacts={name:identity(directory/name) for name in ARTIFACTS}
    need(artifacts==report["artifacts"]
         and identity(directory/"cases.jsonl.gz")==report["observations"],"all retained original bytes")
    need(load_json(directory/"population.json")==recipes,"all stored input recipes and original order")
    before=load_json(directory/"installed-before.json")
    after=load_json(directory/"installed-after.json")
    need(before==after and before["count"]==report["immutable_installed_members"]==12567,
         "complete official immutable installation before and after")
    anchor=load_json(ROOT/"compatibility/pytorch-official-wheel-members.json")
    need(len(anchor["members"])==13337 and anchor["wheel"]["sha256"]==WHEEL["sha256"],
         "complete original official member population")
    rewritten=anchor["captured_core_members"]["original-wheel-RECORD"]
    expected={name:{key:row[key] for key in ("bytes","sha256")}
              for name,row in anchor["members"].items()
              if row["kind"]=="file" and name!=rewritten}
    need(len(expected)==12567 and before["members"]==expected,
         "every original immutable installed member matches its independent anchor")
    mapped_library=str(Path(before["root"])/"torch/lib/libtorch_cpu.so")
    need(all(mapped_library in (directory/name).read_text()
             for name in ("maps-before.txt","maps-after.txt")),
         "the verified actual libtorch_cpu mapping before and after")
    process=report["process"]
    need(process["torch_version"]==VERSION and process["torch_git"]==GIT
         and process["cpu_capability"]=="AVX2"
         and process["threads"]==process["interop_threads"]==1,"fixed actual execution profile")
    need(all(process["flags"][key]==1 for key in
             ("isolated","ignore_environment","no_user_site","dont_write_bytecode"))
         and process["flags"]["optimize"]==0,"original isolated unoptimized reference process")
    spec=importlib.util.spec_from_file_location("typed_triangle_complete_reference_population",REFERENCE_DIR/"cases.py")
    fixtures=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fixtures)
    need(identity(REFERENCE_DIR/"cases.py") == dict(bytes=8979, sha256="6e973d1cac73c06bd9197a783e58a8892107bf4efb72fe80f0d94f2e732324e4"),
         "complete exact96 direct-only plus eight migration companion recipes")
    model_path=MODEL_DIR/"model.py"
    model_identity=identity(model_path)
    need(model_identity == dict(bytes=24005, sha256="d95c106559ba2bcfd192de9e7a9698515e97e59224934f24b40e06b1d6154657"),
         "complete independent raw16, layout and lifetime mathematical reader")
    spec=importlib.util.spec_from_file_location("typed_triangle_complete_reference_model",model_path)
    model=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(model)
    need(identity(model_path)==model_identity,
         "entire independent reader source unchanged after import")
    actual_model_code=receiver.predicates.assert_actual_module(model)
    need(recipes==fixtures.cases() and len(recipes)==fixtures.TOTAL==104,
         "complete fixed104 genuinely direct public graphs with explicit predecessor provenance")
    pure_controls=model.controls(validate_snapshot)
    rows=Rows(directory,recipes,report["observations"],model)
    counts=dict(success=0,error=0,backward_success=0,backward_error=0)
    phases_observed=0
    negative=None
    first_bindings={}
    facts_digest=hashlib.sha256()
    for index,row in enumerate(rows):
        recipe=recipes[index]
        proof=model.validate_row(recipe,row,validate_snapshot)
        if index==0:
            negative=observed_controls(model,recipe,row)
        counts["success"]+=1
        counts["backward_success"]+=proof["backwards"]
        phases_observed+=proof["phases"]
        facts_digest.update((canonical(proof)+"\n").encode())
        first_bindings[recipe["id"]]=dict(category=recipe["category"], layout=recipe["layout"],
            gradient_versions=proof["gradient_versions"], first_binding_strides=proof["first_binding_strides"],
            actual_forward_calls_sha256=digest(row["outcome"]["actual_forward_calls"]),
            actual_backward_calls_sha256=digest([value["actual_call"] for value in row["outcome"]["backward"]]),
            actual_backward_targets=[value["actual_call"]["target_role"] for value in row["outcome"]["backward"]])
    need(counts==dict(success=104,error=0,backward_success=832,backward_error=0)
         and phases_observed==1664 and len(first_bindings)==104
         and negative["rejected"]==12,
         "entire104 direct-only actual lifetimes,832 backwards and104 complete first-layout/call comparisons")
    need(counts==report["counts"],"all actual outcome counts")
    # Recheck bytes after the whole reader, including all streamed observations.
    need(identity(directory/"report.json")==report_identity
         and {name:identity(ROOT/name) for name in SOURCES}==sources
         and {name:identity(directory/name) for name in ARTIFACTS}==artifacts
         and identity(directory/"cases.jsonl.gz")==report["observations"],
         "reference artifacts and sources remain unchanged throughout readback")
    need(receiver.predicates.assert_actual_module(model)==actual_model_code,
         "entire actual corrected model CodeTypes unchanged after every observed lifetime")
    receiver.recheck(current_consumer,globals())
    provenance=dict(status="PASS_COMPLETE_ACTUAL_TORCH_TYPED_DIRECT_IEEE104_LIFECYCLE_REFERENCE_READBACK",
        reference_report=report_identity,observations=report["observations"],
        population_sha256=report["population_sha256"],cases=len(rows),counts=counts,
        lifetime_phases=phases_observed,coverage=fixtures.coverage(recipes),
        immutable_installed_members=12567,sources=sources,artifacts=artifacts,
        torch_version=VERSION,torch_git=GIT,wheel=WHEEL,
        all_complete_observed_rows_validated=True, actual_rows_streamed=True,
        complete_math_layout_lifetime_proofs_sha256=facts_digest.hexdigest(),
        complete_first_binding_comparisons=first_bindings,
        observed_corruption_controls=negative,pure_model_controls=pure_controls,
        actual_torch_executed_by_reader=False,native_executed_by_reader=False,
        second_independent_numerical_oracle_claimed=False,
        complete_python_support_custody=report["complete_python_support_custody"],
        actual_frozen_producer_sources_preserved=True,
        complete_current_mathematical_consumer=current_consumer,
        complete_current_source_controls=current_source_controls,
        actual_current_model_CodeTypes=actual_model_code,
        original_reference_failure_reclassified=False,
        whole_pytorch_contract_qualified=False)
    return rows,provenance

def main():
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    spec=importlib.util.spec_from_file_location("triangle_frozen_rows",REFERENCE_DIR/"cases.py")
    fixtures=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fixtures)
    rows,provenance=read(args.reference,fixtures.cases())
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(canonical(provenance)+"\n")
    print(canonical(dict(status=provenance["status"],cases=len(rows),counts=provenance["counts"])))

if __name__=="__main__":
    main()
