#!/usr/bin/env python3
"""Actual fixed CPU Torch direct-only96 and eight exact prior-refusal migration graph lifetimes."""
import argparse
import fcntl
import gzip
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
HELPER = ROOT / "tests/rankn_expand_v1/reference.py"
HELPER_SHA = "37946d1ecd281a439c4e7cba8a5ad14beb0af687fb708b9416851ca28417dccd"
SCHEMA = "heptatorch.typed-triangle-direct-layout.lifecycle-reference.v1"
SUCCESS = "PASS_ACTUAL_PINNED_TORCH_TYPED_DIRECT_LAYOUT104_LIFECYCLE_REFERENCE"

def need(ok, message):
    if not ok:
        raise ValueError(message)

def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module

need(hashlib.sha256(HELPER.read_bytes()).hexdigest() == HELPER_SHA,
     "complete unchanged raw-storage and installed-member helper")
custody = load(HELPER, "triangle_independent_storage_custody")
fixtures = load(HERE / "cases.py", "triangle_independent_inputs")
canonical, identity = custody.canonical, custody.file_identity

def dump(path, value):
    with path.open("x") as stream:
        stream.write(canonical(value) + "\n")

def source_identities():
    names = (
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
        "compatibility/pytorch-official-wheel-members.json",
    )
    return {name: identity(ROOT / name) for name in names}

def tensor_state(value, source):
    dtype = 5 if str(value.dtype) == "torch.float16" else 6 if str(value.dtype) == "torch.bfloat16" else None
    need(dtype is not None, "every actual Tensor uses the declared raw16 dtype")
    result = custody.snapshot(value, dtype, source)
    result["identity"] = custody.identity(value, source)
    result["identity"]["is_leaf"] = value.is_leaf
    return result


def graph_state(tensors):
    return {name: tensor_state(value, tensors["root"]) for name, value in tensors.items()}


def grad_state(tensors, seed):
    result = {}
    for name, value in tensors.items():
        gradient = value.grad
        result[name] = None if gradient is None else tensor_state(gradient, seed)
    return result


def build_lifecycle_graph(torch, row, graph):
    need(row["views"] == [] and "compat_view" not in row and not row["user_public_view_created"],
         "the new public graph contains only the actual direct leaf and triangle")
    calls = []
    source = graph["root"]
    for geometry in row["views"]:
        name = geometry["name"]
        graph[name] = torch.as_strided(source, geometry["shape"], geometry["strides"], geometry["offset"])
        source = graph[name]
    for triangle in row["triangles"]:
        function = torch.tril if triangle["action"] == 1 else torch.triu
        need(source is graph["root"], "every new forward directly consumes the original actual leaf")
        source_before = tensor_state(source, source)
        graph[triangle["name"]] = function(source, diagonal=int(triangle["diagonal"]))
        calls.append(dict(operation=function.__name__, diagonal=int(triangle["diagonal"]),
            source_role="root", target_role=triangle["name"], actual_source=source_before,
            actual_output=tensor_state(graph[triangle["name"]], graph[triangle["name"]]),
            source_is_actual_leaf=source.is_leaf and source.grad_fn is None,
            hidden_identity_or_user_view_inserted=False))
        source = graph[triangle["name"]]
    if "compat_triangle" in row:
        triangle = row["compat_triangle"]
        function = torch.tril if triangle["action"] == 1 else torch.triu
        graph[triangle["name"]] = function(graph["compat"], diagonal=int(triangle["diagonal"]))
    need(list(graph) == fixtures.graph_names(row), "every declared actual graph role in its fixed order")
    need(len({int(value._cdata) for value in graph.values()}) == len(graph),
         "each explicit public graph role is a distinct actual Tensor")
    need(row["kind"] != "leaf" or not row["views"],
         "direct public Torch graphs contain no native internal identity bridge")
    return calls

