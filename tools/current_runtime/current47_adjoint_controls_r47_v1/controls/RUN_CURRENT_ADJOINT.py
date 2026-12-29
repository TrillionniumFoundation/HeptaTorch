"""Standalone full original Adjoint diagnostic with exact current-source relation.
The parent SOURCE gate must still run and authorize its own complete contract.
"""
import argparse, ast, copy, hashlib, json, os, resource, stat, sys, time, traceback, types, zlib
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):
 need(type(b)is bytes,"complete bytes");return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,expected=None):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute ordinary file")
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link input")
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  z=os.fstat(fd);c=p.lstat()
  need(all(getattr(a,k)==getattr(z,k)==getattr(c,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input")
 finally:os.close(fd)
 if expected is not None:need(pin(b)==ident(expected),"complete byte identity "+str(p))
 return b
def put(p,value):
 b=value if type(value)is bytes else enc(value);p=Path(p)
 need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary independent output")
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"complete durable output readback");return dict(path=str(p),**pin(b))

SOURCE = dict(bytes=46957, sha256="0c91b110f862e81b87ec960c02059ef1b4fbff6b28c102c0c083c23bd03a40d2")

def module(name, raw, path):
    result = types.ModuleType(name)
    result.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), result.__dict__)
    return result

def definitions(raw):
    tree = ast.parse(raw)
    lines = raw.splitlines(keepends=True)
    result = {}
    for item in tree.body:
        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            need(item.name not in result, "unique whole Python definition")
            result[item.name] = b"".join(lines[item.lineno - 1:item.end_lineno])
    return result

