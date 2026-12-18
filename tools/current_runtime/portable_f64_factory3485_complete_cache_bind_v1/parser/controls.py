"""Finite differential controls for the two complete original parser functions."""
import argparse
import base64
import hashlib
import json
import sys
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent

def need(ok, message):
    if not ok:
        raise AssertionError("pure parser differential controls: " + message)

def module(raw, path, name):
    result = types.ModuleType(name)
    result.__file__ = str(path)
    sys.modules[name] = result
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result

def function(name=b"a", body=b"    ret 1\n"):
    return b"fn " + name + b"() -> i32\nentry():\n" + body + b"end\n"

def outcome(M, role, raw, count=None):
    events = []
    previous = M.need
    def observed(value, message):
        events.append(dict(value=bool(value), message=message))
        return previous(value, message)
    M.need = observed
    try:
        result = M.functions(raw, count) if role == "join3470" else M.funcs(raw)
        need(type(result) is dict and all(type(k) is str and type(v) is bytes for k, v in result.items()),
             "original ordered dict[str,bytes] return contract")
        answer = dict(returned=True, items=[[k, base64.b64encode(v).decode()] for k, v in result.items()])
    except Exception as error:
        answer = dict(returned=False, exception_type=type(error).__name__, message=str(error))
    finally:
        M.need = previous
    return dict(outcome=answer, original_need_events=events)

def bounds(cache):
    value = cache.statistics()
    kept, limits = value["retained"], value["limits"]
    need(kept["payload_bytes"] <= limits["max_payload_bytes"]
         and kept["entries"] <= limits["max_entries"] and kept["records"] <= limits["max_records"],
         "all three retained-data limits")
    return value