def observe(torch, row):
    import gc
    import weakref
    root, external = custody.make_tensor(torch, row["input"])
    root.requires_grad_(True)
    graph = dict(root=root)
    del root
    made = [custody.make_tensor(torch, recipe) for recipe in (*row["seeds"], row["compat_seed"])]
    seeds, backing = [item[0] for item in made], [item[1] for item in made]
    del made
    before = tensor_state(graph["root"], graph["root"])
    seed_before = [tensor_state(value, value) for value in seeds]
    item = dict(id=row["id"], recipe=row, recipe_sha256=fixtures.digest(row),
        input_before=before, seeds_before=seed_before,
        actual_torch_executed=True, native_executed=False)
    old_public, new_public = [], []
    old_weak = new_weak = None
    phases, backwards = [], []
    current_phase = "construction"
    old_frozen = None
    initial = {}

    def state(value):
        return None if value is None else tensor_state(value, value)

    def phase(label):
        if "root" in graph:
            gradient, observed_by = graph["root"].grad, "public-root-grad"
        elif new_public:
            gradient, observed_by = new_public[0], "retained-public-gradient"
        else:
            gradient, observed_by = None, "unobservable-without-public-reference"
        current_graph = {name: state(value) for name, value in graph.items()}
        need(all(value == initial[name] for name, value in current_graph.items()),
             "every remaining public graph Tensor preserves complete forward bytes, Version and identity")
        values = dict(label=label, public_forward=current_graph,
            seeds=[state(value) for value in seeds], gradient=state(gradient),
            root_gradient_observer=observed_by,
            old_public_gradient=state(old_public[0]) if old_public else None,
            new_public_gradient=state(new_public[0]) if new_public else None,
            old_public_retained=bool(old_public), new_public_retained=bool(new_public),
            old_python_weak_alive=old_weak is not None and old_weak() is not None,
            new_python_weak_alive=new_weak is not None and new_weak() is not None,
            root_public="root" in graph, public_terminal_graphs=[name for name in fixtures.terminal_names(row) if name in graph],
            source_external_hex=bytes(external).hex(),
            seed_external_hex=[bytes(value).hex() for value in backing])
        need(values["source_external_hex"] == row["input"]["physical_hex"]
             and values["seed_external_hex"] == [value["physical_hex"] for value in (*row["seeds"], row["compat_seed"])],
             "all actual external source and seed bytes unchanged at every lifetime phase")
        need(all(value is None or value == seed_before[index] for index, value in enumerate(values["seeds"])),
             "all actual surviving complete seed snapshots unchanged")
        if old_frozen is not None and old_public:
            need(values["old_public_gradient"] == old_frozen,
                 "caller-retained old gradient never changes after clear")
        phases.append(values)
        return values

    def backward(index):
        nonlocal old_weak, new_weak
        target = fixtures.target_name(row, index)
        actual_target, actual_seed = graph[target], seeds[row["seed_indices"][index]]
        need(target == fixtures.result_name(row) and row["backward_targets"][index] == "result"
             and actual_target.grad_fn is not None and row["views"] == [],
             "each actual backward is called on the real public triangular result")
        actual_call = dict(operation="Tensor.backward", actual_target=tensor_state(actual_target, actual_target),
            actual_seed=tensor_state(actual_seed, actual_seed), target_role=target,
            seed_index=row["seed_indices"][index], retain_graph=bool(row["keeps"][index]),
            create_graph=False, direct_only=True, user_public_view_target=False)
        actual_target.backward(actual_seed, retain_graph=bool(row["keeps"][index]), create_graph=False)
        if index == 0:
            need(graph["root"].grad is not None, "first actual root gradient exists")
            old_public.append(graph["root"].grad)
            old_weak = weakref.ref(old_public[0])
        elif index == 4:
            need(graph["root"].grad is not None and graph["root"].grad is not old_public[0],
                 "actual clear causes a distinct root gradient while the old gradient remains held")
            new_public.append(graph["root"].grad)
            new_weak = weakref.ref(new_public[0])
        if "root" in graph:
            need(graph["root"].grad is (old_public[0] if index < 4 else new_public[0]),
                 "every actual accumulation preserves the current gradient object")
        observed = phase(f"backward-{index}")
        backwards.append(dict(index=index, target=target, retain_graph=True, status="success", actual_call=actual_call,
            phase=observed["label"], gradient=observed["gradient"],
            root_gradient_observer=observed["root_gradient_observer"],
            public_root_released=index >= 6, public_intermediates_released=index >= 7))

    try:
        actual_forward_calls = build_lifecycle_graph(torch, row, graph)
        initial = {name: state(value) for name, value in graph.items()}
        need(initial["root"] == before and graph["root"].is_leaf and graph["root"].requires_grad,
             "the entire original actual public leaf is unchanged")
        view_sources = {}
        for name in [value["name"] for value in row["views"]]:
            need(graph[name]._base is graph["root"]
                 and graph[name].untyped_storage()._cdata == graph["root"].untyped_storage()._cdata
                 and graph[name].requires_grad and not graph[name].is_leaf,
                 "each actual explicit identity/legacy/mixed view shares the exact root and Storage")
            index = next((i for i, value in enumerate(row["views"]) if value["name"] == name), None)
            immediate = "root" if index is None or index == 0 else row["views"][index - 1]["name"]
            view_sources[name] = dict(immediate=immediate, ultimate="root")
        phase("constructed")
        for index in range(4):
            current_phase = f"backward-{index}"
            backward(index)
        old_frozen = state(old_public[0])
        current_phase = "cleared-root"
        graph["root"].grad = None
        need(graph["root"].grad is None and old_weak() is old_public[0],
             "actual clear unbinds the leaf and preserves the caller-held old gradient")
        phase(current_phase)
        for index in (4, 5):
            current_phase = f"backward-{index}"
            backward(index)
        current_phase = "old-gradient-release"
        old_public.clear()
        gc.collect()
        need(old_weak() is None, "cleared old gradient expires after its sole public export is dropped")
        phase(current_phase)
        current_phase = "root-public-release"
        del graph["root"]
        gc.collect()
        phase(current_phase)
        current_phase = "backward-6"
        backward(6)
        current_phase = "intermediate-public-release"
        names = [name for name in graph if name not in fixtures.terminal_names(row)]
        if row["reverse_intermediates"]:
            names.reverse()
        for name in names:
            del graph[name]
        gc.collect()
        phase(current_phase)
        current_phase = "backward-7"
        backward(7)
        final_new = state(new_public[0])
        order = ("new", "graph") if row["lifetime"] == "gradient_first" else ("graph", "new")
        for action in order:
            if action == "new":
                current_phase = "new-gradient-release"
                new_public.clear()
            else:
                current_phase = "graph-public-release"
                graph.clear()
            gc.collect()
            observed = phase(current_phase)
            if new_public:
                need(observed["new_public_gradient"] == final_new,
                     "caller-held new gradient preserves all bytes, Version and layout after graph release")
        current_phase = "seeds-release"
        seeds[:] = [None, None, None]
        gc.collect()
        phase(current_phase)
        need(not graph and not old_public and not new_public and old_weak() is None and new_weak() is None,
             "all actual caller gradient objects expire after complete cleanup")
        need([value["label"] for value in phases] == fixtures.phase_names(row)
             and len(backwards) == fixtures.BACKWARDS == 8,
             "the complete actual sixteen-phase eight-backward lifetime")
        item.update(external_input_after_hex=bytes(external).hex(),
            external_seeds_after_hex=[bytes(value).hex() for value in backing],
            outcome=dict(status="success", initial_tensors=initial, view_sources=view_sources,
                actual_forward_calls=actual_forward_calls,
                phases=phases, backward=backwards, successful_backward_calls=8,
                all_sixteen_lifetime_phases_observed=True,
                old_gradient_weak_expired_after_public_release=True,
                all_gradient_objects_expired_after_complete_cleanup=True,
                actual_python_references_not_native_protocol_public_counts=True,
                no_native_identity_added_to_actual_public_graph=True,
                native_transaction_rollback_not_executed_by_Torch=True))
    except (RuntimeError, IndexError, ValueError, TypeError, OverflowError, AssertionError) as exc:
        item.update(outcome=dict(status="error", exception_type=type(exc).__name__,
            exception_module=type(exc).__module__, message=str(exc), phase=current_phase,
            completed_phases=phases, backward=backwards))
    return item

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--output", type=Path)
    mode.add_argument("--emit-cases", type=Path)
    parser.add_argument("--wheel", type=Path)
    parser.add_argument("--lock", type=Path)
    args = parser.parse_args()
    rows = fixtures.cases()
    if args.emit_cases is not None:
        args.emit_cases.parent.mkdir(parents=True, exist_ok=True)
        dump(args.emit_cases, rows)
        print(canonical(dict(status="INPUT_RECIPES_ONLY", coverage=fixtures.coverage(rows),
            population_sha256=fixtures.digest(rows), artifact=identity(args.emit_cases), torch_executed=False)))
        return
    need(args.wheel is not None, "actual execution requires the complete original --wheel")
    need(sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize,
         "use Python -I -B without optimization")
    need(sys.version_info[:2] == (3,12) and platform.python_implementation() == "CPython"
         and sys.platform == "linux" and platform.machine() == "x86_64",
         "fixed Linux x86-64 CPython3.12 reference profile")
    output = args.output.absolute()
    need(output == output.resolve(), "canonical output path")
    output.mkdir(parents=True, exist_ok=False)
    report = dict(schema=SCHEMA, status="RUNNING", actual_torch_executed=False,
        torch_executed=False, native_executed=False, planned_cases=len(rows), cases=0,
        population_sha256=fixtures.digest(rows), coverage=fixtures.coverage(rows),
        whole_pytorch_contract_qualified=False, full_pytorch_rewrite_complete=False,
        custody_scope="complete official wheel and all immutable installed members before/after; actual process maps",
        complete_python_support_custody="requires separate unchanged private-environment supervisor")
    lock, started = None, time.monotonic()
    try:
        if args.lock is not None:
            selected = args.lock.resolve(strict=True)
            lock = selected.open("rb")
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            info = os.fstat(lock.fileno())
            report["lock"] = dict(path=str(selected), device=info.st_dev, inode=info.st_ino,
                operation="LOCK_EX|LOCK_NB", held_before_torch_import=True)
        report["sources_before"] = source_identities()
        report["wheel_before"] = identity(args.wheel)
        need(report["wheel_before"] == custody.WHEEL, "entire original fixed official CPU wheel")
        anchor_path = ROOT / "compatibility/pytorch-official-wheel-members.json"
        need(identity(anchor_path)["sha256"] == custody.ANCHOR, "complete immutable member anchor")
        anchor = json.loads(anchor_path.read_bytes())
        need(anchor["wheel"]["sha256"] == custody.WHEEL["sha256"]
             and len(anchor["members"]) == 13337, "original complete member census")
        dump(output / "population.json", rows)
        for name in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
            os.environ[name] = "1"
        os.environ["ATEN_CPU_CAPABILITY"] = "avx2"
        need("torch" not in sys.modules, "Torch import occurs after input admission")
        import torch
        need(str(torch.__version__) == custody.VERSION and torch.version.git_version == custody.GIT,
             "exact Torch version and source commit")
        need(all(getattr(torch.version,k,None) is None for k in ("cuda","hip","xpu")),
             "CPU-only reference")
        torch.set_num_threads(1)
        torch.set_num_interop_threads(1)
        need(torch.backends.cpu.get_cpu_capability() == "AVX2", "actual AVX2 dispatch")
        before = custody.installed_members(torch, anchor)
        dump(output / "installed-before.json", before)
        library = str(Path(before["root"]) / "torch/lib/libtorch_cpu.so")
        maps_before = Path("/proc/self/maps").read_text()
        need(library in maps_before, "verified libtorch_cpu actually mapped")
        (output / "maps-before.txt").write_text(maps_before)
        report["process"] = dict(pid=os.getpid(), executable=str(Path(sys.executable).resolve()),
            python=identity(sys.executable), python_version=sys.version, argv=sys.orig_argv,
            prefix=sys.prefix, base_prefix=sys.base_prefix, sys_path=list(sys.path),
            torch_version=str(torch.__version__), torch_git=torch.version.git_version,
            cpu_capability=torch.backends.cpu.get_cpu_capability(),
            threads=torch.get_num_threads(), interop_threads=torch.get_num_interop_threads(),
            flags={k:getattr(sys.flags,k) for k in
                   ("isolated","ignore_environment","no_user_site","dont_write_bytecode","optimize")})
        counts = dict(success=0, error=0, backward_success=0, backward_error=0)
        with gzip.open(output / "cases.jsonl.gz", "wt", encoding="utf-8") as stream:
            with torch.enable_grad():
                for row in rows:
                    report["current_case"] = row["id"]
                    report["actual_torch_executed"] = report["torch_executed"] = True
                    observed = observe(torch,row)
                    stream.write(canonical(observed) + "\n")
                    counts[observed["outcome"]["status"]] += 1
                    for step in observed["outcome"].get("backward", []):
                        counts["backward_" + step["status"]] += 1
                    report["cases"] += 1
                    if report["cases"] % 8 == 0:
                        stream.flush()
                        print(canonical(dict(completed=report["cases"], planned=len(rows))), flush=True)
        after = custody.installed_members(torch,anchor)
        dump(output / "installed-after.json",after)
        need(before == after,"complete immutable installation unchanged")
        maps_after = Path("/proc/self/maps").read_text()
        need(library in maps_after,"same verified libtorch_cpu mapped after execution")
        (output / "maps-after.txt").write_text(maps_after)
        report["sources_after"],report["wheel_after"] = source_identities(),identity(args.wheel)
        need(report["sources_before"] == report["sources_after"]
             and report["wheel_before"] == report["wheel_after"],
             "full producer inputs and original wheel unchanged")
        need(report["cases"] == len(rows),"complete planned actual population")
        need(counts == dict(success=fixtures.TOTAL, error=0, backward_success=fixtures.BACKWARDS * fixtures.TOTAL, backward_error=0),
             "every complete declared actual typed trajectory and all832 backwards succeeded")
        report.update(status=SUCCESS,counts=counts,immutable_installed_members=12567,
            observations=identity(output / "cases.jsonl.gz"),
            artifacts={name:identity(output / name) for name in
                       ("population.json","installed-before.json","installed-after.json",
                        "maps-before.txt","maps-after.txt")})
        report.pop("current_case",None)
    except BaseException as exc:
        report.update(status="FAIL_ACTUAL_PINNED_TORCH_TYPED_DIRECT_LAYOUT104_LIFECYCLE_REFERENCE",
            exception_type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc())
        raise
    finally:
        report["elapsed_seconds"] = time.monotonic()-started
        dump(output / "report.json",report)
        if lock is not None:
            lock.close()
    print(canonical({k:report[k] for k in
        ("status","cases","counts","population_sha256","actual_torch_executed","native_executed")}))

if __name__ == "__main__":
    main()
