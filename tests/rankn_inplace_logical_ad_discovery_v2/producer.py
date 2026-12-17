#!/usr/bin/env python3
"""Fresh AD graph observations after logical_not_; previous ephemeral capture was lost."""
import argparse
import contextlib
import fcntl
import gc
import gzip
import hashlib
import json
import os
from pathlib import Path
import platform
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
BASE = HERE / "floating_producer.py"
BASE_SHA = "7f09d0630b586e907c10254ea265cdf75d2e305cdaf64a6265c58741449eda8d"
base_raw = BASE.read_bytes()
if hashlib.sha256(base_raw).hexdigest() != BASE_SHA:
    raise ValueError("complete fixed 226-recipe observation helpers")
base = types.ModuleType("inplace_ad_actual_complete_floating_observer")
base.__file__ = str(BASE)
exec(compile(base_raw, str(BASE), "exec", dont_inherit=True, optimize=0), base.__dict__)
need, identity, snapshot, tensor_identity = base.need, base.identity, base.snapshot, base.tensor_identity

BACKWARD_LABELS = ("before-constant", "before-saved", "after-first-constant",
                   "after-first-saved", "after-second-constant", "after-second-saved",
                   "direct-subject", "direct-subject-accumulate")
OWN = ("producer.py", "floating_producer.py", "resource.py", "previous-resource.py",
       "resource-edits.json", "source-lock.json", "source_preflight.py")


def cases():
    rows = []
    for spec in base.SPECS:
        shift = {0: 23, 4: 52, 5: 10, 6: 7}[spec["dtype"]]
        sign, one = spec["sign"], spec["one"]
        two = one + (1 << shift)
        three = two + (1 << (shift - 1))
        physical = [sign | two, sign | one, sign, 0, one, two, three, sign | three]
        for mode in ("leaf", "nonleaf-neg", "detached-leaf", "leaf-no-grad"):
            for label, shape, strides in (("scalar", [], []), ("vector", [4], [1]),
                                           ("holes", [2, 3], [4, 1])):
                count = 1
                for size in shape:
                    count *= size
                word = lambda value: value.to_bytes(spec["width"], "little")
                rows.append(dict(id=spec["name"] + "-" + mode + "-" + label,
                    dtype=spec["dtype"], width=spec["width"], mode=mode,
                    geometry=label, shape=shape, strides=strides, offset=3,
                    physical_hex=b"".join(word(physical[i % 8]) for i in range(32)).hex(),
                    seed_hex=b"".join(word(one if i % 2 == 0 else sign | two) for i in range(count)).hex()))
    need(len(rows) == len({row["id"] for row in rows}) == 48, "all fresh 48 fixed AD recipes")
    return rows


def properties(value):
    return dict(is_leaf=value.is_leaf, retains_grad=value.retains_grad,
        requires_grad=value.requires_grad,
        grad_fn=None if value.grad_fn is None else type(value.grad_fn).__name__)


def gradient(value):
    result = value.grad
    return None if result is None else dict(snapshot=snapshot(result), identity=tensor_identity(result))


def state(value, alias, leaf, subject, seed):
    result = {}
    for name, tensor in (("value", value), ("alias", alias), ("leaf", leaf),
                         ("subject", subject), ("seed", seed)):
        result[name] = snapshot(tensor)
        result[name + "_identity"] = tensor_identity(tensor)
        result[name + "_properties"] = properties(tensor)
    result["leaf_gradient"], result["subject_gradient"] = gradient(leaf), gradient(subject)
    return result


def physical_identity(path):
    path = Path(path)
    first = path.lstat()
    need(path.is_file() and not path.is_symlink(), "ordinary frozen source " + str(path))
    value = identity(path)
    last = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(first, key) == getattr(last, key) for key in fields), "whole unchanged physical source")
    value.update({key: getattr(last, key) for key in fields})
    return value