def main():
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,
         "isolated strict original Python flags")
    parser = argparse.ArgumentParser()
    parser.add_argument("--request", required=True)
    parser.add_argument("--request-bytes", required=True, type=int)
    parser.add_argument("--request-sha256", required=True)
    args = parser.parse_args()
    request_pin = dict(bytes=args.request_bytes, sha256=args.request_sha256)
    request_raw = read(args.request, request_pin)
    q = json.loads(request_raw)
    need(q["schema"] == "r47.current-adjoint-complete-diagnostic-request.v1"
         and q["ready"] is True and q["full_SOURCE_admission"] is None
         and q["full3043_qualification"] is False, "explicit diagnostic-only request")
    limits = dict(cpu_seconds=30, timeout_seconds=60, memory_max_bytes=2147483648, nice=19)
    need(q["resource"] == limits, "unchanged bounded original-population diagnostic resource contract")
    resource.setrlimit(resource.RLIMIT_CPU, (30, 30))
    resource.setrlimit(resource.RLIMIT_AS, (2147483648, 2147483648))
    self_raw = read(Path(__file__).absolute(), q["controller"])
    source_raw = read(q["original_SOURCE"]["path"], q["original_SOURCE"])
    need(pin(source_raw) == SOURCE, "entire fixed original SOURCE controller")
    own_defs, source_defs = definitions(self_raw), definitions(source_raw)
    original_helpers = {}
    for name in ("need", "pin", "ident", "enc", "read", "put"):
        need(own_defs[name] == source_defs[name], "whole original bootstrap helper " + name)
        original_helpers[name] = pin(source_defs[name])
    Original = module("_complete_original_source_read_put", source_raw, q["original_SOURCE"]["path"])
    need(callable(Original.read) and callable(Original.put) and callable(Original.packed),
         "actual original SOURCE read/put/packed callables")
    for name in ("read", "put", "packed"):
        original_helpers[name] = pin(source_defs[name])
    out = Path(q["output"])
    need(out.is_absolute() and not out.exists()
         and not any(path.is_symlink() for path in (out, *out.parents)), "fresh ordinary diagnostic output")
    out.mkdir(parents=True)
    started, clock, cpu = time.time_ns(), time.monotonic(), time.process_time_ns()
    R = dict(schema="r47.current-adjoint-complete-diagnostic-report.v1", status="STARTING",
             started_ns=started, resource=limits, controller=pin(self_raw), original_SOURCE=SOURCE,
             original_read_put_packed_helpers=original_helpers, full_SOURCE_admission=None,
             full3043_qualification=False, compiler_executed=False, native_executed=False,
             actual_adjoint_model_reexecuted=False, original_population_retained=False,
             source_gate_executed=False, prior_qualification_transferred=False)
    inputs, outputs, phase = {}, {}, "fixed relation inputs"
    def observed_read(path, expected=None):
        raw = Original.read(path, expected)
        key = str(Path(path))
        row = dict(path=key, **pin(raw))
        need(key not in inputs or inputs[key] == row, "all repeated complete input identities")
        inputs[key] = row
        return raw
    def output(name, value, compressed=False):
        row = Original.packed(out / name, value) if compressed else Original.put(out / name, value)
        outputs[name] = row
        return row
    try:
        need(observed_read(Path(__file__).absolute(), q["controller"]) == self_raw,
             "whole independent diagnostic controller")
        need(observed_read(args.request, request_pin) == request_raw, "whole exact diagnostic request")
        need(observed_read(q["original_SOURCE"]["path"], q["original_SOURCE"]) == source_raw,
             "whole original SOURCE read/put source")
        relation_raw = observed_read(q["relation"]["path"], q["relation"])
        Relation = module("_current_complete_adjoint_relation", relation_raw, q["relation"]["path"])
        context = Relation.prepare(observed_read, q["inputs"])
        need(context["request"] == q["inputs"], "entire current relation request retained")
        output("REQUEST.json", request_raw)
        output("DIAGNOSTIC_CONTROLLER.py", self_raw)
        output("ADJOINT_CURRENT_RELATION.py", relation_raw)
        output("CURRENT_ADJOINT_COMPOSED_SPEC.json", context["spec_raw"])
        output("COMPLETE_CURRENT_SOURCE_RELATION.json.zlib", context["source_relation"], True)
        phase = "complete original1115 and legacy745 model"
        AM = module("_unchanged_original_adjoint_model", context["model_raw"], q["inputs"]["original_model"]["path"])
        current = AM.verify(context["runtime_raw"], context["spec_raw"], context["vm_raw"])
        R["actual_adjoint_model_reexecuted"] = True
        need(current["status"] == "PASS_ISOLATED_COMPLEX_VIEW_ADJOINT_SOURCE_MODEL"
             and current["total_controls"] == 1115 and current["legacy_complete_trace_matches"] == 745
             and len(current["mutants"]) == 5 and all(row["detected"] is True for row in current["mutants"]),
             "entire unchanged original Adjoint verifier and population")
        phase = "complete current-to-e09 and e09-to-historical result comparisons"
        normalized, proof = Relation.normalize(current, context)
        historical = copy.deepcopy(normalized)
        old = context["prior_results"]["original"]
        for field in ("runtime", "spec"):
            historical[field] = copy.deepcopy(old[field])
        need(Original.enc(historical) == Original.enc(old),
             "unchanged complete original e09-to-historical result predicate")
        result = dict(current=current, normalized_e09_current=normalized,
                      prior_e09_current=context["prior_results"]["current"],
                      historical_original=old, historical_projection=historical,
                      prior_only_source_identities_changed=context["prior_results"]["only_source_identities_changed"],
                      exact_current_normalized_fields=proof["exact_normalized_fields"],
                      complete_current_to_e09_and_e09_to_historical_equal=True)
        output("COMPLETE_ORIGINAL_ADJOINT_CURRENT_RESULT.json.zlib", result, True)
        output("CURRENT_ADJOINT_RELATION_PROOF.json.zlib", proof, True)
        phase = "all original mutants and independent relation boundaries"
        negatives = Relation.negative_controls(context, current)
        output("RELATION_NEGATIVE_CONTROLS.json", negatives)
        phase = "complete stable original input and output readback"
        final_inputs = []
        for path, row in sorted(inputs.items()):
            raw = Original.read(path, row)
            final_inputs.append(dict(path=path, **pin(raw)))
        need(len(final_inputs) == len(inputs)
             and {row["path"]:row for row in final_inputs} == inputs,
             "every complete input unchanged after the complete original model")
        final_outputs = []
        for name, row in outputs.items():
            physical = row["compressed"] if "compressed" in row else row
            raw = Original.read(physical["path"], physical)
            final_outputs.append(dict(name=name, **dict(path=physical["path"], **pin(raw))))
            if "compressed" in row:
                decoder = zlib.decompressobj()
                decoded = decoder.decompress(raw, row["decoded"]["bytes"] + 1)
                need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,
                     "one whole original output zlib stream")
                decoded += decoder.flush()
                need(pin(decoded) == row["decoded"], "every complete compressed output inverse")
        output("COMPLETE_INPUT_OUTPUT_READBACK.json", dict(
            inputs=final_inputs, outputs=final_outputs, all_inputs_unchanged=True,
            all_outputs_fully_read=True, all_compressed_outputs_fully_decoded=True,
            original_reader=original_helpers["read"], original_writer=original_helpers["put"]))
        R.update(status="PASS_CURRENT_ADJOINT_ORIGINAL1115_LEGACY745_DIAGNOSTIC_ONLY",
                 original_population_retained=True, original_controls=1115,
                 original_legacy_complete_trace_matches=745, original_mutants=5,
                 independent_relation_negatives=17, whole_original_model=Relation.MODEL,
                 whole_original_vm=Relation.VM, current_model_base=pin(context["runtime_raw"]),
                 current_semantic_runtime=pin(context["semantic_raw"]), current_spec=pin(context["spec_raw"]),
                 complete_current_to_e09_result_equal=True, complete_e09_to_historical_result_equal=True,
                 all_inputs_unchanged=True, all_outputs_fully_read=True, complete_outputs=dict(outputs))
    except BaseException as error:
        R.update(status="FAIL_CURRENT_ADJOINT_COMPLETE_DIAGNOSTIC", phase=phase,
                 error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()),
                 complete_outputs=dict(outputs))
    R.update(finished_ns=time.time_ns(), elapsed_seconds=time.monotonic() - clock,
             cpu_nanoseconds=time.process_time_ns() - cpu,
             maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    report = Original.put(out / "REPORT.json", R)
    print(json.dumps(dict(status=R["status"], report=report, full_SOURCE_admission=None), sort_keys=True), flush=True)
    return 0 if R["status"] == "PASS_CURRENT_ADJOINT_ORIGINAL1115_LEGACY745_DIAGNOSTIC_ONLY" else 1

if __name__ == "__main__":
    raise SystemExit(main())
