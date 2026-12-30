"""Meaningful rejection controls over the genuine machine-record fixture.

Mutation identities are rebound through the actual report/handoff/stream graph,
so semantic failures are not mistaken for stale-hash rejection. No H, native,
compiler, linker, or full physical replay is started.
"""
import ast
import copy
import hashlib
import json
from pathlib import Path
import time
import types
import zlib

HERE = Path(__file__).resolve().parent
P = HERE / "prepared"

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def module(raw, path):
    ast.parse(raw)
    value = types.ModuleType("_readonly_factory_control")
    value.__file__ = path
    exec(compile(raw, path, "exec"), value.__dict__)
    return value

def create(path, raw):
    with path.open("xb") as stream:
        stream.write(raw)
    assert path.read_bytes() == raw

def main():
    started = time.monotonic()
    factory_raw = (P / "READONLY_BINDING_FACTORY.py").read_bytes()
    F = module(factory_raw, "READONLY_BINDING_FACTORY.py")
    request = F.parse((P / "FACTORY_REQUEST.ready.json").read_bytes())
    locators = F.parse((P / "LOCAL_INPUT_LOCATORS.json").read_bytes())
    originals = {path: Path(local).read_bytes() for path, local in locators.items()}
    outputs = F.bind(lambda row: originals[row["path"]], request)
    assert all((P / name).read_bytes() == raw for name, raw in outputs.items())
    controls = []

    def exercise(name, mutate, expected, expected_type="AssertionError", early=False):
        q, raws, called = copy.deepcopy(request), dict(originals), []
        def get(key):
            return F.parse(raws[q["inputs"][key]["path"]])
        def put(key, value=None, raw=None):
            path = q["inputs"][key]["path"]
            raw = enc(value) if raw is None else raw
            raws[path] = raw
            q["inputs"][key] = dict(path=path, **pin(raw))
        def stream(terminal):
            s, status = get("actual_streams"), get("actual_status")
            raw = (json.dumps(terminal, sort_keys=True, allow_nan=False) + "\n").encode()
            s["stdout"] = dict(bytes_hex=raw.hex(), text=raw.decode(), offset=0, next_offset=len(raw), size=len(raw), eof=True)
            status["log_bytes"]["stdout"] = dict(seen=len(raw), stored=len(raw))
            put("actual_streams", s); put("actual_status", status)
        def rebind_actual():
            r, h, s = get("actual_report"), get("actual_handoff"), get("actual_streams")
            h["report"] = q["inputs"]["actual_report"]
            h["complete_machine_proof"] = q["complete_machine_proof"]
            put("actual_handoff", h)
            t = F.parse(s["stdout"]["text"])
            t["report"] = q["inputs"]["actual_report"]
            t["handoff"] = q["inputs"]["actual_handoff"]
            stream(t)
        def report(change):
            r = get("actual_report"); change(r); put("actual_report", r); rebind_actual()
        def proof(change=None, raw=None, packed=None, decoded=None):
            old = q["complete_machine_proof"]
            if raw is None:
                raw = zlib.decompress(raws[old["compressed"]["path"]])
                if change is not None:
                    value = F.parse(raw); change(value); raw = enc(value)
            packed = zlib.compress(raw, 9) if packed is None else packed
            path = old["compressed"]["path"]
            raws[path] = packed
            q["complete_machine_proof"] = dict(compressed=dict(path=path, **pin(packed)),
                                               decoded=pin(raw) if decoded is None else decoded)
            report(lambda r: r.update(complete_machine_proof=q["complete_machine_proof"]))
        ctx = dict(q=q, raws=raws, get=get, put=put, report=report, proof=proof, stream=stream,
                   rebind=rebind_actual)
        mutate(ctx)
        repeated = {}
        def read(row):
            path = row["path"]; called.append(dict(row)); repeated[path] = repeated.get(path, 0) + 1
            if ctx.get("late_change") == path and repeated[path] == 2:
                return raws[path] + b" "
            return raws[path]
        try:
            F.bind(read, q)
        except BaseException as error:
            assert type(error).__name__ == expected_type, (name, type(error).__name__, str(error))
            assert expected in str(error), (name, str(error), expected)
            if early:
                assert not called, (name, "unexpected reads")
            controls.append(dict(id=len(controls) + 1, name=name, exception=type(error).__name__,
                                 message=str(error), expected_message=expected, reads=len(called),
                                 zero_reads_required=early, mutation_request=pin(enc(q)),
                                 changed_artifacts=[dict(path=p, before=pin(originals[p]), after=pin(r))
                                                    for p, r in raws.items() if r != originals[p]],
                                 passed=True))
        else:
            raise AssertionError("mutant accepted: " + name)

    def update(key, **values):
        def go(c):
            value = c["get"](key); value.update(values); c["put"](key, value)
        return go

    exercise("unbound before any read", lambda c: c["q"].update(ready=False),
             "genuine complete machine execution must bind", early=True)
    exercise("changed fixed controller row", lambda c: c["q"]["inputs"]["machine_controller"].update(bytes=0),
             "fixed source input identity", early=True)
    exercise("reused start", update("actual_start", reused=True), "genuine first machine start")
    def wrong_argv(c):
        s = c["get"]("actual_start"); s["job"]["args"][0] = "-S"; c["put"]("actual_start", s)
    exercise("different actual argv", wrong_argv, "actual machine argv cwd environment")
    exercise("failed terminal", update("actual_status", state="failed", exit_code=1),
             "durable complete successful machine terminal")
    exercise("timed out terminal", update("actual_status", timed_out=True),
             "durable complete successful machine terminal")
    exercise("undurable terminal", update("actual_status", output_durable=False),
             "durable complete successful machine terminal")
    def no_eof(c):
        s = c["get"]("actual_streams"); s["stdout"]["eof"] = False; c["put"]("actual_streams", s)
    exercise("missing stdout EOF", no_eof, "entire machine stream EOF and durable counters")
    def wrong_hex(c):
        s = c["get"]("actual_streams"); s["stdout"]["bytes_hex"] = "00" + s["stdout"]["bytes_hex"][2:]; c["put"]("actual_streams", s)
    exercise("hex and text disagree", wrong_hex, "entire machine stream EOF and durable counters")
    def truncated(c):
        s = c["get"]("actual_status"); s["log_truncated"]["stdout"] = True; c["put"]("actual_status", s)
    exercise("truncated original stream", truncated, "entire machine stream EOF and durable counters")
    def wrong_terminal(c):
        t = F.parse(c["get"]("actual_streams")["stdout"]["text"]); t["units_decoded"] = 63; c["stream"](t)
    exercise("terminal partial63", wrong_terminal, "whole terminal report handoff cross-binding")
    exercise("all64 actual predicate false", lambda c: c["report"](lambda r: r.update(all64_machine_frames_decoded=False)),
             "complete actual machine predicate: all64_machine_frames_decoded")
    exercise("full SOURCE improperly inherited", lambda c: c["report"](lambda r: r.update(full_SOURCE_admission=True)),
             "no unearned qualification: full_SOURCE_admission")
    exercise("native execution misreported", lambda c: c["report"](lambda r: r.update(native_executed=True)),
             "preserved diagnostic nonexecution: native_executed")
    exercise("different AS budget", lambda c: c["report"](lambda r: r["observed_execution"].update(address_space_limit_bytes=[2147483648] * 2)),
             "actual original isolated process and resource observation")
    exercise("source population changed", lambda c: c["report"](lambda r: r["expected_source_counts"].update(functions=4461)),
             "complete actual machine report source native population and limits")
    exercise("one original watched input removed", lambda c: c["report"](lambda r: r["watched_inputs"].pop(next(iter(r["watched_inputs"])))),
             "complete actual457 watched inputs")
    def shortened_bound(c):
        decoded = dict(c["q"]["complete_machine_proof"]["decoded"]); decoded["bytes"] -= 1
        c["proof"](decoded=decoded)
    exercise("decoded bound smaller than actual", shortened_bound, "one bounded complete zlib stream")
    def trailing_stream(c):
        row = c["q"]["complete_machine_proof"]["compressed"]
        c["proof"](packed=c["raws"][row["path"]] + b"tail")
    exercise("compressed trailing bytes", trailing_stream, "one bounded complete zlib stream")
    def corrupt_adler(c):
        row = c["q"]["complete_machine_proof"]["compressed"]
        packed = c["raws"][row["path"]]; c["proof"](packed=packed[:-1] + bytes([packed[-1] ^ 1]))
    exercise("wrong compressed Adler32", corrupt_adler, "incorrect data check", "error")
    exercise("only63 proof units", lambda c: c["proof"](lambda p: p["units"].pop()), "all64 complete archived machine units")
    exercise("unit object mismatch", lambda c: c["proof"](lambda p: p["units"][0]["object"].update(sha256="0" * 64)),
             "entire source object stream and decoded-machine pairing")
    def wrong_path(c):
        def change(p):
            key = next(iter(p["complete_stack"]["per_function_path_bytes"]))
            p["complete_stack"]["per_function_path_bytes"][key] += 16
        c["proof"](change)
    exercise("one complete stack path changed", wrong_path, "all8360 original archived call paths independently recomputed")
    exercise("invalid call ordinal", lambda c: c["proof"](lambda p: p["units"][0]["decoded"]["records"][0].update(calls_from_source=[999])),
             "all decoded frame and call record domains")
    exercise("original65 process altered", lambda c: c["proof"](lambda p: p["original_processes"][-1].update(exit_code=1)),
             "entire archived machine proof authority and original process records")
    exercise("whole final reread changed", lambda c: c.update(late_change=c["q"]["inputs"]["actual_report"]["path"]),
             "whole factory input")
    def duplicate_status(c):
        raw = enc(c["get"]("actual_status")); raw = raw.replace(b'{', b'{"exit_code":0,', 1)
        c["put"]("actual_status", raw=raw)
    exercise("duplicate raw status key", duplicate_status, "duplicate JSON key: exit_code")
    def invalid_utf8(c):
        row = c["q"]["complete_machine_proof"]["compressed"]
        raw = zlib.decompress(c["raws"][row["path"]]); c["proof"](raw=b"\xff" + raw[1:])
    exercise("invalid complete proof UTF8", invalid_utf8, "invalid start byte", "UnicodeDecodeError")
    exercise("unit order swapped", lambda c: c["proof"](lambda p: p["units"].__setitem__(slice(0, 2), list(reversed(p["units"][:2])))),
             "complete original unit order and counts")
    exercise("proof endpoints absent", lambda c: c["q"].update(complete_machine_proof=None),
             "complete compressed and decoded proof rows", early=True)
    readonly_raw = (P / "CURRENT_READONLY_MACHINE_BINDING.py").read_bytes()
    readonly = module(readonly_raw, "CURRENT_READONLY_MACHINE_BINDING.py")
    unbound = F.parse((HERE.parent / "smallint-machine-v1/bound-final/READONLY_REQUEST.unbound.json").read_bytes())
    original_unbound = module((HERE.parent / "smallint-machine-v1/bound-final/CURRENT_READONLY_MACHINE_BINDING.unbound.py").read_bytes(), "unbound.py")
    calls = []
    try:
        original_unbound.verify_machine_only(lambda row: calls.append(row), unbound)
    except AssertionError as e:
        assert str(e) == "genuine current machine execution must first bind this template" and calls == []
    else:
        raise AssertionError("unbound original readonly executed")
    inverse = F.parse((P / "READONLY_WHOLE_INVERSE.json").read_bytes())
    original = inverse["before"]["whole_utf8"].encode()
    F.whole_inverse(original, readonly_raw, inverse, 6)
    tail = b"def verify_machine_only(read,request):\n"
    old = (HERE.parent / "smallint-machine-v1/bound-final/CURRENT_READONLY_MACHINE_BINDING.unbound.py").read_bytes()
    assert old[old.index(tail):] == readonly_raw[readonly_raw.index(tail):]
    wrapper_raw = (P / "RUN_READONLY_MACHINE.py").read_bytes()
    prefix = wrapper_raw[:wrapper_raw.index(b'\nneed(sys.flags.isolated and sys.flags.no_site') + 1]
    W = module(prefix, "RUN_READONLY_MACHINE.py#definitions")
    replay_q = F.parse((P / "REPLAY_REQUEST.ready.json").read_bytes())
    wrapper_inputs = dict(originals)
    wrapper_inputs[replay_q["replay_controller"]["path"]] = wrapper_raw
    wrapper_inputs[replay_q["wrapper_inverse"]["path"]] = (P / "REPLAY_WRAPPER_WHOLE_INVERSE.json").read_bytes()
    W.read = lambda row: wrapper_inputs[row["path"]]
    W.sys = types.SimpleNamespace(orig_argv=["python", "-c", wrapper_raw.decode()])
    wrapper_fact = W.verify_readonly_replay_adaptation(replay_q)
    result = dict(schema="r54.smallint-classify.readonly-factory.full-local-controls.v1",
                  status="PASS_GENUINE_ARCHIVED_AUTHORITY_AND_ALL30_REJECTIONS_ONLY",
                  original_machine_job=F.JOB_ID, factory=pin(factory_raw), outputs={k: pin(v) for k, v in outputs.items()},
                  genuine_complete_proof_decoded=request["complete_machine_proof"]["decoded"],
                  complete_original_five_plus_one_inverse=True, original_readonly_tail=pin(readonly_raw[readonly_raw.index(tail):]),
                  wrapper_fact=wrapper_fact, original_unbound_refused_before_read=True,
                  controls=controls, control_count=len(controls), controls_passed=sum(c["passed"] for c in controls),
                  elapsed_seconds=time.monotonic() - started, H_processes=0, readonly_physical_replay_executed=False,
                  compiler_executed=False, linker_executed=False, native_executed=False,
                  full_SOURCE_admission=None, numerical_qualification=None)
    assert len(controls) == 30
    create(P / "LOCAL_CONTROLS_COMPLETE.json", enc(result))
    print(json.dumps({k: result[k] for k in ("status", "control_count", "controls_passed", "elapsed_seconds")}, sort_keys=True))

if __name__ == "__main__":
    main()
