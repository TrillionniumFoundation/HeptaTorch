"""Pure reader for all720 actual F32 v2 view/clear/private-graph lifetimes."""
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
SOURCES=(
    "tests/f32_explicit_factory_modes_v1/cases.py",
    "tests/f32_explicit_factory_modes_v1/reference.py",
    "tests/f32_explicit_factory_modes_v1/reference_rows.py",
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
        for coordinate in itertools.product(*(range(n) for n in shape)):
            at=width*(snapshot["offset"]+sum(i*s for i,s in zip(coordinate,strides)))
            need(0<=at and at+width<=len(physical),"observed address is inside complete Storage")
            rebuilt.extend(physical[at:at+width])
    need(bytes(rebuilt)==logical,"observed logical bytes equal full observed physical projection")

def read(reference_dir,recipes,expected_mode):
    """Return (ordered observed rows, provenance); execute neither Torch nor HIA."""
    need(set(expected_mode) == {"deterministic_algorithms", "fill_uninitialized_memory", "warn_only"}
         and all(type(value) is bool for value in expected_mode.values())
         and expected_mode["warn_only"] is False, "caller supplies the exact expected public mode pair")
    directory=Path(reference_dir).resolve(strict=True)
    report_identity=identity(directory/"report.json")
    report=load_json(directory/"report.json")
    need(report["schema"]=="heptatorch.f32-explicit-factory-modes.lifecycle-reference.v1"
         and report["status"]=="PASS_ACTUAL_PINNED_TORCH_F32_EXPLICIT_FACTORY_MODE_LIFECYCLE720_REFERENCE",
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
    mode_keys = {"deterministic_algorithms", "fill_uninitialized_memory", "warn_only"}
    def flags(value):
        need(type(value) is dict and set(value) == mode_keys
             and all(type(item) is bool for item in value.values()),
             "complete literal actual public-mode receipt")
        return value
    need(flags(report["requested_factory_mode"]) == expected_mode
         and flags(report["factory_mode_initial"]) == flags(report["factory_mode_final"])
         and report["mode_scope"] == "explicit public flags around every complete original lifecycle graph",
         "actual requested pair and complete restoration agree with the independent caller")
    argv = process["argv"]
    need(type(argv) is list and all(type(item) is str for item in argv)
         and len(argv) > 3 and argv[1:3] == ["-I", "-B"]
         and argv[3] == str((HERE / "reference.py").resolve()),
         "actual private process invokes the physical new reference source")
    for option, key in (("--deterministic-algorithms", "deterministic_algorithms"),
                        ("--fill-uninitialized-memory", "fill_uninitialized_memory")):
        need(argv.count(option) == 1 and argv.index(option) + 1 < len(argv)
             and argv[argv.index(option) + 1] == str(int(expected_mode[key])),
             "actual argv carries each expected factory-mode flag exactly once")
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
    spec=importlib.util.spec_from_file_location("f32_lifecycle_complete_reference_population",HERE/"cases.py")
    fixtures=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fixtures)
    need(recipes==fixtures.cases() and len(recipes)==720
         and digest(recipes)==fixtures.POPULATION,"complete frozen720 lifecycle recipe population")
    phases_observed=0
    for recipe,row in zip(recipes,rows):
        mode = row["factory_mode"]
        need(type(mode) is dict and set(mode) ==
             {"before", "requested", "active_before", "active_after", "restored"}
             and flags(mode["before"]) == flags(mode["restored"]) == report["factory_mode_initial"]
             and flags(mode["requested"]) == flags(mode["active_before"]) ==
                 flags(mode["active_after"]) == expected_mode,
             "each whole original graph ran under the exact pair and restored all prior flags")
        need(row["id"]==recipe["id"] and row["recipe"]==recipe
             and row["recipe_sha256"]==digest(recipe),"exact input identity and order")
        need(row["actual_torch_executed"] is True and row["native_executed"] is False,
             "actual independent Torch lifecycle row")
        for operand in ("input","seed"):
            initial=row[operand+"_before"]
            state(initial)
            need(all(initial[key]==recipe[operand][key] for key in
                     ("dtype","shape","strides","offset","width","physical_hex")),
                 "actual operand equals all original raw recipe fields")
            need(row["external_"+operand+"_after_hex"]==recipe[operand]["physical_hex"],
                 "all complete external bytes survive the actual lifetime")
        root,seed=row["input_before"],row["seed_before"]
        need(root["identity"]["requires_grad"] is True and root["identity"]["is_leaf"] is True
             and root["identity"]["is_view"] is False and root["identity"]["grad_fn"] is None,
             "actual independent F32 leaf")
        need(seed["identity"]["requires_grad"] is False and seed["identity"]["is_leaf"] is True
             and seed["identity"]["grad_fn"] is None,"actual first-order seed")
        outcome=row["outcome"]
        need(outcome["status"]=="success","all fixed lifecycle recipes require actual success")
        counts["success"]+=1
        initial=outcome["initial_tensors"]
        names=fixtures.graph_names(recipe)
        need(set(initial)==set(names) and initial["root"]==root,
             "entire distinct forward-role population and actual original leaf")
        need(len({value["identity"]["tensor_impl"] for value in initial.values()})==len(initial),
             "each named forward role is a distinct actual Tensor implementation")
        expected_views={}
        for name in names:
            value=initial[name]
            state(value)
            need(value["identity"]["requires_grad"] is True,
                 "every actual forward Tensor participates in this graph")
            if name.startswith("view_"):
                immediate="root"
                if name=="view_a" and recipe["pattern"]=="triangle_view_triangle":
                    immediate="pre"
                elif name=="view_a" and recipe["pattern"]=="nested_view_triangle":
                    immediate="view_outer"
                ultimate="pre" if recipe["pattern"]=="triangle_view_triangle" else "root"
                expected_views[name]=dict(immediate=immediate,ultimate=ultimate)
                need(value["identity"]["is_view"] is True
                     and value["identity"]["is_leaf"] is False
                     and value["identity"]["grad_fn"] is not None
                     and all(value[key]==recipe["view"][key] for key in ("shape","strides","offset"))
                     and value["physical_hex"]==initial[ultimate]["physical_hex"]
                     and value["storage_bytes"]==initial[ultimate]["storage_bytes"]
                     and value["version"]==initial[ultimate]["version"]
                     and value["identity"]["storage_impl"]==initial[ultimate]["identity"]["storage_impl"],
                     "complete actual true-view geometry, bytes, Version and ultimate Storage")
            else:
                need(value["identity"]["is_view"] is False,"all non-view roles are independent Tensors")
                if name!="root":
                    need(value["identity"]["is_leaf"] is False
                         and value["identity"]["grad_fn"] is not None,
                         "actual nonleaf triangular/add graph result")
        independent=[initial[name]["identity"]["storage_impl"] for name in names
                     if not name.startswith("view_")]
        need(len(independent)==len(set(independent))
             and outcome["view_sources"]==expected_views,
             "complete independent Storage population and explicit immediate/ultimate view parents")
        phases=outcome["phases"]
        need([value["label"] for value in phases]==fixtures.phase_names(recipe)
             and len(phases)==18,"entire ordered actual lifetime observations")
        by_label={value["label"]:value for value in phases}
        old_id=new_id=old_storage=new_storage=None
        old_frozen=by_label["backward-2"]["old_public_gradient"]
        final_new=by_label["backward-5"]["new_public_gradient"]
        public=set(names)
        old_count=new_count=0
        old_started=new_started=False
        seed_live=True
        for phase in phases:
            label=phase["label"]
            if label=="backward-0":
                old_count=3
                old_started=True
            elif label=="backward-3":
                new_count=3
                new_started=True
            elif label.startswith("old-public-release-"):
                old_count-=1
            elif label.startswith("new-public-release-"):
                new_count-=1
            elif label=="root-public-release":
                public.remove("root")
            elif label=="intermediate-public-release":
                public={"result"}
            elif label=="graph-public-release":
                public=set()
            elif label=="seed-release":
                seed_live=False
            need(set(phase["public_forward"])==public
                 and all(phase["public_forward"][name]==initial[name] for name in public),
                 "all still-public forward bytes, identities, geometry and Versions remain unchanged")
            need(phase["root_public"]==("root" in public)
                 and phase["result_public"]==("result" in public)
                 and phase["seed"]==(seed if seed_live else None),
                 "actual public graph/seed lifetime census")
            need(phase["source_external_hex"]==recipe["input"]["physical_hex"]
                 and phase["seed_external_hex"]==recipe["seed"]["physical_hex"],
                 "all external source/seed bytes observed at every lifetime phase")
            need(phase["old_public_references"]==old_count
                 and phase["new_public_references"]==new_count
                 and 0<=old_count<=3 and 0<=new_count<=3
                 and phase["old_public_references_are_same_object"] is True
                 and phase["new_public_references_are_same_object"] is True,
                 "three real caller references to each actual gradient object")
            need(type(phase["old_python_weak_alive"]) is bool
                 and type(phase["new_python_weak_alive"]) is bool
                 and phase["old_python_weak_alive"]==bool(old_count),
                 "cleared old object remains alive exactly while caller references remain")
            if new_count:
                need(phase["new_python_weak_alive"] is True,"actual held new gradient remains alive")
            if not old_started:
                need(phase["old_python_weak_alive"] is False,"no old gradient before its actual creation")
            if not new_started:
                need(phase["new_python_weak_alive"] is False,"no new gradient before its actual creation")
            observer="public-root-grad" if "root" in public else \
                     "retained-public-gradient" if new_count else "unobservable-without-public-reference"
            need(phase["root_gradient_observer"]==observer,
                 "private leaf values use actual surviving caller references, not invented Python wrappers")
            need(set(phase["gradients"])=={"root","result"},"complete named gradient population")
            root_gradient=phase["gradients"]["root"]
            result_gradient=phase["gradients"]["result"]
            need((root_gradient is None)==
                 (label in ("constructed","cleared-root") or observer=="unobservable-without-public-reference"),
                 "literal actual observable leaf gradient None/bound state")
            need((result_gradient is None)==("result" not in public or label=="constructed"),
                 "literal actual retained-result gradient None/bound state")
            for role,gradient in phase["gradients"].items():
                if gradient is not None:
                    state(gradient)
                    need(gradient["shape"]==initial[role]["shape"]
                         and gradient["identity"]["requires_grad"] is False
                         and gradient["identity"]["is_leaf"] is True
                         and gradient["identity"]["is_view"] is False
                         and gradient["identity"]["grad_fn"] is None,
                         "complete actual first-order gradient geometry and graph identity")
            for kind,count in (("old",old_count),("new",new_count)):
                gradient=phase[kind+"_public_gradient"]
                need((gradient is None)==(count==0),"complete actual held-gradient None state")
                if gradient is None:
                    continue
                state(gradient)
                need(gradient["shape"]==initial["root"]["shape"]
                     and gradient["identity"]["requires_grad"] is False
                     and gradient["identity"]["is_leaf"] is True
                     and gradient["identity"]["is_view"] is False
                     and gradient["identity"]["grad_fn"] is None,
                     "complete actual caller-held first-order leaf gradient")
                tensor_id=gradient["identity"]["tensor_impl"]
                storage_id=gradient["identity"]["storage_impl"]
                if kind=="old":
                    if old_id is None:
                        old_id,old_storage=tensor_id,storage_id
                    need((tensor_id,storage_id)==(old_id,old_storage),
                         "old actual leaf gradient keeps its Tensor and Storage across all exports")
                    if label not in ("backward-0","backward-1"):
                        need(gradient==old_frozen,"every old export is frozen after clear and through later backwards")
                else:
                    if new_id is None:
                        new_id,new_storage=tensor_id,storage_id
                    need((tensor_id,storage_id)==(new_id,new_storage)
                         and tensor_id!=old_id and storage_id!=old_storage,
                         "clear/rebind creates a distinct actual gradient while old exports are live")
                    need(root_gradient==gradient,"private/public root observation uses that same actual new object")
                    if label.startswith("new-public-release-") or label=="graph-public-release":
                        need(gradient==final_new,"new exported bytes and Version survive all final release orders")
            if old_count and not new_started and label!="cleared-root":
                need(root_gradient==phase["old_public_gradient"],
                     "all initial exports and bound root gradient are the same actual object")
            phases_observed+=1
        need(not public and old_count==new_count==0 and not seed_live
             and phases[-1]["old_python_weak_alive"] is False
             and phases[-1]["new_python_weak_alive"] is False,
             "complete actual graph/seed/old/new public-object cleanup")
        attempts=outcome["backward"]
        need(len(attempts)==6 and outcome["successful_backward_calls"]==6,
             "all six real backward calls")
        for index,(attempt,retain) in enumerate(zip(attempts,recipe["keeps"])):
            label=f"backward-{index}"
            need(attempt==dict(index=index,retain_graph=retain,status="success",
                 phase=label,gradients=by_label[label]["gradients"],
                 root_gradient_observer=by_label[label]["root_gradient_observer"],
                 public_root_released=index>=4,public_intermediates_released=index>=5),
                 "entire literal real backward observation agrees with its full lifetime phase")
            counts["backward_success"]+=1
        need(all(outcome[key] is True for key in (
             "all_eighteen_lifetime_phases_observed",
             "old_gradient_weak_expired_after_final_public_release",
             "all_gradient_objects_expired_after_complete_cleanup",
             "actual_python_reference_counts_not_native_Cpp_refcounts",
             "native_transaction_rollback_not_executed_by_Torch")),
             "explicit actual-object observations and bounded host/native distinction")
    need(counts==dict(success=720,error=0,backward_success=4320,backward_error=0)
         and phases_observed==12960,"entire720 numerical lifetime population and4320 real backwards")
    need(counts==report["counts"],"all actual outcome counts")
    # Recheck bytes after the whole reader, including all streamed observations.
    need(identity(directory/"report.json")==report_identity
         and {name:identity(ROOT/name) for name in SOURCES}==sources
         and {name:identity(directory/name) for name in ARTIFACTS}==artifacts
         and identity(directory/"cases.jsonl.gz")==report["observations"],
         "reference artifacts and sources remain unchanged throughout readback")
    provenance=dict(status="PASS_COMPLETE_ACTUAL_TORCH_F32_EXPLICIT_FACTORY_MODE_LIFECYCLE720_REFERENCE_READBACK",
        reference_report=report_identity,observations=report["observations"],
        population_sha256=report["population_sha256"],cases=len(rows),counts=counts,
        lifetime_phases=phases_observed,coverage=fixtures.coverage(recipes),
        requested_factory_mode=expected_mode, actual_mode_receipts=len(rows),
        complete_original_mode_restoration=True,
        factory_mode_initial=report["factory_mode_initial"], factory_mode_final=report["factory_mode_final"],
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
    parser.add_argument("--deterministic-algorithms",type=int,choices=(0,1),required=True)
    parser.add_argument("--fill-uninitialized-memory",type=int,choices=(0,1),required=True)
    args=parser.parse_args()
    spec=importlib.util.spec_from_file_location("triangle_frozen_rows",HERE/"cases.py")
    fixtures=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fixtures)
    expected_mode=dict(deterministic_algorithms=bool(args.deterministic_algorithms),
        fill_uninitialized_memory=bool(args.fill_uninitialized_memory),warn_only=False)
    rows,provenance=read(args.reference,fixtures.cases(),expected_mode)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(canonical(provenance)+"\n")
    print(canonical(dict(status=provenance["status"],cases=len(rows),counts=provenance["counts"])))

if __name__=="__main__":
    main()
