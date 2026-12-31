#!/usr/bin/env python3
"""Check fixed Scalar state encoding, command transitions, and bounded records.

This is an independent source/model check. It does not execute a native image,
prove an arbitrary command prefix, or grant a PyTorch declaration qualification.
"""
import argparse
import base64
import collections
import gzip
import hashlib
import json
import re
import resource
import signal
import struct
import sys
import time
import traceback
import types
import zlib
from pathlib import Path

MOD = 1 << 64
MASK = MOD - 1
MARKER = 1397882880
SOURCE = {"bytes": 15710801, "sha256": "647d8692ce816fc8dba2bb034b53ee0387850ac30bb86c25db75dabe2c270451"}
MODEL = {"bytes": 27185, "sha256": "7af35bd187ba36ff09a26ea55b47257ce04c5b2f2502ecdd60a4d5efa15b4045"}
FN = rb"^fn (\w+)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\(\w+\)\n[\s\S]*?^end\n"
SEEDS = {
    "purescalar_default_header_valid_v1", "purescalar_default_get_v1",
    "purescalar_default_set_v1", "runtime_default_scalar_dtype_set",
    "runtime_default_scalar_dtype_command", "purescalar_command_v1",
    "scalartype3294_emit", "terror",
}
ENTRY_NAMES = [
    "ua2019_entry", "adam_scalar64_ua_entry", "adam_scalar65_ua_entry",
    "adam_scalar66_ua_entry", "adam_scalar67_ua_entry",
    "publicinspect_ua_entry_v1", "publicstorage_ua_entry_v1",
]


def need(condition, message):
    if not condition:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def save(path, raw):
    with path.open("xb") as f:
        f.write(raw)
    need(path.read_bytes() == raw, "complete file readback: " + path.name)


class U:
    def __init__(self, lo, hi=None):
        self.lo = lo
        self.hi = lo if hi is None else hi
        need(type(self.lo) is int and type(self.hi) is int and 0 <= self.lo <= self.hi <= MASK,
             "closed unsigned interval")

    def one(self):
        need(self.lo == self.hi, "result is not proved constant")
        return self.lo

    def document(self):
        return [str(self.lo), str(self.hi)]


def show(value):
    if isinstance(value, U):
        return {"u64": value.document()}
    if type(value) is bool:
        return {"boolean": value}
    need(value is None, "supported abstract value")
    return {"unused_buffer": True}


def abstract_compare(op, a, b):
    need(isinstance(a, U) and isinstance(b, U), "interval comparison")
    if op in ("eq", "ne"):
        if a.hi < b.lo or b.hi < a.lo:
            answer = False
        elif a.lo == a.hi == b.lo == b.hi:
            answer = True
        else:
            raise ValueError("ambiguous interval equality")
        return answer if op == "eq" else not answer
    if op == "lt":
        if a.hi < b.lo:
            return True
        if a.lo >= b.hi:
            return False
        raise ValueError("ambiguous interval order")
    raise ValueError("unsupported abstract comparison " + op)


