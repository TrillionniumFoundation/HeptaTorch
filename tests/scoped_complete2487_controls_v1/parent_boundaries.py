"""Record and replay parent singleton/depth9 refusals beside complete successor16 actual inputs."""
import argparse
import collections
import contextlib
import copy
import hashlib
import importlib
import importlib.util
import itertools
import json
import os
from pathlib import Path
import signal
import sys
import time
import traceback
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
COMMON_SHA = "65c3fe435843cbb473a29314442b1aaa050da969dbc19b164bc98737700804d0"
CONSTRUCT_SHA = "be5f8f3160acd2f4746547ab6fa6e3df6370bee9ec754ae506bb31a7246304d2"
_raw = (HERE / "common.py").read_bytes()
if hashlib.sha256(_raw).hexdigest() != COMMON_SHA:
    raise AssertionError("complete boundary common source")
_spec = importlib.util.spec_from_file_location("scope_parent_boundary_common", HERE / "common.py")
common = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(HERE / "common.py"), "exec", dont_inherit=True, optimize=0), common.__dict__)
need = common.need
construct = common.load(HERE / "construct.py", "scope_parent_boundary_construct", CONSTRUCT_SHA)
KEYS = ("snapshots","backwards","late_rollbacks","private_leaf_backwards","private_chain_backwards",
        "gradients_created","clears","domain_refusals","format_refusals","tensors_retired",
        "views_created","create_rollbacks","create_refusals","private_intermediates_retained",
        "chain_holds_reclaimed","legacy_family_refusals")
SHADOWED = ("support","cases","snapshot","model","custody","reference_binding","gradient_observer",
            "observer223","scope","gate","artifact_adapter","build_binding","execution_support",
            "execution_adapter")
NATIVE_SCHEMA = "heptatorch.scoped-complete2487.parent-boundaries16.native.v1"
NATIVE_STATUS = "PASS_COMPLETE_PARENT16_SINGLETON_AND_DEPTH9_REFUSALS_WITH_FULL_OWNER"
REPLAY_SCHEMA = "heptatorch.scoped-complete2487.parent-boundaries16.raw-replay.v1"
REPLAY_STATUS = "PASS_COMPLETE_PARENT16_BOUNDARY_RAW_REPLAY"


@contextlib.contextmanager
def package(directory, names):
    directory = Path(directory).resolve(strict=True)
    before_path = sys.path.copy()
    before = {name:sys.modules.get(name) for name in SHADOWED}
    for name in SHADOWED:
        sys.modules.pop(name, None)
    sys.path.insert(0, str(directory))
    try:
        modules = {}
        for name in names:
            value = importlib.import_module(name)
            need(Path(value.__file__).resolve() == directory / (name + ".py"),
                 "actual complete module from the declared generated producer")
            modules[name] = value
        yield types.SimpleNamespace(**modules)
    finally:
        sys.path[:] = before_path
        for name in SHADOWED:
            sys.modules.pop(name, None)
            if before[name] is not None:
                sys.modules[name] = before[name]


def source_inputs():
    inputs = common.Inputs()
    for path in common.producer_paths():
        relative = path.relative_to(ROOT).as_posix()
        expected = dict(sha256=common.ORIGINAL_PINS[relative]) if relative in common.ORIGINAL_PINS else None
        inputs.read(path, expected)
    return inputs