def source_paths():
    lock = json.loads((HERE / "source-lock.json").read_bytes())
    need(lock["schema"] == "heptatorch.inplace-logical-ad.fresh-v2.source-lock.v1",
         "new capture has its own immutable source identity")
    result = {HERE / name for name in OWN}
    for path, expected in lock["complete_inputs"].items():
        path = Path(path)
        need(identity(path) == expected, "complete fixed source input " + str(path))
        result.add(path)
    return tuple(sorted(result))


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--oracle-lock", type=Path, required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.dont_write_bytecode and __debug__, "isolated full Python predicates")
    need(sys.version_info[:2] == (3, 12) and platform.machine() == "x86_64", "fixed interpreter and machine")
    frozen = {str(path): physical_identity(path) for path in source_paths()}
    recipes = cases()
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "cases.json").write_text(json.dumps(recipes, sort_keys=True, indent=2) + "\n")
    (args.output / "inputs").mkdir()
    capture_map = {}
    for index, path in enumerate(source_paths()):
        name = f"{index:03}-{path.name}"
        target = args.output / "inputs" / name
        target.write_bytes(path.read_bytes())
        need(identity(target) == {key: frozen[str(path)][key] for key in ("bytes", "sha256")},
             "whole captured source bytes")
        capture_map[str(path)] = "inputs/" + name
    (args.output / "source-freeze.json").write_text(json.dumps(dict(
        physical_sources=frozen, captured_sources=capture_map), sort_keys=True, indent=2) + "\n")
    args.oracle_lock.parent.mkdir(parents=True, exist_ok=True)
    held_lock = args.oracle_lock.open("a+b")
    fcntl.flock(held_lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    for key in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
        os.environ[key] = "1"
    os.environ["ATEN_CPU_CAPABILITY"] = "avx2"
    import torch
    need(torch.__version__ == base.old.TORCH_VERSION and torch.version.git_version == base.old.TORCH_GIT,
         "fixed actual Torch version and entire source commit")
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    dtype_map = {0: torch.float32, 4: torch.float64, 5: torch.float16, 6: torch.bfloat16}
    members = [Path(torch.__file__), Path(torch._C.__file__), Path(torch.__file__).parent / "lib/libtorch_cpu.so"]
    loaded_before = {str(path): physical_identity(path) for path in members}
    (args.output / "maps-before.txt").write_text(Path("/proc/self/maps").read_text())
    rows = []
    counts = dict(logical_not=0, logical_success=0, logical_errors=0, graph_construction=0,
        nonleaf_neg=0, backward=0, backward_success=0, backward_errors=0)
    try:
        with gzip.open(args.output / "observations.jsonl.gz", "wt", encoding="utf-8") as stream:
            for item in recipes:
                backing = bytearray.fromhex(item["physical_hex"])
                storage_tensor = torch.frombuffer(backing, dtype=dtype_map[item["dtype"]])
                leaf = torch.as_strided(storage_tensor, item["shape"], item["strides"], item["offset"]).requires_grad_(True)
                value = leaf
                if item["mode"] == "nonleaf-neg":
                    value = leaf.neg()
                    counts["nonleaf_neg"] += 1
                elif item["mode"] == "detached-leaf":
                    value = leaf.detach()
                alias = value.detach()
                subject = leaf if item["mode"] == "detached-leaf" else value
                if not subject.is_leaf:
                    subject.retain_grad()
                seed_backing = bytearray.fromhex(item["seed_hex"])
                seed = torch.frombuffer(seed_backing, dtype=dtype_map[item["dtype"]]).reshape(item["shape"])
                initial = state(value, alias, leaf, subject, seed)
                graphs, graph_events, mutations = {}, [], []
                for phase, coefficient in (("before", 3), ("after-first", 5), ("after-second", 7)):
                    for operation in ("constant", "saved"):
                        label = phase + "-" + operation
                        before = state(value, alias, leaf, subject, seed)
                        counts["graph_construction"] += 1
                        target = subject * coefficient if operation == "constant" else subject.square()
                        graphs[label] = target
                        graph_events.append(dict(label=label, coefficient=coefficient,
                            operation="multiply-constant" if operation == "constant" else "square",
                            before=before, after=state(value, alias, leaf, subject, seed),
                            target=snapshot(target), target_identity=tensor_identity(target),
                            target_properties=properties(target)))
                        del target
                    if phase != "after-second":
                        before = state(value, alias, leaf, subject, seed)
                        context = torch.no_grad() if item["mode"] == "leaf-no-grad" else contextlib.nullcontext()
                        counts["logical_not"] += 1
                        with context:
                            enabled = torch.is_grad_enabled()
                            try:
                                returned = value.logical_not_()
                            except Exception as error:
                                counts["logical_errors"] += 1
                                event = dict(status="error", error_type=type(error).__name__, message=str(error))
                            else:
                                counts["logical_success"] += 1
                                event = dict(status="success", return_is_self=returned is value,
                                    result=snapshot(returned), result_identity=tensor_identity(returned))
                                del returned
                        event.update(iteration=len(mutations) + 1, before=before,
                            after=state(value, alias, leaf, subject, seed), grad_enabled_during_call=enabled)
                        mutations.append(event)
                backwards = []
                for label in BACKWARD_LABELS:
                    if label != "direct-subject-accumulate":
                        leaf.grad = None
                        if subject is not leaf:
                            subject.grad = None
                    target = subject if label.startswith("direct-subject") else graphs[label]
                    before = state(value, alias, leaf, subject, seed)
                    target_before, target_identity_before = snapshot(target), tensor_identity(target)
                    counts["backward"] += 1
                    try:
                        returned = target.backward(seed, retain_graph=True)
                    except Exception as error:
                        counts["backward_errors"] += 1
                        event = dict(status="error", error_type=type(error).__name__, message=str(error))
                    else:
                        counts["backward_success"] += 1
                        event = dict(status="success", returned_none=returned is None)
                        del returned
                    event.update(label=label, retain_graph=True, before=before,
                        after=state(value, alias, leaf, subject, seed), target_before=target_before,
                        target_after=snapshot(target), target_identity_before=target_identity_before,
                        target_identity_after=tensor_identity(target))
                    backwards.append(event)
                    del target
                final = state(value, alias, leaf, subject, seed)
                before_release, alias_identity = snapshot(alias), tensor_identity(alias)
                del graphs, value, leaf, subject, seed, backing, seed_backing, storage_tensor
                gc.collect()
                after_release = snapshot(alias)
                row = dict(id=item["id"], original_recipe=item, initial=initial,
                    graph_events=graph_events, mutations=mutations, backwards=backwards, final=final,
                    alias_before_parent_release=before_release, alias_after_parent_release=after_release,
                    alias_identity_before_release=alias_identity, alias_identity_after_release=tensor_identity(alias))
                stream.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")
                rows.append(row)
                del alias
        loaded_after = {str(path): physical_identity(path) for path in members}
        sources_after = {str(path): physical_identity(path) for path in source_paths()}
        need(loaded_after == loaded_before and sources_after == frozen,
             "all whole physical Torch files and all frozen source inputs unchanged")
        (args.output / "maps-after.txt").write_text(Path("/proc/self/maps").read_text())
        with gzip.open(args.output / "observations.jsonl.gz", "rt", encoding="utf-8") as stream:
            readback = [json.loads(line) for line in stream]
        need(readback == rows and len(rows) == 48 and counts["logical_not"] == 96
             and counts["graph_construction"] == 288 and counts["nonleaf_neg"] == 12
             and counts["backward"] == 384, "all original rows and calls through complete gzip EOF")
        categories = {}
        for row in rows:
            for event in row["backwards"]:
                key = str(row["original_recipe"]["dtype"]) + ":" + row["original_recipe"]["mode"] + ":" + event["label"]
                record = categories.setdefault(key, dict(success=0, error=0))
                record[event["status"]] += 1
        report = dict(schema="heptatorch.inplace-logical-ad.actual-discovery.fresh-v2",
            status="PASS_COMPLETE_ACTUAL_AD_GRAPH_CAPTURE", cases=len(recipes), observation_rows=len(rows),
            counts=counts, categories=categories, torch_version=str(torch.__version__),
            torch_git=torch.version.git_version, cpu_capability=torch.backends.cpu.get_cpu_capability(),
            python=sys.version, interpreter=sys.executable, loaded_members_before=loaded_before,
            loaded_members_after=loaded_after, physical_sources_before=frozen, physical_sources_after=sources_after,
            captured_sources=capture_map, outputs={str(path.relative_to(args.output)): identity(path)
                for path in sorted(args.output.rglob("*")) if path.is_file()},
            original_floating_observer=identity(BASE), original_scalar_observer=identity(base.ORIGINAL),
            previous_ephemeral_capture_status="RAW_LOST_AFTER_EXECUTION; NOT_RESTORED",
            prior_numeric_qualification_transferred=False, fresh_execution=True,
            native_executed=False, production_modified=False, pure_model_executed=False,
            full_pytorch_rewrite_complete=False)
        (args.output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
        print(json.dumps({key: report[key] for key in ("status", "cases", "observation_rows", "counts")}, sort_keys=True))
    except BaseException:
        (args.output / "failure.json").write_text(json.dumps(dict(captured_rows=len(rows),
            counts=counts, traceback=traceback.format_exc()), sort_keys=True, indent=2) + "\n")
        raise


if __name__ == "__main__":
    main()
