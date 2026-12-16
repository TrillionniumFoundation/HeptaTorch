#!/usr/bin/env python3
"""Actual fixed CPU Torch F32 view, clear, gradient-export and private-graph lifetimes."""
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
SCHEMA = "heptatorch.f32-explicit-factory-modes.lifecycle-reference.v1"
SUCCESS = "PASS_ACTUAL_PINNED_TORCH_F32_EXPLICIT_FACTORY_MODE_LIFECYCLE720_REFERENCE"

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
        "tests/f32_explicit_factory_modes_v1/cases.py",
        "tests/f32_explicit_factory_modes_v1/reference.py",
        "tests/f32_explicit_factory_modes_v1/reference_rows.py",
        "tests/rankn_triangle_autograd_v1/cases.py",
        "tests/rankn_triangle_v1/cases.py",
        "tests/rankn_expand_v1/reference.py",
        "compatibility/pytorch-oracle-lock.json",
        "compatibility/pytorch-official-wheel-members.json",
    )
    return {name: identity(ROOT / name) for name in names}

def tensor_state(value, source):
    result = custody.snapshot(value, 0, source)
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
    geometry = row["view"]
    if row["pattern"] == "triangle_view_triangle":
        graph["pre"] = torch.tril(graph["root"], diagonal=1)
        source = graph["pre"]
    else:
        source = graph["root"]
    if row["pattern"] == "nested_view_triangle":
        graph["view_outer"] = torch.as_strided(source, geometry["shape"],
                                              geometry["strides"], geometry["offset"])
        source = graph["view_outer"]
    graph["view_a"] = torch.as_strided(source, geometry["shape"],
                                      geometry["strides"], geometry["offset"])
    if row["pattern"] == "shared_leaf":
        graph["a"] = torch.tril(graph["view_a"], diagonal=0)
        graph["view_b"] = torch.as_strided(graph["root"], geometry["shape"],
                                          geometry["strides"], geometry["offset"])
        graph["b"] = torch.triu(graph["view_b"], diagonal=1)
        graph["result"] = graph["a"] + graph["b"]
    else:
        graph["result"] = torch.tril(graph["view_a"], diagonal=0)
    need(tuple(graph) == fixtures.graph_names(row), "complete distinct actual graph construction")
    need(len({int(value._cdata) for value in graph.values()}) == len(graph),
         "every declared graph role is a distinct actual Tensor")
    graph["result"].retain_grad()
    return graph