def helpers(gate):
    source = gate.source.decode()
    original_setup = construct.definition(source, "setup")
    marker = '    for i,g in enumerate(spec["views"]):\n'
    need(original_setup.count(marker) == 1, "one original complete input-construction prefix")
    prefix, suffix = original_setup.split(marker, 1)
    current_setup = prefix.replace("def setup(", "def setup_parent_inputs(", 1) + "    return public,state\n"
    need(current_setup.count("def setup_parent_inputs(") == 1
         and current_setup.replace("def setup_parent_inputs(", "def setup(", 1)[:-len("    return public,state\n")]
         + marker + suffix == original_setup, "complete original setup body recovered")
    original_release = construct.definition(source, "release")
    before = 'op,action=(2300,10)if role=="base"or role.startswith("v")else(2300,6)if role.startswith("grad")else(147,5)'
    after = 'op,action=(164,4)if role=="base"else(2300,10)if role.startswith("v")else(2300,6)if role.startswith("grad")else(147,5)'
    need(original_release.count(before) == 1, "one explicit strict-leaf public release selection")
    current_release = original_release.replace(before, after, 1).replace(
        "def release(", "def release_parent_singleton(", 1)
    inverse = current_release.replace("def release_parent_singleton(", "def release(", 1).replace(after,before,1)
    need(inverse == original_release and current_release.count(after) == 1,
         "whole original release body and every physical retirement predicate retained")
    namespace = dict(gate.implementation.__dict__)
    exec(compile(current_setup + "\n" + current_release,
                 str(HERE / "parent_boundaries.py") + ":two-complete-parent-helpers",
                 "exec", dont_inherit=True, optimize=0), namespace)
    proof = dict(schema="heptatorch.scoped-positive64.parent-boundary-helper-inverses.v1",
        complete_parent_gate_source=common.byte_identity(gate.source),
        complete_parent_gate_derivation=gate.ADMISSION,
        functions={
            "setup_parent_inputs":dict(original_name="setup",original_text=original_setup,current_text=current_setup,
                original=common.byte_identity(original_setup.encode()),current=common.byte_identity(current_setup.encode()),
                whole_original_body_recovered=True,
                purpose="complete original input construction, before any view is attempted"),
            "release_parent_singleton":dict(original_name="release",original_text=original_release,current_text=current_release,
                original=common.byte_identity(original_release.encode()),current=common.byte_identity(current_release.encode()),
                whole_original_body_recovered=True,
                purpose="original strict-leaf164 action4 for the parent count1 leaf; every original ownership predicate retained")},
        old88_original_gate_module_and_globals_unmodified=True)
    return namespace["setup_parent_inputs"], namespace["release_parent_singleton"], proof


def input_observation(gate, f, run, public, state, row):
    """Compare the complete selected initial physical roles to actual fresh Torch fields."""
    expected = row["events"][0]
    need(expected["action"] == "observe" and expected["label"] == "before"
         and set(public) <= set(expected["images"]), "original actual full initial observation")
    owner, memory, owned, physical, witnesses, audit = gate.state_capture(
        f, run, public, state, "parent-initial-complete-owner")
    images = {}
    for role, token in public.items():
        value, seen = gate.capture(memory, token, role, state)
        images[role] = value
    gate.model.compare_images(images, {name:expected["images"][name] for name in public},
                              "parent entire initial actual-reference fields")
    relations = {a+"--"+b:dict(same_tensor=public[a]==public[b],
        same_storage=physical[a]["storage"]==physical[b]["storage"],
        left_version=physical[a]["version"],right_version=physical[b]["version"])
        for a,b in itertools.combinations(public,2)}
    expected_relations = {name:value for name,value in expected["relations"].items()
                          if all(role in public for role in name.split("--"))}
    need(relations == expected_relations, "all selected actual Tensor/Storage/Version relations")
    need(physical["base"]["gradient_node"] == 0 and expected["leaf_grad_role"] is None,
         "both actual inputs have no preexisting gradient")
    run.structural.append(dict(label="parent-actual-reference-input-fields",
        images=images, relations=relations, physical=physical, witnesses=witnesses, audit=audit,
        complete_actual_reference_case=row["spec"]["index"], actual_backward_performed_on_parent=False,
        owner_sha256=common.sha(owner["bytes"]), owner_length=owner["length"]))
    run.counts["snapshots"] += len(images)


