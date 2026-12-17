#!/usr/bin/env python3
"""Run 48 typed clone-chain lifecycle cases against genuine HIA and fresh Torch.

Preserve the original complete 84-word descriptor, Storage, Version, Hold and
edge-census predicates. Compare numerical bits and gradient Version counters.
Owner bytes are checked in memory, retaining the complete current Owner on failure.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import struct
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASIS_SHA = "73e6d04b63ba58260a87d5983ba7b6ebfa0c7c2fdfcedb291d17455e9d10acc3"
DERIVED_SHA = "cc90699260f46981a46dc18bd674b936d23d66aa4f8b1faf50feaf8943bc353e"
PROOF_SHA = "d8ac6eee0679343604f70b7fe9264e1e44fc10ba3c03371681abe70afb0d3e5e"


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def save(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n")


def load(path, name):
    raw = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    need(path.read_bytes() == raw, "entire imported producer unchanged")
    return module


def owner_module(source, output):
    basis = (source / "basis-complete-chain-owner.py").read_bytes()
    proof_raw = (source / "owner-derivation.json").read_bytes()
    proof = json.loads(proof_raw)
    need(pin(basis) == {"bytes": 21147, "sha256": BASIS_SHA}
         and pin(proof_raw)["sha256"] == PROOF_SHA
         and proof["original"] == pin(basis), "complete original typed Owner derivation")
    text = basis.decode()
    for edit in proof["edits"]:
        need(text.count(edit["before"]) == edit["count"] and edit["after"] not in text,
             "every original complete typed Owner source edit")
        text = text.replace(edit["before"], edit["after"])
    need(pin(text.encode()) == proof["derived"]
         == {"bytes": 21214, "sha256": DERIVED_SHA}, "entire original typed Owner source")
    inverse = text
    for edit in reversed(proof["edits"]):
        need(inverse.count(edit["after"]) == edit["count"], "every typed Owner inverse site")
        inverse = inverse.replace(edit["after"], edit["before"])
    need(inverse.encode() == basis, "every original descriptor/Owner/census predicate recovered")
    generated = output / "source/tests/typed_clone_retained_lifecycle_v1/derived-owner.py"
    generated.parent.mkdir(parents=True)
    generated.write_text(text)
    (generated.parent / "basis-complete-chain-owner.py").write_bytes(basis)
    (generated.parent / "owner-derivation.json").write_bytes(proof_raw)
    for relative in ("tests/rankn_views/observer.py", "tests/rankn_tensor/observer.py"):
        target = output / "source" / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / relative, target)
        need(target.read_bytes() == (ROOT / relative).read_bytes(), "complete original Owner dependency")
    result = types.ModuleType("retained48_complete_original_typed_owner")
    result.__file__ = str(generated)
    exec(compile(text, str(generated), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


def create(wire, case, raw_hex):
    shape = case["shape"]
    strides = [0] * len(shape)
    extent = 1
    for index in range(len(shape) - 1, -1, -1):
        strides[index] = extent
        extent *= shape[index]
    geometry = struct.pack("<" + "Q" * (4 + 2 * len(shape)),
                           case["dtype"], len(shape), 0, extent, *shape, *strides)
    raw = bytes.fromhex(raw_hex)
    need(len(raw) == extent * 2, "complete typed physical input bytes")
    return (147, 1, 1, wire.Payload(geometry), len(geometry), wire.Payload(raw), len(raw), 0)


def command(action, token, arg4=0, arg5=0):
    return (60020, 1, action, token, arg4, arg5, 0, 0)


def retained(action, token):
    return (60025, 1, action, token, 0, 0, 0, 0)


class Runner:
    def __init__(self, binary, output, wire, owner):
        self.output, self.wire, self.owner_decoder = output, wire, owner
        output.mkdir(parents=True, exist_ok=False)
        self.session = wire.Session(binary, directory=output / "transport")
        self.stream = (output / "observations.jsonl").open("x")
        self.frames = self.owners = self.owner_bytes = 0
        self.latest = b""
        self.call([], "initialize")

    def call(self, commands, label, status=0):
        before = self.session.owner() if status else None
        raw = self.session.exchange(self.wire.packet(commands))
        actual, replies = self.wire.parse(raw)
        self.frames += 1
        need(actual == status, (label, "exact transaction status", actual, status))
        if status:
            need(replies == [] and before == self.session.owner(),
                 (label, "complete committed Owner and pointer rollback"))
        else:
            need(len(replies) == len(commands)
                 and [row["opcode"] for row in replies] == [row[0] for row in commands],
                 (label, "entire ordered response population"))
        return replies

    def observe(self, owned, public, label):
        current = self.session.owner()
        self.latest = current["bytes"]
        memory = self.owner_decoder.Memory(self.latest)
        tensors = memory.population(list(dict.fromkeys(owned)), list(dict.fromkeys(public)),
                                    include_gradients=True)
        self.owners += 1
        self.owner_bytes += len(self.latest)
        self.stream.write(json.dumps({"label": label, "frame": self.frames, "owner": pin(self.latest),
                                     "complete_tensors": len(tensors)}, sort_keys=True) + "\n")
        self.stream.flush()
        return memory, tensors

    def finish(self):
        self.session.finish()
        self.stream.close()


def tensor_value(memory, token, expected, label):
    row = memory.tensor(token, require_public=False)
    need({"hex": row["logical_hex"], "version": row["version"]} == expected,
         (label, "all actual typed gradient bits and Version", row["logical_hex"], row["version"], expected))
    return row


def gradients(memory, leaf, clones, expected, label):
    result = {}
    for token, wanted in [(leaf, expected["leaf"]), *zip(clones, expected["clones"])]:
        row = memory.tensor(token, require_public=False)
        node = row["bound_gradient_node"]
        need(bool(node) == (wanted is not None), (label, "complete gradient binding presence", token))
        if node:
            gradient_token = memory.node(node)[24]
            result[token] = tensor_value(memory, gradient_token, wanted, label)
        else:
            result[token] = None
    return result


def run_case(binary, output, wire, owner, actual):
    case = actual["case"]
    run = Runner(binary, output, wire, owner)
    published = []
    leaf = old_clone = old_leaf = None
    try:
        leaf = run.call([create(wire, case, actual["leaf"]),
                         (202, 1, 1, wire.reference(1))], "leaf")[0]["value"]
        seeds = [row["value"] for row in run.call(
            [create(wire, case, raw) for raw in actual["seeds"]], "seeds")]
        owned, public, clones = [leaf, *seeds], [leaf, *seeds], []
        run.observe(owned, public, "initial")
        for index in range(case["depth"]):
            copied = run.call([command(1, clones[-1] if clones else leaf, case["mode"])],
                              "clone-" + str(index))[0]["value"]
            clones.append(copied)
            owned.append(copied)
            public.append(copied)
            run.call([retained(8, copied)], "retain-" + str(index))
            memory, unused = run.observe(owned, public, "retained-" + str(index))
            need(memory.tensor(copied)["retains_grad"] is True
                 and memory.tensor(copied)["logical_hex"] == actual["leaf"],
                 "typed clone copies every original input bit and retains its actual gradient")
        if case["hide_ancestors"]:
            ancestors = [leaf, *clones[:-1]]
            run.call([command(7, token) for token in ancestors], "release-public-ancestors")
            public = [token for token in public if token not in ancestors]
            run.observe(owned, public, "all-private-ancestors-censused")
            run.call([command(3, leaf)], "private-leaf-public-get-refusal", status=1)
        previous = None
        for index, seed in enumerate(seeds):
            run.call([command(2, clones[-1], seed, int(index != 1))], "backward-" + str(index))
            memory, unused = run.observe([*owned, *published], [*public, *published],
                                         "after-backward-" + str(index))
            current = gradients(memory, leaf, clones, actual["steps"][index], "backward-" + str(index))
            for token in clones:
                if previous is not None and previous[token] is not None:
                    need(current[token]["storage"] != previous[token]["storage"]
                         and current[token]["token"] != previous[token]["token"],
                         "each retained nonleaf accumulation allocates genuinely fresh gradient owners")
            if previous is not None and previous[leaf] is not None:
                need(current[leaf]["storage"] == previous[leaf]["storage"]
                     and current[leaf]["token"] == previous[leaf]["token"],
                     "existing leaf gradient accumulates once in its original owners")
            if index == 0:
                old_clone = run.call([retained(3, clones[-1])], "publish-old-retained-gradient")[0]["value"]
                published.append(old_clone)
                if not case["hide_ancestors"]:
                    old_leaf = run.call([command(3, leaf)], "publish-old-leaf-gradient")[0]["value"]
                    published.append(old_leaf)
                memory, unused = run.observe([*owned, *published], [*public, *published], "published-first-gradients")
                # Public promotion changes a Tensor capability generation. Sample
                # the same descriptor/Storage/Version after that intentional API
                # action, then demand stable identity across the next backward.
                current = gradients(memory, leaf, clones, actual["steps"][index], "published-first-gradients")
            if index == 1:
                tensor_value(memory, old_clone, actual["old_clone_after_second"], "published-retained-remains-old")
                if old_leaf is not None:
                    tensor_value(memory, old_leaf, actual["old_leaf_after_second"], "published-leaf-accumulated")
                run.call([retained(4, clones[-1])], "clear-deepest-retained-gradient")
                if not case["hide_ancestors"]:
                    run.call([command(4, leaf)], "clear-public-leaf-gradient")
                memory, unused = run.observe([*owned, *published], [*public, *published], "after-clear")
                current = gradients(memory, leaf, clones, actual["after_clear"], "after-clear")
            previous = current
        memory, unused = run.observe([*owned, *published], [*public, *published], "final-gradient-state")
        tensor_value(memory, old_clone, actual["old_clone_final"], "old-public-retained-preserved")
        if old_leaf is not None:
            tensor_value(memory, old_leaf, actual["old_leaf_final"], "old-public-cleared-leaf-preserved")
        for token, raw in zip(seeds, actual["seeds"]):
            need(memory.tensor(token)["logical_hex"] == raw and memory.tensor(token)["version"] == 0,
                 "all original seed values and Version counters remain unchanged")
        latest = run.call([retained(3, clones[-1])], "publish-latest-retained-gradient")[0]["value"]
        need(latest not in published, "fresh retained gradient has a distinct public capability")
        published.append(latest)
        run.observe([*owned, *published], [*public, *published], "published-final-retained-gradient")
        if case["hide_ancestors"]:
            run.call([command(7, clones[-1])], "drop-last-public-graph-node")
            owned, public = list(seeds), list(seeds)
        else:
            run.call([command(7, token) for token in reversed(clones)], "drop-all-public-clones")
            owned, public = [leaf, *seeds], [leaf, *seeds]
            run.observe([*owned, *published], [*public, *published], "leaf-and-public-gradients-survive")
            run.call([command(4, leaf), command(7, leaf)], "clear-and-drop-leaf")
            owned, public = list(seeds), list(seeds)
        memory, unused = run.observe([*owned, *published], [*public, *published], "entire-graph-reclaimed")
        tensor_value(memory, latest, actual["steps"][-1]["clones"][-1], "latest-gradient-survives-graph")
        tensor_value(memory, old_clone, actual["old_clone_final"], "old-retained-survives-graph")
        if old_leaf is not None:
            tensor_value(memory, old_leaf, actual["old_leaf_final"], "old-leaf-survives-graph")
        run.call([(147, 1, 5, token, 0, 0, 0, 0) for token in [*seeds, *published]],
                 "drop-seeds-and-public-gradients")
        run.observe([], [], "all-owners-reclaimed")
        run.call([command(5, clones[-1])], "stale-final-clone", status=1)
        run.observe([], [], "stale-refusal-preserves-empty-owner")
        run.finish()
        return dict(id=case["id"], status="PASS", depth=case["depth"], hide_ancestors=case["hide_ancestors"],
                    frames=run.frames, owners=run.owners, checked_owner_bytes=run.owner_bytes,
                    clone_calls=case["depth"], retain_grad_calls=case["depth"], backward_calls=3,
                    all_owners_reclaimed=True, complete_original_owner_predicates=True)
    except BaseException:
        try:
            current = run.session.owner()
            (output / "failure-complete-owner.bin").write_bytes(current["bytes"])
        except BaseException:
            (output / "failure-last-observed-owner.bin").write_bytes(run.latest)
        save(output / "failure.json", {"case": case, "traceback": traceback.format_exc(),
                                      "frames": run.frames, "owners": run.owners})
        try:
            run.finish()
        except BaseException:
            pass
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("binary", "reference", "owner-source", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B with original assertions enabled")
    args.output.mkdir(parents=True, exist_ok=False)
    reference_raw = (args.reference / "report.json").read_bytes()
    report = json.loads(reference_raw)
    source = load(HERE / "reference.py", "typed_retained48_exact_cases")
    need(report["status"] == "PASS_FRESH_PINNED_TORCH_TYPED_RETAINED48"
         and report["actual_Torch_executed"] is True and report["cases"] == 48
         and report["backward_calls"] == 144
         and [row["case"] for row in report["observations"]] == source.cases(),
         "whole predeclared actual fresh48 reference population")
    need(report["source_sha256"] == pin((HERE / "reference.py").read_bytes())["sha256"]
         and report["torch_version"] == "2.15.0+cpu"
         and report["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and report["cpu_capability"] == "AVX2" and report["threads"] == report["interop_threads"] == 1
         and report["loaded_members_before"] == report["loaded_members_after"],
         "whole fixed actual Torch execution and unchanged complete loaded members")
    fixed = load(ROOT / "tests/rankn_float_unary_v1/reference_identity.py", "typed_retained48_oracle_pins")
    need(set(report["loaded_members_before"]) == set(fixed.MEMBERS), "all fixed original loaded members")
    for name, (size, digest) in fixed.MEMBERS.items():
        actual = report["loaded_members_before"][name]
        need((actual["bytes"], actual["sha256"]) == (size, digest), "whole fixed loaded member identity")
    wire = load(ROOT / "tests/differentiable_view_native_review/protocol.py", "typed_retained48_original_protocol")
    owner = owner_module(args.owner_source, args.output)
    binary_before = pin(args.binary.read_bytes())
    results = []
    try:
        for actual in report["observations"]:
            result = run_case(args.binary.resolve(), args.output / actual["case"]["id"], wire, owner, actual)
            results.append(result)
            save(args.output / "completed-cases.json", results)
        need(pin(args.binary.read_bytes()) == binary_before
             and (args.reference / "report.json").read_bytes() == reference_raw,
             "entire actual native executable and actual reference unchanged")
        result = dict(status="PASS_FRESH_TYPED_RETAINED48_COMPLETE_OWNER_LIFECYCLE",
            cases=len(results), clone_calls=sum(row["clone_calls"] for row in results),
            retain_grad_calls=sum(row["retain_grad_calls"] for row in results),
            backward_calls=sum(row["backward_calls"] for row in results),
            frames=sum(row["frames"] for row in results), owner_observations=sum(row["owners"] for row in results),
            checked_owner_bytes=sum(row["checked_owner_bytes"] for row in results),
            native=binary_before, reference=pin(reference_raw), original_owner=DERIVED_SHA,
            actual_native_executed=True, actual_Torch_reference=True,
            complete_original_descriptor_storage_version_hold_and_edge_predicates=True,
            native_public_ancestor_release_cases=24, published_old_gradients_preserved=True,
            all_owners_reclaimed=True, original_desktop48_capture_claimed=False,
            full_pytorch_rewrite_complete=False, results=results)
        need(result["cases"] == 48 and result["backward_calls"] == 144
             and result["clone_calls"] == result["retain_grad_calls"] == 96, "entire new fixed native population")
        save(args.output / "report.json", result)
        print(json.dumps({key: result[key] for key in ("status", "cases", "clone_calls", "backward_calls",
                                                      "frames", "owner_observations", "native")}), flush=True)
    except BaseException:
        save(args.output / "failure.json", {"status": "FAIL_TYPED_RETAINED48_LIFECYCLE",
            "traceback": traceback.format_exc(), "native": binary_before, "reference": pin(reference_raw),
            "completed_cases": results})
        raise


if __name__ == "__main__":
    main()