def observe(torch, row):
    import gc
    import weakref
    root, external = custody.make_tensor(torch, row["input"])
    root.requires_grad_(True)
    graph = dict(root=root)
    del root
    seed, seed_external = custody.make_tensor(torch, row["seed"])
    before = tensor_state(graph["root"], graph["root"])
    seed_before = tensor_state(seed, seed)
    item = dict(id=row["id"], recipe=row, recipe_sha256=fixtures.digest(row),
        input_before=before, seed_before=seed_before,
        actual_torch_executed=True, native_executed=False)
    old_public, new_public = [], []
    old_weak = new_weak = None
    phases, backwards = [], []
    current_phase = "construction"
    old_frozen = None

    def state(value):
        return None if value is None else tensor_state(value, value)

    def phase(label):
        root_visible = "root" in graph
        if root_visible:
            root_gradient, root_observer = graph["root"].grad, "public-root-grad"
        elif new_public:
            root_gradient, root_observer = new_public[0], "retained-public-gradient"
        else:
            root_gradient, root_observer = None, "unobservable-without-public-reference"
        result_gradient = graph["result"].grad if "result" in graph else None
        values = dict(label=label, public_forward={name: state(value) for name, value in graph.items()},
            seed=state(seed), gradients=dict(root=state(root_gradient), result=state(result_gradient)),
            root_gradient_observer=root_observer,
            old_public_gradient=state(old_public[0]) if old_public else None,
            new_public_gradient=state(new_public[0]) if new_public else None,
            old_public_references=len(old_public), new_public_references=len(new_public),
            old_public_references_are_same_object=all(value is old_public[0] for value in old_public),
            new_public_references_are_same_object=all(value is new_public[0] for value in new_public),
            old_python_weak_alive=old_weak is not None and old_weak() is not None,
            new_python_weak_alive=new_weak is not None and new_weak() is not None,
            root_public=root_visible, result_public="result" in graph,
            source_external_hex=bytes(external).hex(), seed_external_hex=bytes(seed_external).hex())
        need(values["source_external_hex"] == row["input"]["physical_hex"]
             and values["seed_external_hex"] == row["seed"]["physical_hex"],
             "every actual lifetime phase preserves all original external source and seed bytes")
        need(values["old_public_references_are_same_object"]
             and values["new_public_references_are_same_object"],
             "all three real Python exports refer to the same actual gradient object")
        if old_frozen is not None and old_public:
            need(values["old_public_gradient"] == old_frozen,
                 "cleared gradient retained by the caller never changes during later backwards")
        phases.append(values)
        return values

    def backward(index):
        nonlocal old_weak, new_weak
        graph["result"].backward(seed, retain_graph=row["keeps"][index], create_graph=False)
        if index == 0:
            need(graph["root"].grad is not None, "actual first leaf gradient exists")
            old_public.extend(graph["root"].grad for _ in range(3))
            old_weak = weakref.ref(old_public[0])
        elif index == 3:
            need(graph["root"].grad is not None and old_weak() is not graph["root"].grad,
                 "clear causes a distinct actual leaf gradient while the old public object lives")
            new_public.extend(graph["root"].grad for _ in range(3))
            new_weak = weakref.ref(new_public[0])
        observed = phase(f"backward-{index}")
        backwards.append(dict(index=index, retain_graph=row["keeps"][index], status="success",
            phase=observed["label"], gradients=observed["gradients"],
            root_gradient_observer=observed["root_gradient_observer"],
            public_root_released=index >= 4, public_intermediates_released=index >= 5))

    try:
        build_lifecycle_graph(torch, row, graph)
        initial = {name: state(value) for name, value in graph.items()}
        need(initial["root"] == before and graph["root"].is_leaf
             and graph["root"].requires_grad, "actual original dense leaf is unchanged")
        view_sources = {}
        for name in ("view_outer", "view_a", "view_b"):
            if name not in graph:
                continue
            immediate = "root"
            if name == "view_a" and row["pattern"] == "triangle_view_triangle":
                immediate = "pre"
            elif name == "view_a" and row["pattern"] == "nested_view_triangle":
                immediate = "view_outer"
            ultimate = "pre" if row["pattern"] == "triangle_view_triangle" else "root"
            need(graph[name]._base is graph[ultimate]
                 and graph[name].untyped_storage()._cdata == graph[ultimate].untyped_storage()._cdata
                 and graph[name].requires_grad and not graph[name].is_leaf,
                 "actual differentiable view keeps the exact ultimate base and Storage")
            view_sources[name] = dict(immediate=immediate, ultimate=ultimate)
        phase("constructed")
        for index in range(3):
            current_phase = f"backward-{index}"
            backward(index)
        old_frozen = state(old_public[0])
        current_phase = "cleared-root"
        graph["root"].grad = None
        need(graph["root"].grad is None and old_weak() is old_public[0],
             "actual clear removes the leaf binding and preserves all caller-held old gradient exports")
        phase("cleared-root")
        current_phase = "backward-3"
        backward(3)
        for index in range(3):
            current_phase = f"old-public-release-{index}"
            old_public.pop()
            gc.collect()
            need((old_weak() is not None) == bool(old_public),
                 "old actual gradient lives exactly until its final caller reference is released")
            phase(current_phase)
        current_phase = "root-public-release"
        del graph["root"]
        gc.collect()
        phase(current_phase)
        current_phase = "backward-4"
        backward(4)
        current_phase = "intermediate-public-release"
        names = [name for name in graph if name != "result"]
        if row["lifetime"] == "graph_first":
            names.reverse()
        for name in names:
            del graph[name]
        gc.collect()
        phase(current_phase)
        current_phase = "backward-5"
        backward(5)
        final_new = state(new_public[0])
        order = [("new", index) for index in range(3)]
        order = order + [("graph", 0)] if row["lifetime"] == "public_grad_first" else [("graph", 0)] + order
        for kind, index in order:
            if kind == "new":
                current_phase = f"new-public-release-{index}"
                new_public.pop()
            else:
                current_phase = "graph-public-release"
                graph.clear()
            gc.collect()
            observed = phase(current_phase)
            if new_public:
                need(observed["new_public_gradient"] == final_new,
                     "new gradient data, geometry, identity and Version survive every graph/public release")
        current_phase = "seed-release"
        seed = None
        gc.collect()
        phase(current_phase)
        need(not graph and not old_public and not new_public
             and old_weak() is None and new_weak() is None,
             "all actual caller-held gradient objects reclaimed after graph and exports die")
        need([value["label"] for value in phases] == fixtures.phase_names(row)
             and len(backwards) == 6, "entire actual eighteen-phase six-backward lifecycle")
        item.update(external_input_after_hex=bytes(external).hex(),
            external_seed_after_hex=bytes(seed_external).hex(),
            outcome=dict(status="success", initial_tensors=initial, view_sources=view_sources,
                phases=phases, backward=backwards, successful_backward_calls=6,
                all_eighteen_lifetime_phases_observed=True,
                old_gradient_weak_expired_after_final_public_release=True,
                all_gradient_objects_expired_after_complete_cleanup=True,
                actual_python_reference_counts_not_native_Cpp_refcounts=True,
                native_transaction_rollback_not_executed_by_Torch=True))
    except (RuntimeError, IndexError, ValueError, TypeError, OverflowError, AssertionError) as exc:
        item.update(outcome=dict(status="error", exception_type=type(exc).__name__,
            exception_module=type(exc).__module__, message=str(exc), phase=current_phase,
            completed_phases=phases, backward=backwards))
    return item

