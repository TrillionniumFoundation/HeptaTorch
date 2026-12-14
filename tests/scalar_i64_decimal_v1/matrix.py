#!/usr/bin/env python3
"""Independent integer oracle, complete fill43 regression, original42, and raw replay."""
import argparse
import hashlib
import inspect
import json
from pathlib import Path
import random
import re
import struct
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE_SHA = "46e8c8a0ae3169ee181ce7ee6c26c910e11e1f8f91af94076efa47c80b76c360"
NATIVE_SHA = "36fa20d5b1f1a3bc883bfebee66c4b2b887c8804cfa03fcf81cc3b968e38ce43"
ADAPTER = ROOT / "tests/rankn_clone_fill_v1/adapter.py"


def sha(raw): return hashlib.sha256(raw).hexdigest()


def load(path, name):
    result = types.ModuleType(name);result.__file__ = str(path)
    exec(compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


a = load(ADAPTER, "scalar_original_fill_adapter")
q = a.q


def ident(path):
    raw = q.read(path)
    return dict(bytes=len(raw), sha256=sha(raw))


def bind(report_path, binary):
    directory = report_path.parent
    report = q.document(q.read(report_path))
    q.need(report["status"] == "PASS_NATIVE_BUILD_ONLY" and report["functions"] == 1893
           and report["units_planned"] == 35 and report["source_sha256"] == SOURCE_SHA
           and report["native_sha256"] == NATIVE_SHA and report["objects_reused"] is False
           and report["all_inputs_unchanged"] is True, "complete separate scalar1893 build")
    q.need(sha(q.read(binary)) == NATIVE_SHA and len(q.read(binary)) == report["native_bytes"], "entire actual ELF")
    for path, entry in report["inputs"].items():
        q.need(ident(Path(path)) == entry, "every whole original build input")
    source = q.read(directory / "runtime.hepta", SOURCE_SHA)
    composer = load(ROOT / "tools/current_runtime/scalar_i64_decimal_v1/compose.py", "scalar_whole_composer")
    admission = q.document(q.read(directory.parent / "composed/source-admission.json"))
    parents = [Path(p) for p, e in admission["inputs"].items() if e["sha256"] == composer.PARENT_SHA]
    q.need(len(parents) == 1, "one complete frozen1888 parent")
    rebuilt, proof = composer.compose(parents[0])
    q.need(rebuilt == source and proof == admission, "complete recomposition and inverse, no inherited native acceptance")
    manifest = q.read(directory / "manifest.json")
    q.need(sha(manifest) == report["manifest_sha256"], "whole manifest")
    objects = []
    q.need(len(report["processes"]) == 36 and len(report["units"]) == 35, "all35 actual compile jobs and linker")
    for unit, process in zip(report["units"], report["processes"][:-1]):
        name = unit["name"];body = q.read(directory / (name + ".hepta"));obj = q.read(directory / (name + ".o"))
        q.need(sha(body) == unit["source_sha256"] == process["input_sha256"]
               and sha(obj) == unit["object_sha256"] == process["stdout_sha256"]
               and len(body) == process["input_bytes"] and len(obj) == unit["object_bytes"] == process["stdout_bytes"],
               "whole compiled source and object bytes")
        q.need(q.read(directory / (name + ".stderr")) == b"", "complete empty compiler stderr")
        objects.append(obj)
    for process in report["processes"]:
        q.need(process["started"] and process["exit_code"] == 0 and process["stdout_EOF"]
               and process["stderr_EOF"] and process["stderr_bytes"] == 0 and not process.get("timed_out", False),
               "actual clean native compiler/linker child")
    request = b"HIACGS01" + struct.pack("<3Q", len(objects), 4, 0) + b"step"
    request += b"".join(struct.pack("<Q", len(obj)) + obj for obj in objects)
    link = report["processes"][-1]
    q.need(q.read(directory / "link.request.bin") == request and sha(request) == link["input_sha256"]
           and link["stdout_sha256"] == NATIVE_SHA and q.read(directory / "link.stderr") == b"",
           "complete actual linker request and output")
    return dict(source_sha256=SOURCE_SHA, native_sha256=NATIVE_SHA, native_bytes=report["native_bytes"],
        functions=1893, units=35, report=ident(report_path), complete1888_inverse=True,
        complete_build_inputs=report["inputs"], parent_native_acceptance_inherited=False)


def corpus():
    values = set(range(-4096, 4097))
    for exponent in range(64):
        for sign in (-1, 1):
            for delta in range(-4, 5): values.add(sign * (1 << exponent) + delta)
    rng = random.Random(2031893)
    values.update(rng.randrange(-(1 << 63), 1 << 63) for _ in range(4096))
    valid = sorted(x for x in values if -(1 << 63) <= x < (1 << 63))
    invalid = {b"", b"-", b"+", b"-0", b"00", b"01", b"-01", b"+1", b" 1", b"1 ",
               b"1_0", b"1.0", b"0x10", b"1\x00", b"\x001", b"\n1", b"1\n", b"9" * 4096,
               "１２".encode(), "−1".encode()}
    for byte in range(256):
        if byte not in range(48, 58):
            invalid.add(b"1" + bytes([byte]) + b"2")
    for x in ((1 << 63), -(1 << 63) - 1, (1 << 64) - 1, -(1 << 64), 1 << 128, -(1 << 128)):
        invalid.add(str(x).encode())
    return valid, sorted(invalid)


def parse_checks(run):
    valid, invalid = corpus();calls = 0
    for start in range(0, len(valid), 128):
        batch = valid[start:start + 128]
        inputs = [str(value).encode("ascii") for value in batch]
        before = run.owner(f"parse-{start}/before")
        commands = [(203, 1, 1, 0, run.wire.Payload(raw), len(raw), 0, 0) for raw in inputs]
        actual = run.call(commands, label=f"parse-{start}")
        after = run.owner(f"parse-{start}/after")
        q.need(before["bytes"] == after["bytes"] and before["length"] == after["length"]
               and before["live"] == after["live"], "all parse operations preserve every Owner byte")
        q.need([r["value"] for r in actual] == [value & ((1 << 64) - 1) for value in batch]
               and all(r["payload"] == b"" for r in actual), "independent arbitrary-precision integer oracle")
        calls += len(inputs)
    for index, raw in enumerate(invalid):
        run.call([(203, 1, 1, 0, run.wire.Payload(raw), len(raw), 0, 0)], label=f"invalid-{index}", error=7)
    one = lambda: run.wire.Payload(b"1")
    formats = [(203, 2, 1, 0, one(), 1, 0, 0), (203, 1, 0, 0, one(), 1, 0, 0),
               (203, 1, 3, 0, one(), 1, 0, 0), (203, 1, 1, 1, one(), 1, 0, 0),
               (203, 1, 1, 0, one(), 1, 1, 0), (203, 1, 1, 0, one(), 1, 0, 1),
               (203, 1, 1, 0, 0, 1, 0, 0), (203, 1, 1, 0, 95, 1, 0, 0),
               (203, 1, 1, 0, 96, 1, 0, 0), (203, 1, 1, 0, (1 << 64) - 1, 1, 0, 0),
               (203, 1, 1, 0, one(), (1 << 64) - 1, 0, 0), (203, 1, 1, 0, one(), 2, 0, 0)]
    for index, command in enumerate(formats):
        run.call([command], label=f"format-{index}", error=7)
    integer = dict(dtype=2,shape=[],strides=[],offset=0,storage_elements=1,physical_hex=struct.pack("<q",17).hex())
    handle = run.call([a.s.create(run.wire,integer)],label="atomic/create-integer")[0]["value"]
    run.call([(203,1,2,handle,run.wire.Payload(b"42"),2,0,0),
              (203,1,1,0,run.wire.Payload(b"9223372036854775808"),19,0,0)],
             label="atomic/fill-then-overflow",error=7)
    observed = run.observer.Memory(run.owner("atomic/after-refusal")["bytes"])
    observed.population([handle],[handle])
    q.need(observed.tensor(handle)["physical_hex"] == integer["physical_hex"]
           and observed.tensor(handle)["version"] == 0, "late overflow rolls back earlier fill and Version")
    run.call([(147,1,5,handle)],label="atomic/release-integer")
    run.call([(203,1,2,handle,run.wire.Payload(b"7"),1,0,0)],label="atomic/stale-handle",error=1)
    floating = dict(dtype=0,shape=[],strides=[],offset=0,storage_elements=1,physical_hex=struct.pack("<f",1.5).hex())
    handle = run.call([a.s.create(run.wire,floating)],label="dtype/create-float")[0]["value"]
    run.call([(203,1,2,handle,run.wire.Payload(b"7"),1,0,0)],label="dtype/refuse-float",error=7)
    run.call([(147,1,5,handle)],label="dtype/release-float")
    run.observer.Memory(run.owner("controls/reclaimed")["bytes"]).population([],[])
    return dict(valid_integer_calls=calls, invalid_integer_refusals=len(invalid), format_refusals=len(formats),
                late_overflow_transaction_rollback=1,stale_handle_refusal=1,dtype_refusal=1,
                all_control_owners_reclaimed=True,all_valid_owner_bytes_unchanged=True,
                all_refusals_complete_rollback=True)


class DecimalFillRun:
    """Transport original int64 integer inputs as original decimal text, never output words."""
    def __init__(self, run, row):
        self.run, self.row, self.decimal_calls = run, row, 0

    def __getattr__(self, name): return getattr(self.run, name)

    def call(self, commands, *, label, error=0):
        if len(commands) == 1 and commands[0][0] == 201 and self.row["spec"]["input"]["dtype"] == 2:
            match = re.search(r"/step-(\d+)/fill$", label)
            q.need(match is not None, "one declared original scalar input")
            step = self.row["fill_steps"][int(match[1])]
            if step["spec"]["scalar"]["kind"] == "int":
                old = commands[0]
                q.need(old[1:3] == (1, 1) and old[5] == int(step["spec"]["no_grad"])
                       and self.row["spec"]["autograd"] == "none", "unchanged original noAD int64 input")
                raw = step["spec"]["scalar"]["text"].encode("ascii")
                commands = [(203, 1, 2, old[3], self.wire.Payload(raw), len(raw), 0, 0)]
                self.decimal_calls += 1
        return self.run.call(commands, label=label, error=error)


def original42():
    """Five exact local changes; retain the entire original observation/lifetime function."""
    before = inspect.getsource(a.execute)
    changes = [
        ('q.need(number not in HOLDS,"held original records cannot enter native qualification")',
         'q.need(number == 42,"only the complete original scalar overflow record")'),
        ('word=scalar_word(recipe["dtype"],step["spec"]["scalar"])\n        words.append(dict(index=index,word=word,encoded_hex=word.to_bytes(8,"little")[:recipe["element_width"]].hex(),\n                          source="independent encoding of original scalar input"))',
         'q.need(recipe["dtype"] == 2 and step["spec"]["scalar"] == {"kind":"int","text":"9223372036854775808"}, "exact original positive overflow scalar")\n        word=0\n        words.append(dict(index=index,decimal_text=step["spec"]["scalar"]["text"], runtime_input="original decimal bytes", expected_status=7))'),
        ('q.need(strict and not step["spec"]["no_grad"] and step["error_type"]=="RuntimeError"\n                   and number in (32,34),"the two exact strict-leaf reference refusals")\n            error=5;refusals+=1',
         'q.need(not strict and step["error_type"] == "RuntimeError" and number == 42,"exact original int64 scalar overflow refusal")\n            error=7;refusals+=1'),
        ('replies=run.call([(201,1,1,root,word,int(step["spec"]["no_grad"]),0,0)],',
         'raw_scalar=step["spec"]["scalar"]["text"].encode("ascii")\n        replies=run.call([(203,1,2,root,run.wire.Payload(raw_scalar),len(raw_scalar),0,0)],'),
        ('strict_leaf_refusals=refusals,', 'strict_leaf_refusals=0,scalar_overflow_refusals=refusals,'),
    ]
    after = before
    for old, new in changes:
        q.need(after.count(old) == 1, "one explicit original42 admission span")
        after = after.replace(old, new, 1)
    inverse = after
    for old, new in reversed(changes): inverse = inverse.replace(new, old, 1)
    q.need(inverse == before, "entire original42 predicate source inverse")
    globals_ = dict(a.__dict__)
    exec(compile(after, "<explicit-original42-decimal-admission>", "exec"), globals_)
    return globals_["execute"], dict(before_sha256=sha(before.encode()), after_sha256=sha(after.encode()),
        before=before, after=after, changes=changes, complete_inverse=True,
        whole_original17field_alias_version_control_release_predicates_preserved=True)


def main():
    q.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode, "isolated complete gate")
    parser = argparse.ArgumentParser()
    for name in ("binary", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args();output = args.output.resolve();output.mkdir(parents=True, exist_ok=False)
    bound = bind(args.build_report, args.binary)
    reference, rows = a.reference.verify(args.reference)
    wire, cas_module, observer, replay = a.environment()
    replay_module = load(ROOT / "tests/rankn_clone_fill_v1/native.py", "scalar_unchanged_replay_wrapper")
    special, derivation = original42();q.save(output / "original42-admission.json", derivation)
    source_paths = set(a.source_paths()) | {Path(__file__).resolve()}
    source_paths |= set((ROOT / "tools/current_runtime/scalar_i64_decimal_v1").rglob("*.hepta"))
    source_paths |= set((ROOT / "tools/current_runtime/scalar_i64_decimal_v1").glob("*.py"))
    source_paths.add(ROOT / "tests/rankn_clone_fill_v1/native.py")
    source_files = {}
    for path in sorted(source_paths):
        raw = q.read(path);rel = str(path.relative_to(ROOT));source_files[rel] = ident(path)
        dest = output / "producer" / rel;dest.parent.mkdir(parents=True, exist_ok=True);dest.write_bytes(raw)
    q.save(output / "inputs.json", dict(build=bound, sources=source_files, reference=str(args.reference),
        reference_report=ident(args.reference / "report.json"), original_population=48, held_cases=[36,37,38,39]))
    cas = cas_module.Writer(output / "owner-cas");sessions=[];results=[];active=None
    try:
        active = a.s.Run(args.binary, output / "parse", cas, wire, observer)
        active.call([], label="initialize");parsed = parse_checks(active)
        sessions.append(dict(active.finish(), name="parse"));active=None
        for row in rows:
            number = row["spec"]["index"]
            if number in (36,37,38,39): continue
            name = f"case-{number:02d}";active=a.s.Run(args.binary, output/name, cas, wire, observer)
            active.call([], label="initialize")
            routed = DecimalFillRun(active,row)
            result = special(active,row) if number == 42 else a.execute(routed,row)
            result["decimal_scalar_fill_calls"] = 1 if number == 42 else routed.decimal_calls
            results.append(result);sessions.append(dict(active.finish(),name=name));active=None
        q.need(len(results) == 44 and sum(r["fill_calls"] for r in results) == 108
               and sum(r["full17_snapshots"] for r in results) == 1480, "complete original43 plus original42")
        q.need(bind(args.build_report,args.binary) == bound, "all complete build inputs unchanged")
        q.save(output / "native-report.json", dict(status="PASS_DECIMAL_PARSER_AND_FILL44_NATIVE", parsed=parsed,
            cases=results,sessions=sessions,owner_cas=cas.report(),build=bound,full_pytorch_rewrite_complete=False))
        reader = cas_module.Reader(output / "owner-cas")
        selected = [r for r in rows if r["spec"]["index"] not in (36,37,38,39)]
        for i, session in enumerate(sessions):
            replayed = replay_module.ReplayRun(replay,output/session["name"],bound,reader,observer,session)
            replayed.call([],label="initialize")
            if i == 0:
                value = parse_checks(replayed)
            else:
                row = selected[i-1];routed = DecimalFillRun(replayed,row)
                value = special(replayed,row) if row["spec"]["index"] == 42 else a.execute(routed,row)
                value["decimal_scalar_fill_calls"] = 1 if row["spec"]["index"] == 42 else routed.decimal_calls
            q.need(value == (parsed if i == 0 else results[i-1]), "all original numeric and physical predicates replay")
            replayed.finish()
        root=output/"owner-cas"
        q.need(reader.used_owners == {p.stem for p in (root/"owners").glob("*.json")}
               and reader.used_blocks == {p.stem for p in (root/"blocks").glob("*.gz")}, "all original raw Owner records consumed")
        for rel, entry in source_files.items():
            q.need(ident(ROOT/rel) == ident(output/"producer"/rel) == entry, "all producer and reader bytes unchanged")
        report=dict(status="PASS_DECIMAL_PARSER_FILL44_AND_COMPLETE_PHYSICAL_REPLAY", parsed=parsed,
            original_cases=48,implemented_cases=44,held_cases=[36,37,38,39],fill_calls=108,
            full17_snapshots=1480,decimal_scalar_fill_calls=sum(r["decimal_scalar_fill_calls"] for r in results),
            frames=sum(s["frames"] for s in sessions),
            owner_observations=sum(s["owner_observations"] for s in sessions),sessions=len(sessions),
            owner_manifests=len(reader.used_owners),owner_blocks=len(reader.used_blocks),build=bound,
            new_torch_reference_collected=False,original_reference=reference["status"],
            complete_python_object_api=False,full_autograd=False,full_pytorch_rewrite_complete=False)
        q.save(output/"report.json",report);print(json.dumps(report,sort_keys=True))
    except BaseException:
        if active is not None: active.failure()
        q.save(output/"failure.json",dict(traceback=traceback.format_exc(),cases=len(results),complete=False))
        raise


if __name__ == "__main__": main()
