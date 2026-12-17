"""Pure reader for the complete independent actual-Torch triangle graph reference."""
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
ANCHOR_SHA="0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0"
WHEEL=dict(bytes=209530490,sha256="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3")
VERSION="2.15.0+cpu"
GIT="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
SOURCES=("tests/rankn_triangle_autograd_v1/cases.py","tests/rankn_triangle_autograd_v1/reference.py",
         "tests/rankn_triangle_autograd_v1/reference_rows.py","tests/rankn_triangle_v1/cases.py",
         "tests/rankn_expand_v1/reference.py",
         "compatibility/pytorch-oracle-lock.json","compatibility/pytorch-official-wheel-members.json")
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
        for coordinate in itertools.product(*(range(n) for n in shape)):
            at=width*(snapshot["offset"]+sum(i*s for i,s in zip(coordinate,strides)))
            need(0<=at and at+width<=len(physical),"observed address is inside complete Storage")
            rebuilt.extend(physical[at:at+width])
    need(bytes(rebuilt)==logical,"observed logical bytes equal full observed physical projection")

def read(reference_dir,recipes):
    """Return (ordered observed rows, provenance); execute neither Torch nor HIA."""
    directory=Path(reference_dir).resolve(strict=True)
    report_identity=identity(directory/"report.json")
    report=load_json(directory/"report.json")
    need(report["schema"]=="heptatorch.rankn-triangle-autograd.reference.v1"
         and report["status"]=="PASS_ACTUAL_PINNED_TORCH_TRIANGLE_AUTOGRAD_REFERENCE",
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
    rows=[]
    with gzip.open(directory/"cases.jsonl.gz","rt",encoding="utf-8") as stream:
        for line in stream:
            need(bool(line.strip()),"no empty observation records")
            rows.append(json.loads(line))
    need(len(rows)==len(recipes) and len({row["id"] for row in rows})==len(rows),
         "complete unique observations without duplicate or missing rows")
    counts=dict(success=0,error=0,backward_success=0,backward_error=0)
    def state(value):
        validate_snapshot(value)
        need(value["dtype"] == 0, "only actual F32 graph observations")
        meta = value["identity"]
        need(all(type(meta[key]) is int and meta[key] > 0 for key in ("tensor_impl", "storage_impl")),
             "actual Tensor and Storage implementation identities")
        need(all(type(meta[key]) is bool for key in
                 ("is_leaf", "is_view", "base_is_input", "requires_grad")), "actual graph identity flags")
        need(meta["version"] == value["version"]
             and (meta["grad_fn"] is None or isinstance(meta["grad_fn"], str)), "actual Version and grad function")
    def exception(value):
        need(all(isinstance(value.get(key),str) for key in
                 ("exception_type", "exception_module", "message")), "complete literal actual exception")
    for recipe,row in zip(recipes,rows):
        need(row["id"]==recipe["id"] and row["recipe"]==recipe
             and row["recipe_sha256"]==digest(recipe),"exact input identity and order")
        need(row["actual_torch_executed"] is True and row["native_executed"] is False,
             "actual independent Torch row")
        for label, operand in (("input", "input"), ("seed", "seed")):
            before = row[label + "_before"]
            state(before)
            need(row[label + "_after"] == before, "actual original operand remains unchanged")
            need(all(before[key] == recipe[operand][key] for key in
                     ("dtype","shape","strides","offset","width","physical_hex")),
                 "the actual operand matches every raw input recipe field")
        root = row["input_before"]
        need(root["identity"]["requires_grad"] and root["identity"]["is_leaf"]
             and root["identity"]["grad_fn"] is None, "actual leaf participates in AD")
        need(row["seed_before"]["identity"]["requires_grad"] is False, "first-order seed")
        outcome=row["outcome"]
        need(outcome["status"] in ("success", "error"),"explicit actual success or error")
        counts[outcome["status"]]+=1
        if outcome["status"]=="error":
            need("tensors" not in outcome and "backward" not in outcome, "failed actual graph has no invented result")
            exception(outcome)
            continue
        names = {"root", "source", "y", "result"} | ({"other"} if recipe["category"] == "branch" else set())
        tensors, aliases = outcome["tensors"], outcome["aliases"]
        need(set(tensors) == set(aliases) == names, "complete graph Tensor and alias census")
        need(tensors["root"] == root, "actual graph retains the full original leaf")
        for name, tensor in tensors.items():
            state(tensor)
            need(tensor["identity"]["requires_grad"] is True, "every actual forward node participates in AD")
            need(aliases[name] in names and tensors[aliases[name]] == tensor,
                 "observed Python alias agrees with complete actual Tensor identity")
        for first in names:
            for second in names:
                need((aliases[first] == aliases[second]) ==
                     (tensors[first]["identity"]["tensor_impl"] == tensors[second]["identity"]["tensor_impl"]),
                     "all actual Tensor alias equivalence classes")
        need(tensors["y"]["shares_storage"] is False and tensors["y"]["identity"]["grad_fn"] is not None
             and not tensors["y"]["identity"]["is_view"], "actual independent triangular graph output")
        attempts=outcome["backward"]
        need(len(attempts) == 4, "all planned backward attempts retained")
        for index, (step, retain) in enumerate(zip(attempts, (True, True, False, False))):
            need(step["index"] == index and step["retain_graph"] is retain
                 and step["status"] in ("success", "error"), "literal observed backward order and status")
            counts["backward_" + step["status"]] += 1
            if step["status"] == "error":
                exception(step)
            need(step["forward_after"] == tensors and step["seed_after"] == row["seed_before"],
                 "every backward attempt preserves forward values, geometry, identity and Version")
            need(set(step["gradients"]) == names, "complete actual named gradient census")
            for name, gradient in step["gradients"].items():
                if gradient is not None:
                    state(gradient)
                    need(gradient["shape"] == tensors[name]["shape"]
                         and gradient["identity"]["requires_grad"] is False
                         and gradient["identity"]["grad_fn"] is None, "actual first-order gradient geometry and AD flags")
                need(gradient == step["gradients"][aliases[name]], "actual alias gradients agree")
        need(row["external_input_after_hex"] == recipe["input"]["physical_hex"]
             and row["external_seed_after_hex"] == recipe["seed"]["physical_hex"],
             "all external operand bytes remain unchanged")
    need(counts==report["counts"],"all actual outcome counts")
    # Recheck bytes after the whole reader, including all streamed observations.
    need(identity(directory/"report.json")==report_identity
         and {name:identity(ROOT/name) for name in SOURCES}==sources
         and {name:identity(directory/name) for name in ARTIFACTS}==artifacts
         and identity(directory/"cases.jsonl.gz")==report["observations"],
         "reference artifacts and sources remain unchanged throughout readback")
    provenance=dict(status="PASS_COMPLETE_ACTUAL_TORCH_TRIANGLE_AUTOGRAD_REFERENCE_READBACK",
        reference_report=report_identity,observations=report["observations"],
        population_sha256=report["population_sha256"],cases=len(rows),counts=counts,
        immutable_installed_members=12567,sources=sources,artifacts=artifacts,
        torch_version=VERSION,torch_git=GIT,wheel=WHEEL,
        actual_torch_executed_by_reader=False,native_executed_by_reader=False,
        second_independent_numerical_oracle_claimed=False,
        complete_python_support_custody=report["complete_python_support_custody"],
        whole_pytorch_contract_qualified=False)
    return rows,provenance

def main():
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    spec=importlib.util.spec_from_file_location("triangle_frozen_rows",HERE/"cases.py")
    fixtures=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fixtures)
    rows,provenance=read(args.reference,fixtures.cases())
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(canonical(provenance)+"\n")
    print(canonical(dict(status=provenance["status"],cases=len(rows),counts=provenance["counts"])))

if __name__=="__main__":
    main()