def run(args):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.implementation.name == "cpython" and sys.version_info[:3] == (3, 12, 16),
         "exact isolated CPython 3.12.16")
    lock_raw = (HERE / "inputs.json").read_bytes()
    need(hashlib.sha256(lock_raw).hexdigest() == args.expected_inputs_sha256, "whole caller-fixed source lock")
    lock = json.loads(lock_raw)
    source_raw = (HERE / "source.py").read_bytes()
    need(dict(bytes=len(source_raw), sha256=hashlib.sha256(source_raw).hexdigest()) ==
         {k: lock["files"]["source.py"][k] for k in ("bytes", "sha256")}, "whole source bootstrap")
    S = module(source_raw, HERE / "source.py", "_pure_cache_control_source")
    payload, before = S.bootstrap(args.expected_inputs_sha256)
    C = S.load(payload["cache.py"], HERE / "cache.py", "_pure_cache_control_helper")
    D = S.load(payload["derive.py"], HERE / "derive.py", "_pure_cache_control_deriver")
    need(args.output.is_absolute() and args.output.parent.resolve(strict=True) == args.output.parent
         and not args.output.exists() and not args.output.is_symlink()
         and not args.output.is_relative_to(HERE), "fresh controls output")
    args.output.mkdir(mode=0o755)
    cache = C.MatchCache()
    original, derived, proofs, candidates = {}, {}, {}, {}
    for role, basis in D.BASES.items():
        raw = payload["basis/" + basis["filename"]]
        path = HERE / "basis" / basis["filename"]
        original[role] = module(raw, path, "_original_pure_parser_" + role)
        derived[role], proofs[role] = D.load_derived(raw, path, role, cache, "_derived_pure_parser_" + role)
        candidates[role] = D.derive(raw, role)[0]
        need(D.inverse(candidates[role], raw, role)[0] == raw, "entire fixed source inverse")

    a, b = function(), function(b"b")
    curated = [
        ("empty", b""), ("one", a), ("two", a+b), ("reverse", b+a),
        ("gaps", b"; prefix\n"+a+b"; suffix\n"), ("duplicate", a+a),
        ("numeric-name", function(b"1a")), ("underscore", function(b"_a")),
        ("non-ascii-name", function(b"\xff")), ("missing-end", a[:-4]),
        ("no-final-newline", a[:-1]), ("crlf", a.replace(b"\n", b"\r\n")),
        ("leading-space", b" "+a), ("unmatched-header", a+b"fn missing(\n"),
        ("nested-header", function(b"a", b"fn nested()\n")),
        ("nul-body", function(b"a", b"\0\n")), ("invalid-utf8-body", function(b"a", b"\xff\n")),
        ("extra-end-gap", a+b"end\n"), ("bad-header", b"fn no_parenthesis\nend\n"),
    ]
    counts = [None, 0, 1, 2, True, False, 1.0, "1", -1]
    rows = []
    def compare(label, role, raw, count):
        old = outcome(original[role], role, raw, count)
        start = cache.statistics()
        first = outcome(derived[role], role, raw, count)
        equal_copy = bytes(bytearray(raw))
        second = outcome(derived[role], role, equal_copy, count)
        ending = bounds(cache)
        need(old == first == second, "complete original outcome and active guard sequence: " + label)
        tag = C.JOIN_TAG if role == "join3470" else C.GUARD_TAG
        need(ending["parsers"][tag]["hits"] > start["parsers"][tag]["hits"],
             "second equal-bytes call actually hits the cache")
        rows.append(dict(case=label, role=role, raw_base64=base64.b64encode(raw).decode(),
                         count=count, original=old, derived_miss_or_hit=first, derived_hit=second,
                         cache_hits_added=ending["parsers"][tag]["hits"]-start["parsers"][tag]["hits"]))
    for label, raw in curated:
        for count in counts:
            compare(label + ":count:" + repr(count), "join3470", raw, count)
        compare(label, "guard_relations", raw, None)
    for byte in range(256):
        raw = function(b"a", bytes([byte])+b"\n")
        for role in D.BASES:
            compare("every-single-body-byte-" + str(byte), role, raw, None)

    extra = []
    for role in D.BASES:
        M = derived[role]
        call = M.functions if role == "join3470" else M.funcs
        first = call(a+b)
        expected = list(first.items())
        first["a"] = b"changed"
        del first["b"]
        first["b"] = []
        first.clear()
        second = call(bytes(bytearray(a+b)))
        third = call(a+b)
        need(first is not second and second is not third
             and list(second.items()) == list(third.items()) == expected,
             "fresh mutable outer dicts cannot corrupt cached immutable records")
        extra.append(dict(case="fresh-dict-after-mutation-" + role, passed=True, ordered_names=list(second)))
        for kind in ("bytearray", "memoryview"):
            buffer = bytearray(a)
            raw = buffer if kind == "bytearray" else memoryview(buffer)
            prior = cache.statistics()
            before_value = outcome(original[role], role, raw)
            need(outcome(M, role, raw) == before_value, "mutable input original behavior")
            buffer[3] = ord("z")
            after_value = outcome(original[role], role, raw)
            need(outcome(M, role, raw) == after_value and after_value != before_value,
                 "mutated non-exact-bytes input rescanned")
            now = bounds(cache)
            tag = C.JOIN_TAG if role == "join3470" else C.GUARD_TAG
            need(now["parsers"][tag]["hits"] == prior["parsers"][tag]["hits"]
                 and now["parsers"][tag]["scans"] == prior["parsers"][tag]["scans"] + 2,
                 "mutable inputs bypass retained records")
            extra.append(dict(case=kind+"-bypass-"+role, passed=True, before=before_value, after=after_value))
        for raw in (None, "not bytes", [], 42):
            need(outcome(original[role], role, raw) == outcome(M, role, raw),
                 "original non-buffer exception retained")
            extra.append(dict(case="non-buffer-"+role+"-"+type(raw).__name__, passed=True))

    def model(role, own_cache, suffix):
        basis = D.BASES[role]
        return D.load_derived(payload["basis/"+basis["filename"]], HERE/"basis"/basis["filename"],
                              role, own_cache, "_finite_cache_"+role+"_"+suffix)[0]
    for limits in [
        dict(max_entries=0), dict(max_records=0), dict(max_payload_bytes=1),
        dict(max_entries=1), dict(max_records=1), dict(max_payload_bytes=2*len(a)+1)
    ]:
        own = C.MatchCache(**limits)
        models = {role:model(role, own, str(len(extra))) for role in D.BASES}
        for raw in (a, b, a+b, b+a, a):
            for role in D.BASES:
                need(outcome(original[role], role, raw) == outcome(models[role], role, raw),
                     "eviction and oversized data only affect cache retention")
                bounds(own)
        extra.append(dict(case="capacity-"+repr(limits), passed=True, statistics=bounds(own)))
    own = C.MatchCache(max_entries=1)
    own_model = model("join3470", own, "lru")
    for raw in (a, b, a):
        need(outcome(original["join3470"], "join3470", raw) == outcome(own_model, "join3470", raw),
             "LRU full parse equivalence")
    need(own.statistics()["parsers"][C.JOIN_TAG]["scans"] == 3, "LRU eviction actually rescans")
    own.clear()
    need(own.statistics()["retained"] == dict(entries=0,payload_bytes=0,records=0), "clear drops every retained entry")
    extra.append(dict(case="lru-and-clear", passed=True, statistics=bounds(own)))
    probe = C.MatchCache()
    scans = []
    def exact_scan():
        scans.append(True)
        return ((m[0],m[1]) for m in original["join3470"].FUNCTION.finditer(a))
    returned = probe.matches(C.JOIN_TAG, a, exact_scan)
    returned.clear()
    again = probe.matches(C.JOIN_TAG, bytes(bytearray(a)), exact_scan)
    need(again and len(scans) == 1, "fresh returned match list cannot mutate cache")
    stats = probe.statistics()
    stats["retained"]["entries"] = 999
    need(probe.statistics()["retained"]["entries"] == 1, "statistics returns fresh dictionaries")
    extra.append(dict(case="match-list-and-statistics-isolation", passed=True))

    scanner_errors = []
    failed_cache = C.MatchCache()
    def failing_scan():
        yield (a, b"a")
        raise RuntimeError("finite scanner failure")
    for index in range(2):
        try:
            failed_cache.matches(C.JOIN_TAG, a, failing_scan)
        except RuntimeError as error:
            scanner_errors.append(dict(call=index, type=type(error).__name__, message=str(error)))
        else:
            raise AssertionError("scanner exception accepted")
    need(failed_cache.statistics()["retained"]["entries"] == 0
         and failed_cache.statistics()["parsers"][C.JOIN_TAG]["scans"] == 2,
         "partial scanner failure is not cached")

    rejections = []
    attempts = []
    for role, basis in D.BASES.items():
        raw = payload["basis/"+basis["filename"]]
        attempts += [
            ("changed-whole-source-"+role, lambda raw=raw,role=role:D.derive(raw+b"\n",role)),
            ("changed-derived-source-"+role, lambda raw=raw,role=role:D.inverse(candidates[role]+b"\n",raw,role)),
        ]
    attempts.append(("unknown-parser-role",lambda:D.derive(payload["basis/join3470.py"],"unknown")))
    for name in ("max_payload_bytes","max_entries","max_records"):
        for bad in (-1, True, 1.0):
            attempts.append(("invalid-limit-"+name+"-"+repr(bad),lambda name=name,bad=bad:C.MatchCache(**{name:bad})))
    attempts += [("unknown-cache-tag",lambda:C.MatchCache().matches("unknown",a,exact_scan)),
                 ("noncallable-scanner",lambda:C.MatchCache().matches(C.JOIN_TAG,a,None)),
                 ("mutable-scanner-record",lambda:C.MatchCache().matches(C.JOIN_TAG,a,lambda:[(bytearray(a),b"a")]))]
    for label, attempt in attempts:
        try:
            attempt()
        except (AssertionError, ValueError) as error:
            rejections.append(dict(case=label, type=type(error).__name__, message=str(error)))
        else:
            raise AssertionError("source/API mutation accepted: "+label)
    _, after = S.bootstrap(args.expected_inputs_sha256)
    need(before == after, "complete fixed input bytes and identities unchanged")
    report = dict(
        schema="heptatorch.noalias3485.pure-parser-cache-finite-controls.v1",
        status="PASS_FINITE_ORIGINAL_PARSER_VALUE_ORDER_AND_ACTIVE_GUARD_EQUIVALENCE_ONLY",
        inputs_before=before, inputs_after=after, source_derivations=proofs,
        differential_cases=rows, accepted=sum(r["original"]["outcome"]["returned"] for r in rows),
        rejected=sum(not r["original"]["outcome"]["returned"] for r in rows),
        additional_controls=extra, scanner_exceptions=scanner_errors, source_and_api_rejections=rejections,
        final_cache_statistics=bounds(cache),
        original_complete_parser_functions_executed=True, full_reader_executed=False,
        full_current_source_parsed=False, compiler_executed=False,native_executed=False,Torch_executed=False,
        performance_qualified=False,runtime_qualified=False,
        equivalence_boundary="fixed single-threaded regex globals and normal bytes/content/order observations, not arbitrary object identity, monkeypatching or resource-failure timing")
    for role,basis in D.BASES.items():
        S.save(args.output/basis["filename"],candidates[role])
    S.save(args.output/"report.json",report)
    print(json.dumps(dict(status=report["status"],differential_cases=len(rows),accepted=report["accepted"],
                          rejected=report["rejected"],additional_controls=len(extra),
                          source_and_api_rejections=len(rejections)),sort_keys=True))
    return 0

def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument("--expected-inputs-sha256",required=True)
    parser.add_argument("--output",type=Path,required=True)
    return run(parser.parse_args())

if __name__=="__main__":
    raise SystemExit(main())