def execute(gate, f, run, row, setup_inputs, release_singleton):
    full = row["spec"]
    need(full["implementation_domain"] == "supported" and len(full["views"]) == 64
         and full["base"]["storage_elements"] in (1,2)
         and len(full["base"]["shape"]) in (5,64) and full["base"]["dtype"] in (5,6),
         "one complete actual successor input for paired parent boundary")
    run.counts = dict.fromkeys(KEYS,0)
    spec = copy.deepcopy(full)
    singleton = spec["base"]["storage_elements"] == 1
    if singleton:
        public,state = setup_inputs(f,run,spec)
        need(set(public) == {"base","seed"} and not state["views"], "exact original input prefix only")
        for family in (217,220):
            before = run.owner("parent-singleton-"+str(family)+"-before",True)
            geometry = copy.deepcopy(spec["views"][0])
            geometry["family"] = family
            raw = f.native.geometry(gate.view_constructor(spec,geometry))
            run.call(((2300,1,11 if family==217 else 7,public["base"],run.wire.Payload(raw),len(raw),0,0),),
                     label="parent-valid-singleton-"+str(family)+"-refused",error=7)
            need(run.owner("parent-singleton-"+str(family)+"-after",True) == before,
                 "whole original parent Owner including identity unchanged by valid-singleton refusal")
            run.counts["create_refusals"] += 1
    else:
        spec["views"] = spec["views"][:8]
        spec["roots"] = ["v7"]
        spec["topology"] = "alternating8"
        public,state = gate.setup(f,run,spec)
        need(len(state["views"]) == 8 and run.counts["create_refusals"] == 5,
             "entire original eight-view construction and both original depth9 refusal controls")
    input_observation(gate,f,run,public,state,row)
    for name in [name for name in tuple(public) if name.startswith("v")]:
        gate.release(f,run,public,state,name)
    if singleton:
        release_singleton(f,run,public,state,"base")
    else:
        gate.release(f,run,public,state,"base")
    gate.release(f,run,public,state,"seed")
    owner,memory,owned,physical,witnesses,audit = gate.state_capture(
        f,run,public,state,"parent-boundary-final-complete-reclamation")
    need(not public and not state["base_alive"] and not owned and not physical and not witnesses,
         "all eight actual Owner tables and retained descriptor arenas reclaimed")
    expected = dict.fromkeys(KEYS,0)
    expected.update(snapshots=2 if singleton else 10,tensors_retired=2 if singleton else 10,
        views_created=0 if singleton else 8,create_rollbacks=0 if singleton else 8,
        create_refusals=2 if singleton else 5,private_intermediates_retained=0 if singleton else 7,
        chain_holds_reclaimed=0 if singleton else 8)
    need(run.counts == expected, "entire exact paired parent boundary population")
    return dict(index=full["index"],name=full["name"],implementation_domain="parent_boundary_refusal_only",
        actual_counts=run.counts,frames=len(run.frames),owners=len(run.owners),
        ordered_events=len(run.events),final_audit=audit,
        automatic_backward_executed=False,real_leaf_grad_binding=False,
        original_parent_singleton_refusals=2 if singleton else 0,
        original_parent_depth9_refusals=0 if singleton else 2,
        actual_reference_initial_roles=2 if singleton else 10,
        full_successor_reference_case_retained=True,native_allocator_faults_executed=False,
        full_pytorch_rewrite_complete=False)