def factory_flags(torch):
    flags = dict(deterministic_algorithms=torch.are_deterministic_algorithms_enabled(),
                 fill_uninitialized_memory=torch.utils.deterministic.fill_uninitialized_memory,
                 warn_only=torch.is_deterministic_algorithms_warn_only_enabled())
    need(all(type(value) is bool for value in flags.values()), "all three actual mode values are literal booleans")
    return flags


def observe_with_factory_modes(torch, row, requested):
    need(set(requested) == {"deterministic_algorithms", "fill_uninitialized_memory", "warn_only"}
         and all(type(value) is bool for value in requested.values())
         and requested["warn_only"] is False, "one explicit exact factory-mode pair")
    before = factory_flags(torch)
    try:
        torch.use_deterministic_algorithms(requested["deterministic_algorithms"], warn_only=False)
        torch.utils.deterministic.fill_uninitialized_memory = requested["fill_uninitialized_memory"]
        active_before = factory_flags(torch)
        need(active_before == requested, "actual public setters established both requested flags")
        observed = observe(torch, row)
        active_after = factory_flags(torch)
        need(active_after == requested, "the complete original graph preserved both actual flags")
    finally:
        torch.use_deterministic_algorithms(before["deterministic_algorithms"], warn_only=before["warn_only"])
        torch.utils.deterministic.fill_uninitialized_memory = before["fill_uninitialized_memory"]
        restored = factory_flags(torch)
        need(restored == before, "both actual flags and warn-only state restored after the entire graph")
    observed["factory_mode"] = dict(before=before, requested=requested,
        active_before=active_before, active_after=active_after, restored=restored)
    return observed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--output", type=Path)
    mode.add_argument("--emit-cases", type=Path)
    parser.add_argument("--wheel", type=Path)
    parser.add_argument("--lock", type=Path)
    parser.add_argument("--deterministic-algorithms", type=int, choices=(0, 1))
    parser.add_argument("--fill-uninitialized-memory", type=int, choices=(0, 1))
    args = parser.parse_args()
    rows = fixtures.cases()
    if args.emit_cases is not None:
        args.emit_cases.parent.mkdir(parents=True, exist_ok=True)
        dump(args.emit_cases, rows)
        print(canonical(dict(status="INPUT_RECIPES_ONLY", coverage=fixtures.coverage(rows),
            population_sha256=fixtures.digest(rows), artifact=identity(args.emit_cases), torch_executed=False)))
        return
    need(args.wheel is not None, "actual execution requires the complete original --wheel")
    need(args.deterministic_algorithms is not None and args.fill_uninitialized_memory is not None,
         "actual execution requires both explicit factory-mode arguments")
    requested_mode = dict(deterministic_algorithms=bool(args.deterministic_algorithms),
        fill_uninitialized_memory=bool(args.fill_uninitialized_memory), warn_only=False)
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
        complete_python_support_custody="requires separate unchanged private-environment supervisor",
        requested_factory_mode=requested_mode,
        mode_scope="explicit public flags around every complete original lifecycle graph")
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
        report["factory_mode_initial"] = factory_flags(torch)
        counts = dict(success=0, error=0, backward_success=0, backward_error=0)
        with gzip.open(output / "cases.jsonl.gz", "wt", encoding="utf-8") as stream:
            with torch.enable_grad():
                for row in rows:
                    report["current_case"] = row["id"]
                    report["actual_torch_executed"] = report["torch_executed"] = True
                    observed = observe_with_factory_modes(torch, row, requested_mode)
                    need(observed["factory_mode"]["before"] == report["factory_mode_initial"],
                         "every whole graph begins with the same restored actual flags")
                    stream.write(canonical(observed) + "\n")
                    counts[observed["outcome"]["status"]] += 1
                    for step in observed["outcome"].get("backward", []):
                        counts["backward_" + step["status"]] += 1
                    report["cases"] += 1
                    if report["cases"] % 128 == 0:
                        stream.flush()
                        print(canonical(dict(completed=report["cases"], planned=len(rows))), flush=True)
        report["factory_mode_final"] = factory_flags(torch)
        need(report["factory_mode_final"] == report["factory_mode_initial"],
             "complete720 graphs leave every original actual mode restored")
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
        report.update(status=SUCCESS,counts=counts,immutable_installed_members=12567,
            observations=identity(output / "cases.jsonl.gz"),
            artifacts={name:identity(output / name) for name in
                       ("population.json","installed-before.json","installed-after.json",
                        "maps-before.txt","maps-after.txt")})
        report.pop("current_case",None)
    except BaseException as exc:
        report.update(status="FAIL_ACTUAL_PINNED_TORCH_F32_EXPLICIT_FACTORY_MODE_LIFECYCLE720_REFERENCE",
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