class Abstract:
    """Fail-closed interpreter for the complete state-validator paths."""
    def __init__(self, functions):
        self.functions = functions
        self.trace = []
        self.steps = 0

    def run(self, name, values, depth=0):
        need(depth < 4 and name in {
            "runtime_default_scalar_dtype_valid", "purescalar_default_header_valid_v1",
            "purescalar_default_set_v1"}, "exact supported abstract closure")
        f = self.functions[name]
        registers = [None] * f["registers"]
        block = f["start"]
        while True:
            params, code = f["blocks"][block]
            need(len(params) == len(values), "complete abstract block arity")
            for register, value in zip(params, values):
                registers[register] = value
            self.trace.append({"function": name, "block": block, "arguments": [show(v) for v in values]})
            for instruction in code:
                self.steps += 1
                need(self.steps <= 400, "finite exact validator path")
                if instruction[0] == "ret":
                    need(len(instruction[1]) == 1, "single abstract return")
                    value = registers[instruction[1][0]]
                    self.trace.append({"return": show(value)})
                    return value
                if instruction[0] == "jump":
                    block = instruction[1]
                    values = [registers[i] for i in instruction[2]]
                    break
                if instruction[0] == "branch":
                    _, cond, yes, ya, no, na = instruction
                    take = registers[cond]
                    need(type(take) is bool, "entire interval has one branch")
                    block = yes if take else no
                    values = [registers[i] for i in (ya if take else na)]
                    self.trace.append({"branch": take})
                    break
                _, dest, typ, op, indices, meta = instruction
                args = [registers[i] for i in indices]
                if op == "const":
                    need(typ == "u64", "unsigned exact constant")
                    value = U(meta["value"])
                elif op.startswith("compare."):
                    value = abstract_compare(op[8:], *args)
                elif op in ("bool.and", "bool.or"):
                    need(all(type(v) is bool for v in args), "determinate booleans")
                    value = (args[0] and args[1]) if op == "bool.and" else (args[0] or args[1])
                elif op == "int.sub.wrap":
                    a, b = args
                    amount = b.one()
                    need(a.hi < amount or a.lo >= amount, "one complete modular subtraction region")
                    delta = MOD if a.hi < amount else 0
                    value = U(a.lo - amount + delta, a.hi - amount + delta)
                elif op == "select":
                    need(type(args[0]) is bool, "determinate whole select")
                    value = args[1] if args[0] else args[2]
                elif op == "call":
                    value = self.run(meta["function"], args, depth + 1)
                else:
                    raise ValueError("unproved abstract instruction " + op)
                need(type(dest) is int, "one abstract register result")
                registers[dest] = value
                self.trace.append({"operation": op, "operands": [show(v) for v in args], "result": show(value)})
            else:
                raise ValueError("complete block has no terminal")


def partition(intervals):
    cursor = 0
    for lo, hi in intervals:
        need(type(lo) is int and type(hi) is int and lo == cursor and lo <= hi <= MASK,
             "adjacent disjoint complete u64 partition")
        cursor = hi + 1
    need(cursor == MOD, "partition covers every u64")


def canonical(dtype):
    need(0 <= dtype < 48, "one of all48 scalar states")
    return 0 if dtype == 6 else 4 if dtype == 7 else MARKER + dtype


def whole_entry_relations(bodies):
    substitutions = [("adam_scalar%d_frame_valid" % i, "frame_valid") for i in range(64, 68)]
    substitutions += [("adam_scalar%d_optimizer_command" % i, "owned_optimizer_command") for i in range(65, 68)]
    substitutions += [(p + "_typed_dispatch_v1", "typed_command") for p in ("publicinspect", "publicstorage")]
    rows = []
    reference = None
    for name in ENTRY_NAMES:
        before = bodies[name].decode()
        text = before.replace("fn " + name + "(", "fn whole_entry_template(", 1)
        applied = []
        for old, new in substitutions:
            old_text, new_text = '"function":"' + old + '"', '"function":"' + new + '"'
            count = text.count(old_text)
            if count:
                need(count == 1, "one complete selected caller site")
                text = text.replace(old_text, new_text)
                applied.append({"before": old_text, "after": new_text})
        if name in ("adam_scalar65_ua_entry", "adam_scalar66_ua_entry", "adam_scalar67_ua_entry"):
            old = 'call(v366,v367,v368,v391,v374,v372,v369) {"function":"owned_optimizer_command"}'
            new = 'call(v366,v367,v368,v391,v374,v372) {"function":"owned_optimizer_command"}'
            need(text.count(old) == 1, "one explicit optimizer scratch-argument difference")
            text = text.replace(old, new)
            applied.append({"before": old, "after": new, "callee_equivalence_claimed": False})
        if reference is None:
            reference = text
        need(text == reference, "all other complete entry bytes are equal")
        inverse = text
        for edit in reversed(applied):
            need(inverse.count(edit["after"]) == 1, "unique full entry inverse replacement")
            inverse = inverse.replace(edit["after"], edit["before"])
        inverse = inverse.replace("fn whole_entry_template(", "fn " + name + "(", 1)
        need(inverse == before, "entire original entry reconstructed exactly")
        rows.append({"function": name, "whole_source": pin(bodies[name]), "whole_source_utf8": before,
                     "exact_reversible_substitutions": applied, "normalized": pin(text.encode())})
    return {"entries": rows, "shared_full_template_utf8": reference,
            "callee_semantic_equivalence_claimed": False,
            "scope": "Complete control-flow equality except the explicit callee/argument sites; those callees are not equated."}