def totals(children,counts):
    need(len(children) == 16 and [row["geometry_index"] for row in children] == list(range(16)),
         "every paired parent child in original successor input order")
    expected = dict.fromkeys(KEYS,0)
    expected.update(snapshots=96,tensors_retired=96,views_created=64,create_rollbacks=64,
                    create_refusals=56,private_intermediates_retained=56,chain_holds_reclaimed=64)
    need(dict(counts) == expected
         and sum(row["final"]["original_parent_singleton_refusals"] for row in children) == 16
         and sum(row["final"]["original_parent_depth9_refusals"] for row in children) == 16,
         "all eight singleton and eight depth8 parent controls; no early-complete claim")
    return dict(frames=sum(row["frames"] for row in children),
        owner_observations=sum(row["owner_observations"] for row in children),
        ordered_events=sum(row["final"]["ordered_events"] for row in children),
        fields=17*counts["snapshots"],actual_counts=dict(counts),native_children=16,
        original_parent_singleton_refusals=16,original_parent_depth9_refusals=16)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode",choices=("native","replay"),required=True)
    for name in ("parent-producer","candidate-producer","parent-build","reference","original-package","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--record",type=Path)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "assertion-enabled isolated complete parent-boundary process")
    for name in ("parent_producer","candidate_producer","parent_build","reference","original_package"):
        setattr(args,name,getattr(args,name).resolve(strict=True))
    need((args.record is None) == (args.mode == "native"), "raw record only for the pure route")
    output = args.output.absolute()
    need(output == output.resolve() and not output.exists(), "fresh canonical output")
    own = source_inputs()
    parent_source = construct.validate(args.parent_producer)
    candidate_source = construct.validate(args.candidate_producer)
    need(parent_source["profile"] == "parent88" and candidate_source["profile"] == "candidate16",
         "two complete distinct generated populations")
    with package(args.candidate_producer,("support","cases","model","reference_binding")) as candidate:
        reference = candidate.reference_binding.bind(args.reference)
        raw = (args.reference / "reference/observations.jsonl").read_bytes()
        refraw = (args.reference / "reference/report.json").read_bytes()
        recipes = (args.candidate_producer / "recipes.jsonl").read_bytes()
        need(candidate.model.validate(raw,json.loads(refraw),recipes)
             == reference["complete_reference_validation"], "entire independent actual sixteen-case reference")
        rows = [json.loads(line) for line in raw.splitlines()]
        need([row["spec"] for row in rows] == candidate.cases.rows() and len(rows) == 16,
             "complete unfiltered actual successor input set")
        with package(args.parent_producer,("support","cases","model","execution_support","build_binding","gate")) as parent:
            f = parent.gate.framework(args.original_package)
            gate = parent.gate.implementation
            X = parent.execution_support
            setup_inputs,release_singleton,helper_proof = helpers(parent.gate)
            build_path = args.parent_build / "candidate.json"
            binary = args.parent_build / "cold-a/heptatorch"
            build = parent.build_binding.bind_current(build_path,binary)
            original_sources = f.old.original_inventory()
            initial_sources = own.recheck()
            current = None
            if args.mode == "native":
                output.mkdir(parents=True,exist_ok=False)
                report = dict(schema=NATIVE_SCHEMA,status="RUNNING",source_sha256=build["source_sha256"],
                    native_sha256=build["native_sha256"],build=build,reference=reference,
                    original_sources=original_sources,parent_source=parent_source,candidate_source=candidate_source,
                    helper_source=helper_proof,complete_producers=initial_sources,
                    children=[],files={},native_executed=False,full_pytorch_rewrite_complete=False)
                try:
                    for name,body in zip(X.REFERENCE_FILES,(raw,refraw,recipes),strict=True):
                        with (output / name).open("xb") as stream:stream.write(body)
                        report["files"][name] = X.file_record(output/name)
                    counts = collections.Counter()
                    for row in rows:
                        disk = os.statvfs(output)
                        need(disk.f_bavail*disk.f_frsize >= 8<<30, "original remaining-capacity gate")
                        name = "case-"+str(row["spec"]["index"]).zfill(6)
                        current = f.native.CapturedRun(f.wire,f.observe,binary,output/name)
                        report["native_executed"] = True
                        final = execute(gate,f,current,row,setup_inputs,release_singleton)
                        current.finish()
                        census = {str(p.relative_to(output)):X.file_record(p)
                                  for p in sorted((output/name).rglob("*")) if p.is_file()}
                        report["files"].update(census)
                        report["children"].append(dict(name=name,path=name,geometry_index=row["spec"]["index"],
                            frames=len(current.frames),owner_observations=len(current.owners),
                            owner_objects=len(current.owner_objects),exit_code=current.session.poll(),
                            native_sha256=current.session.binary_sha256,rollback_bytes=current.rollback_bytes,
                            readonly_bytes=current.readonly_bytes,
                            files={n:census[name+"/"+n] for n in sorted(f.replay.PRINCIPAL)},final=final))
                        counts.update(final["actual_counts"])
                        current = None
                        print(common.canonical(dict(completed=row["spec"]["index"]+1,
                            name=row["spec"]["name"],actual_counts=final["actual_counts"])),flush=True)
                    summary = totals(report["children"],counts)
                    need(f.replay.E.file_census(output) == set(report["files"]), "entire complete native raw file census")
                    for name,fact in report["files"].items():
                        need(X.file_record(output/name) == fact, "every complete captured physical file unchanged")
                    need(parent.build_binding.bind_current(build_path,binary) == build
                         and candidate.reference_binding.bind(args.reference) == reference,
                         "complete actual source/four cold/fresh private reference before and after")
                    need(construct.validate(args.parent_producer) == parent_source
                         and construct.validate(args.candidate_producer) == candidate_source
                         and own.recheck() == initial_sources and f.old.original_inventory() == original_sources,
                         "all complete original and current producer bytes unchanged")
                    report.update(status=NATIVE_STATUS,**summary,complete_all_raw_capture=True,
                        original_parent_backward_executed=False,successor_numerical_qualification_required_separately=True)
                except BaseException as error:
                    report.update(status="FAIL",error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc())
                    if current is not None:
                        try:
                            code = current.failure()
                            if code is None:
                                os.kill(current.session.pid,signal.SIGKILL)
                                until = time.monotonic()+5
                                while current.session.poll() is None and time.monotonic()<until:time.sleep(.01)
                            report["failed_child_exit_code"] = current.session.poll()
                        except BaseException:
                            report["cleanup_error"] = traceback.format_exc()
                    raise
                finally:
                    common.dump(output/"report.json",report)
                result = report
            else:
                record = args.record.resolve(strict=True)
                need(not output.is_relative_to(record), "pure output cannot modify the complete native record")
                native_identity = common.identity(record/"report.json")
                report = json.loads((record/"report.json").read_bytes())
                need(report["schema"] == NATIVE_SCHEMA and report["status"] == NATIVE_STATUS
                     and report["source_sha256"] == build["source_sha256"]
                     and report["native_sha256"] == build["native_sha256"] and report["build"] == build
                     and report["reference"] == reference and report["original_sources"] == original_sources
                     and report["parent_source"] == parent_source and report["candidate_source"] == candidate_source
                     and report["helper_source"] == helper_proof and report["complete_producers"] == initial_sources,
                     "whole successful current parent boundary record and actual complete authorities")
                E = f.replay.E
                need(E.file_census(record) == set(report["files"])|{"report.json"}, "all actual native files without omission")
                before = {name:X.file_record(record/name) for name in report["files"]}
                need(before == report["files"], "complete physical evidence before pure replay")
                for name,body in zip(X.REFERENCE_FILES,(raw,refraw,recipes),strict=True):
                    need(E.read(record/name) == body, "all copied actual reference bytes unchanged")
                children,counts = [],collections.Counter()
                need(len(report["children"]) == len(rows) == 16, "all actual sixteen child records")
                for row,child in zip(rows,report["children"],strict=True):
                    session = f.replay.ReplaySession(record,child,report["files"],report["native_sha256"])
                    run = f.native.CapturedRun(f.wire,f.observe,None,record/child["path"],session=session,persist=False)
                    final = execute(gate,f,run,row,setup_inputs,release_singleton)
                    run.finish()
                    children.append(session.check_reconstruction(run,final,row["spec"]["index"]))
                    counts.update(final["actual_counts"])
                summary = totals(children,counts)
                need(children == report["children"] and all(report[name] == value for name,value in summary.items()),
                     "all complete actual children, refusals, live bytes and count fields independently reconstructed")
                need({str(Path(name).relative_to(record)) for name in E.FILES} == set(report["files"])
                     and len(E.FILES) == len(report["files"]), "all and only entire actual raw files consumed")
                for name,fact in report["files"].items():
                    E.compare_file_record(E.FILES[str(record/name)],fact)
                    E.read(record/name,fact["sha256"])
                    need(X.file_record(record/name) == before[name], "every complete physical evidence file unchanged")
                need(E.file_census(record) == set(report["files"])|{"report.json"}
                     and common.identity(record/"report.json") == native_identity
                     and parent.build_binding.bind_current(build_path,binary) == build
                     and candidate.reference_binding.bind(args.reference) == reference
                     and construct.validate(args.parent_producer) == parent_source
                     and construct.validate(args.candidate_producer) == candidate_source
                     and own.recheck() == initial_sources and f.old.original_inventory() == original_sources,
                     "complete raw census, original/current sources, four-cold build and reference remain unchanged")
                result = dict(schema=REPLAY_SCHEMA,status=REPLAY_STATUS,native_record=native_identity,
                    source_sha256=build["source_sha256"],native_sha256=build["native_sha256"],
                    files_consumed=len(report["files"]),**summary,
                    every_original_frame_and_full_Owner_CAS_consumed=True,
                    entire_current_build_and_private_reference_rechecked=True,
                    native_or_Torch_executed_by_reader=False,old_runtime_qualification_transferred=False,
                    full_pytorch_rewrite_complete=False)
                output.parent.mkdir(parents=True,exist_ok=True)
                common.dump(output,result)
    print(common.canonical(dict(status=result["status"],actual_counts=result["actual_counts"],
        frames=result["frames"],owner_observations=result["owner_observations"],
        ordered_events=result["ordered_events"],fields=result["fields"])),flush=True)


if __name__ == "__main__":
    main()