def arithmetic_obligations():
    # Each identity is coefficient equality over independent nonnegative slacks.
    # c=i+1+a, q=c+b, L=32+64*q+r, and 0<=r<=63.
    request_length = {"constant": 96, "i": 64, "a": 64, "b": 64, "r": 1}
    request_end = {"constant": 96, "i": 64, "a": 0, "b": 0, "r": 0}
    margin = {k: request_length[k] - request_end[k] for k in request_length}
    need(margin == {"constant": 0, "i": 0, "a": 64, "b": 64, "r": 1}, "exact request extent identity")
    need(all(v >= 0 for v in margin.values()), "nonnegative request extent for every admitted index")
    reply = []
    for word in range(4):
        offset = 8 * word
        need(32 - offset - 8 >= 0, "whole reply word lies before n")
        reply.append({"word_offset": offset, "n_minus_word_end": 32 - offset - 8})
    return {"request_preconditions": ["96 <= L <= 2^64-1", "1 <= c <= floor((L-32)/64)", "0 <= i < c"],
            "nonnegative_slacks": {"a": "c-i-1", "b": "floor((L-32)/64)-c", "r": "(L-32)%64"},
            "record_at": "32+64*i", "record_bytes": 64, "request_length_coefficients": request_length,
            "record_end_coefficients": request_end, "margin_coefficients": margin,
            "no_wrap": "record_at+64 <= L <= 2^64-1 implies neither record address nor any of its eight byte-word extents wraps",
            "reply_preconditions": ["64 <= n <= output_length", "output_length < 2^63 for getw/putw untagged addressing"],
            "last_reply_record_at": "n-32", "all_reply_word_margins": reply,
            "emitter_preconditions": ["0 <= at", "at+32 <= output_length < 2^63"],
            "state_preconditions": ["state_length >= 4080", "unaliased request, reply and state buffers", "default field at4072 is canonical"],
            "global_Owner_validity_or_transaction_rollback_proved": False}


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("source", "model", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,
         "isolated assertion-enabled interpreter")
    need(not args.output.exists(), "fresh proof output")
    args.output.mkdir(parents=True)
    started = time.monotonic()
    report = {"schema": "heptatorch.scalar-default-state-and-record-source-check.v1", "status": "FAIL",
              "native_executed": False, "Torch_executed": False, "source_model_executed": True,
              "runtime_qualified": False, "production_registry_changed": False,
              "arbitrary_command_prefix_proved": False, "transaction_rollback_proved": False}
    save(args.output / "CONTROLLER.py", Path(__file__).read_bytes())
    try:
        source, model = args.source.read_bytes(), args.model.read_bytes()
        need(pin(source) == SOURCE and pin(model) == MODEL, "whole fixed source and unchanged original parser/VM")
        matches = list(re.finditer(FN, source, re.M))
        bodies = {m[1].decode(): m[0] for m in matches}
        need(len(bodies) == len(matches) == 4482, "all4482 complete fixed native source functions")
        closure, todo = set(), list(SEEDS)
        while todo:
            name = todo.pop()
            if name in closure:
                continue
            need(name in bodies, "complete original callee present")
            closure.add(name)
            todo.extend(n.decode() for n in re.findall(rb'"function":"(\w+)"', bodies[name]))
        need(len(closure) == 34, "entire34-function command/state closure")
        closure_raw = b"".join(bodies[n] for n in sorted(closure))
        save(args.output / "COMPLETE_STATE_COMMAND_CLOSURE.hepta", closure_raw)
        save(args.output / "ORIGINAL_HIA_MODEL.py", model)
        module = types.ModuleType("_unchanged_original_hia_model")
        module.__file__ = str(args.model)
        before_limits = {k: resource.getrlimit(k) for k in (resource.RLIMIT_AS, resource.RLIMIT_CPU)}
        exec(compile(model, str(args.model), "exec"), module.__dict__)
        need(before_limits == {k: resource.getrlimit(k) for k in before_limits}, "original unrelated model main not executed")
        functions = module.parse(closure_raw.decode())
        need(set(functions) == closure and b"".join(functions[n]["text"].encode() for n in sorted(functions)) == closure_raw,
             "complete closure parsed without ignored source")
        cuts = [0, 1, 4, 5, MARKER, MARKER + 6, MARKER + 7, MARKER + 8, MARKER + 48, MOD]
        intervals = [(a, b - 1) for a, b in zip(cuts, cuts[1:])]
        partition(intervals)
        validity, accepted = [], []
        for lo, hi in intervals:
            machine = Abstract(functions)
            value = machine.run("purescalar_default_header_valid_v1", [U(lo, hi)]).one()
            need(value in (0, 1), "complete validity result")
            if value:
                need(hi - lo < 48, "finite accepted encoding region")
                accepted.extend(range(lo, hi + 1))
            validity.append({"input": [str(lo), str(hi)], "result": value, "complete_source_trace": machine.trace})
        need(set(accepted) == {canonical(d) for d in range(48)} and len(accepted) == 48, "exactly48 canonical states over all2^64 inputs")
        invalid_set = Abstract(functions)
        need(invalid_set.run("purescalar_default_set_v1", [None, U(48, MASK)]).one() == 263,
             "every invalid u64 setter returns263 without reaching memory")
        negatives = []
        for name, action in [
            ("missing_partition_tail", lambda: partition(intervals[:-1])),
            ("overlapping_partition", lambda: partition([intervals[0], intervals[0]] + intervals[1:])),
            ("ambiguous_validity_region", lambda: Abstract(functions).run("purescalar_default_header_valid_v1", [U(0, MASK)])),
        ]:
            try:
                action()
            except ValueError as exc:
                negatives.append({"name": name, "rejected": True, "error": str(exc)})
            else:
                raise ValueError("unsound partition/control accepted")
        buffers = {}
        def retain(raw):
            raw = bytes(raw)
            identity = pin(raw)
            if identity["sha256"] not in buffers:
                packed = zlib.compress(raw, 9)
                decoder = zlib.decompressobj()
                back = decoder.decompress(packed) + decoder.flush()
                need(back == raw and decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,
                     "whole evidence buffer and strict compressed EOF")
                buffers[identity["sha256"]] = {"raw": identity, "zlib": pin(packed), "data_base64": base64.b64encode(packed).decode()}
            return identity
        cases = []
        commands_executed = 0
        instruction_total = 0
        calls = collections.Counter()
        def state(dtype):
            result = bytearray((i * 37 + 17) & 255 for i in range(4096))
            struct.pack_into("<Q", result, 0, 0)
            struct.pack_into("<Q", result, 4072, canonical(dtype))
            return result
        def command(label, owner, words, expected_status, expected_value, expected_dtype, legacy=False):
            nonlocal commands_executed, instruction_total
            need(len(words) == 8, "complete64-byte record")
            request = bytes(32) + struct.pack("<8Q", *words)
            reply = bytearray([181] * 96)
            before_owner, before_reply = bytes(owner), bytes(reply)
            vm = module.VM(functions)
            entry = "runtime_default_scalar_dtype_command" if legacy else "purescalar_command_v1"
            extra = 0 if legacy else words[0]
            result = vm.run(entry, [request, reply, owner, 32, 32, extra])
            expected_reply = bytearray(before_reply)
            struct.pack_into("<4Q", expected_reply, 32, words[0], expected_status, expected_value, 0)
            expected_owner = bytearray(before_owner)
            struct.pack_into("<Q", expected_owner, 4072, canonical(expected_dtype))
            if expected_status:
                struct.pack_into("<Q", expected_owner, 0, expected_status)
            need(result == 64 and reply == expected_reply, "entire bounded32-byte reply and unaffected bytes")
            need(owner == expected_owner, "entire4096-byte model state including error/default and unaffected bytes")
            after_get = module.VM(functions)
            need(after_get.run("purescalar_default_get_v1", [owner]) == expected_dtype, "source getter observes actual post-command state")
            need(not any(e[0] == "store" for e in after_get.events), "getter performs no writes")
            commands_executed += 1
            instruction_total += vm.steps + after_get.steps
            calls.update(vm.calls)
            calls.update(after_get.calls)
            return {"label": label, "request": retain(request), "reply_before": retain(before_reply), "reply_after": retain(reply),
                    "state_before": retain(before_owner), "state_after": retain(owner), "return": result,
                    "complete_command_memory_events": vm.events, "complete_getter_memory_events": after_get.events,
                    "command_calls": dict(vm.calls), "getter_calls": dict(after_get.calls),
                    "command_instructions": vm.steps, "getter_instructions": after_get.steps}
        for initial in range(48):
            for target in range(48):
                owner = state(initial)
                rows = [command("setter", owner, [61103, 1, target, 0, 0, 0, 0, 0], 0, target, target),
                        command("getter_after_setter", owner, [61104, 1, 0, 0, 0, 0, 0, 0], 0, target, target),
                        command("error_after_successful_setter", owner, [61102, 0, 0, 0, 0, 0, 0, 0], 7, (target << 16) | 265, target)]
                cases.append({"kind": "all48_by48_default_prefixes", "initial": initial, "target": target, "commands": rows})
            for old_encoded, target in ((0, 6), (4, 7)):
                owner = state(initial)
                rows = [command("legacy_setter", owner, [60080, old_encoded, 0, 0, 0, 0, 0, 0], 0, 1, target, True),
                        command("pure_getter_after_legacy", owner, [61104, 1, 0, 0, 0, 0, 0, 0], 0, target, target),
                        command("error_after_legacy", owner, [61102, 0, 0, 0, 0, 0, 0, 0], 7, (target << 16) | 265, target)]
                cases.append({"kind": "legacy_to_pure_prefix", "initial": initial, "target": target, "commands": rows})
            for bad in (48, MASK):
                owner = state(initial)
                row = command("invalid_pure_setter", owner, [61103, 1, bad, 0, 0, 0, 0, 0], 7, (initial << 16) | 263, initial)
                cases.append({"kind": "invalid_setter_witness", "initial": initial, "bad": str(bad), "commands": [row]})
            for bad in (1, 6, 47, MASK):
                owner = state(initial)
                row = command("invalid_legacy_setter", owner, [60080, bad, 0, 0, 0, 0, 0, 0], 7, 0, initial, True)
                cases.append({"kind": "invalid_legacy_setter_witness", "initial": initial, "bad": str(bad), "commands": [row]})
        need(len(cases) == 2688 and commands_executed == 7488, "complete stated finite transition population")
        # These change real source operations, not an expected-output table.
        for name, function_name, old, new, dtype in [
            ("wrong_default_marker", "purescalar_default_set_v1", '{"value":1397882880}', '{"value":1397882881}', 0),
            ("wrong_f32_decode", "purescalar_default_get_v1", 'f32:u64 = const() {"value":6}', 'f32:u64 = const() {"value":7}', 6),
        ]:
            original = functions[function_name]["text"]
            need(original.count(old) == 1, "one full source mutation")
            mutated = original.replace(old, new)
            mutant = dict(functions)
            mutant.update(module.parse(mutated))
            owner = state(dtype)
            vm = module.VM(mutant)
            vm.run("purescalar_default_set_v1", [owner, dtype])
            got = vm.run("purescalar_default_get_v1", [owner])
            encoded_state = struct.unpack_from("<Q", owner, 4072)[0]
            rejected = got != dtype or encoded_state != canonical(dtype)
            need(rejected, "semantic source mutant must fail exact state roundtrip")
            negatives.append({"name": name, "rejected": True, "whole_before_utf8": original, "whole_after_utf8": mutated,
                              "input_dtype": dtype, "observed_dtype": got, "observed_encoded_state": encoded_state})
        bounds = arithmetic_obligations()
        entries = whole_entry_relations(bodies)
        supporting = ["getr", "getw", "putw", "object_address", "scalartype3294_emit", "scalartypereply3323_valid_size"]
        complete = {"schema": "heptatorch.complete-default-state-source-proof.v1", "source": SOURCE, "unchanged_model": MODEL,
                    "whole34_function_closure_utf8": closure_raw.decode(), "complete_u64_validity_partition": validity,
                    "complete_invalid_setter_path": invalid_set.trace, "canonical_encodings": [{"dtype": d, "encoded": canonical(d)} for d in range(48)],
                    "all2688_model_sequences": cases, "all_evidence_buffers": buffers, "negative_controls": negatives,
                    "record_arithmetic_obligations": bounds, "seven_full_entry_relations": entries,
                    "complete_record_and_memory_support": {n: bodies[n].decode() for n in supporting},
                    "arbitrary_command_prefix_proved": False, "transaction_rollback_proved": False, "runtime_qualified": False}
        raw = encode(complete)
        packed = gzip.compress(raw, compresslevel=9, mtime=0)
        decoder = zlib.decompressobj(31)
        back = decoder.decompress(packed) + decoder.flush()
        need(back == raw and decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,
             "complete proof gzip and strict EOF")
        save(args.output / "COMPLETE_PROOF.json.gz", packed)
        need(args.source.read_bytes() == source and args.model.read_bytes() == model, "complete fixed inputs unchanged")
        report.update(status="PASS_ALL_U64_STATE_ENCODING_AND_COMPLETE_FINITE_PREFIX_MODEL",
                      source=SOURCE, unchanged_model=MODEL, whole_source_functions=4482, complete_closure_functions=34,
                      closure=pin(closure_raw), u64_validity_regions=len(intervals), validity_domain_size=str(MOD),
                      valid_encodings=48, invalid_setter_domain_size=str(MOD - 48),
                      model_sequences=len(cases), model_commands=commands_executed, all48_by48_prefixes=2304,
                      legacy_to_pure_prefixes=96, invalid_pure_setter_witnesses=96, invalid_legacy_setter_witnesses=192,
                      model_instructions=instruction_total, complete_model_calls=dict(calls), unique_complete_buffers=len(buffers),
                      whole_entry_relations=7, negative_controls=[{"name": n["name"], "rejected": n["rejected"]} for n in negatives],
                      proof={"gzip": pin(packed), "decoded": pin(raw)},
                      limitations=["Direct source-model commands use distinct finite buffers; these are not real native Owners.",
                                   "The finite prefix population is not a proof for arbitrary programs or transaction rollback.",
                                   "Entry call targets and the optimizer scratch argument remain explicit semantic obligations.",
                                   "The record arithmetic requires the listed admitted lengths and untagged address bounds."])
    except BaseException:
        report["error"] = traceback.format_exc()
    report["elapsed_seconds"] = time.monotonic() - started
    save(args.output / "REPORT.json", encode(report))
    print(json.dumps(report, sort_keys=True), flush=True)
    return int(not report["status"].startswith("PASS_"))


if __name__ == "__main__":
    resource.setrlimit(resource.RLIMIT_CPU, (60, 60))
    resource.setrlimit(resource.RLIMIT_AS, (1 << 30, 1 << 30))
    signal.signal(signal.SIGALRM, lambda *_: (_ for _ in ()).throw(TimeoutError("90 second source proof wall bound")))
    signal.alarm(90)
    raise SystemExit(main())
