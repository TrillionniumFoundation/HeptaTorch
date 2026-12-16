#!/usr/bin/env python3
"""Complete source inverses and executable interface preflight; never a native qualification."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import struct
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORE = ROOT / "tools/current_runtime/public_dtype_arguments_v1"
BUILD = ROOT / "tools/current_runtime/public_dtype_argument_runtime_v1/build.py"
BRIDGE = ROOT / "tools/public_dtype_bridge_v1/bridge.py"
FILES = ("parent.py","cases.py","caller.c","loader.py","controls.py","capture.py",
         "compare.py","readback.py","host_adapter.py","check.py")
LEDGER_SHA = "d13c9a0419de49c8e229b0f216ba2e2ca82f1695c682ec94d1fa0db29e342ff7"


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False)


def module(path,raw,name):
    spec = importlib.util.spec_from_file_location(name,path)
    result = importlib.util.module_from_spec(spec)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),result.__dict__)
    need(Path(path).read_bytes() == raw,"complete source stable while definitions are loaded")
    return result


def definition(raw,name):
    selected = [node for node in ast.parse(raw).body
        if isinstance(node,(ast.FunctionDef,ast.ClassDef)) and node.name == name]
    need(len(selected) == 1,"one complete named source definition: "+name)
    node = selected[0]
    return b"".join(raw.splitlines(keepends=True)[node.lineno-1:node.end_lineno])


def inverse(original,edits):
    current,positions = original,[]
    for edit in edits:
        old,new = edit["before"].encode(),edit["after"].encode()
        need(current.count(old) == 1,"one exact complete source edit")
        at = current.index(old)
        positions.append(at)
        current = current[:at]+new+current[at+len(old):]
    reverse = current
    for edit,at in reversed(list(zip(edits,positions))):
        old,new = edit["before"].encode(),edit["after"].encode()
        need(reverse[at:at+len(new)] == new,"complete positioned inverse")
        reverse = reverse[:at]+old+reverse[at+len(new):]
    need(reverse == original,"entire original file recovered without projection")
    return current


def source_bridge_controls(bridge,cases):
    """Synthetic host-interface checks only: no library or Torch is loaded."""
    class Probe:
        def __init__(self):
            self.calls = []
        def call(self,symbol,*args):
            self.calls.append((symbol,args))
            if symbol == 2:
                return cases.binding_expected(args)
            if symbol == 3:
                return cases.keyword_expected(*args)
            need(symbol == 4,"only the three argument exports in synthetic source controls")
            bound,error,mode = args
            if error:
                return error
            left,right = bound & 255,(bound>>8)&255
            if mode or left == 129 or right == 129:
                return (9<<32)|(bound & 0xffffffff)
            return 0
    probe = Probe()
    def can_cast(*args,**kwargs):
        return bridge._entry(probe,0,can_cast,args,kwargs)
    accepted = []
    def refusal(label,args,kwargs,text,calls):
        probe.calls.clear()
        try:
            can_cast(*args,**kwargs)
        except TypeError as error:
            need(str(error) == text and len(probe.calls) == calls,
                 "complete synthetic parser error/ordering: "+label)
        else:
            raise ValueError("synthetic parser control accepted: "+label)
        accepted.append(label)
    value = bridge._VALUES[6]
    refusal("excessive-arity",(value,value,value),{},"can_cast() takes 2 positional arguments but 3 were given",1)
    refusal("missing-both",(),{},"can_cast() missing 2 required positional argument: \"from_\", \"to\"",2)
    refusal("missing-second",(value,),{},"can_cast() missing 1 required positional arguments: \"to\"",3)
    refusal("invalid-first",(None,value),{},"can_cast(): argument 'from_' (position 1) must be torch.dtype, not NoneType",2)
    refusal("dtype-class-positional",(bridge.dtype,value),{},
        "can_cast(): argument 'from_' (position 1) must be torch.dtype, not type",2)
    refusal("dtype-class-keyword",(),{"from_":value,"to":bridge.dtype},
        "can_cast(): argument 'to' must be torch.dtype, not type",3)
    refusal("duplicate-first",(value,value),{"from_":value},"can_cast() got multiple values for argument 'from_'",5)
    refusal("unknown-key",(value,value),{"unknown":value},"can_cast() got an unexpected keyword argument 'unknown'",5)
    class Callback:
        @classmethod
        def __torch_function__(cls,func,types,args,kwargs=None):
            need(func is can_cast and types == (cls,) and kwargs == {},
                 "actual synthetic Python callback receives the complete unchanged call objects")
            return ("callback",args)
    item = Callback()
    probe.calls.clear()
    need(can_cast(item,value) == ("callback",(item,value)) and len(probe.calls) == 4,
         "native-dispatch status preserves host callback arguments")
    accepted.append("object-callback")
    class Mode(bridge.TorchFunctionMode):
        def __torch_function__(self,func,types,args,kwargs=None):
            need(types == () and not bridge._stack(),"mode is popped during its actual callback")
            return "mode"
    with Mode():
        need(can_cast(value,value) == "mode","synthetic mode dispatch")
    need(bridge._stack() == [] and bridge._TLS.disabled == 0,"full synthetic host state restored")
    accepted.append("mode-lifetime")
    need(len(accepted) == 10,"all original eight host interface controls and two dtype-class refusals")
    return accepted


def metaclass_evidence(read,ledger):
    """Read the confirmed historical mismatch; never relax a live comparison."""
    evidence = ledger["confirmed_metaclass_evidence"]
    need(evidence["diagnostic_run"] == 49810039768
         and evidence["diagnostic_job"] == 153464357944
         and evidence["diagnostic_head"] == "d3c66b47caf2ed41819b171597a0c0c0f56f5f0f"
         and evidence["original_failed_run"] == 49802957356
         and evidence["original_failure_reclassified"] is False,
         "exact actual saved-data diagnostic and unchanged original failure")
    paths = evidence["files"]
    need(set(paths) == {"log","jobs","records"} and len(set(paths.values())) == 3,
         "three complete historical evidence files")
    raw = {key:read(ROOT / path,ledger["current"][path]) for key,path in paths.items()}
    records_file,jobs = json.loads(raw["records"]),json.loads(raw["jobs"])
    parsed = []
    for line in raw["log"].decode("utf-8-sig").splitlines():
        payload = re.sub(r"^\d{4}-\d\d-\d\dT[^\s]+\s+","",line)
        if payload.startswith("{"):
            parsed.append(json.loads(payload))
    need(records_file == dict(schema="heptatorch.public-dtype.metaclass-mismatch-evidence.v1",
         diagnostic_run=49810039768,diagnostic_job=153464357944,
         source_log=identity(raw["log"]),records=parsed) and len(parsed) == 20,
         "every complete JSON record is losslessly derived from the entire retained job log")
    need(jobs["total_count"] == len(jobs["jobs"]) == 1,
         "one actual saved-data diagnostic job")
    job = jobs["jobs"][0]
    need(job["id"] == 153464357944 and job["run_id"] == 49810039768
         and job["head_sha"] == evidence["diagnostic_head"]
         and job["status"] == "completed" and job["conclusion"] == "success"
         and len(job["steps"]) == 8
         and all(step["status"] == "completed" and step["conclusion"] == "success"
                 for step in job["steps"]),
         "complete successful diagnostic job and every original step")
    indices = list(range(29856,29864))+list(range(29984,29992))
    need(evidence["all_mismatch_indices"] == indices
         and parsed[0] == dict(actual_Torch_executed=False,native_executed=False,sources=17,
             status="PASS_FIXED_DIAGNOSTIC_SOURCES_AND_TWO_COMPLETE_HELPER_INVERSES")
         and parsed[1] == dict(actual_native_trace_calls=361866,actual_public_rows=30186,
             all_mismatch_indices=indices,cold="first",event="ALL_ARCHIVED_PUBLIC_ROWS_COMPARED",
             failures_by_predicate={"compare.outcome":16},global_trace_rejections=[],mismatch_count=16),
         "complete30186 rows and361866 recorded calls have exactly16 outcome-only failures")
    historical = []
    trace_calls = 0
    for index,record in zip(indices,parsed[2:18]):
        need(set(record) == {"event","data"} and record["event"] == "COMPLETE_GENUINE_MISMATCH",
             "one complete genuine historical mismatch record")
        row = record["data"]
        actual,reference = row["complete_actual"],row["complete_reference"]
        recipe = reference["recipe"]
        need(row["index"] == recipe["index"] == index and row["cold"] == "first"
             and recipe["kind"] == "bad-value"
             and recipe["function"] == ("can_cast" if index < 29984 else "promote_types")
             and ((recipe["left"] == "bad:dtype-class" and recipe["right"] == "dtype:int64")
                  or (recipe["left"] == "dtype:float32" and recipe["right"] == "bad:dtype-class")),
             "the original invalid dtype-class recipes are retained in order")
        left_bad = recipe["left"] == "bad:dtype-class"
        position = 1 if left_bad else 2
        names = ("from_","to") if recipe["function"] == "can_cast" else ("type1","type2")
        positional = recipe["form"] == "positional" or (left_bad and recipe["form"] == "mixed")
        suffix = (" (position "+str(position)+")") if positional else ""
        message = (recipe["function"]+"(): argument '"+names[position-1]+"'"+suffix+
                   " must be torch.dtype, not type")
        historical_message = message[:-4]+"_DTypeMeta"
        reference_outcome = dict(kind="raised",exception=dict(module="builtins",name="TypeError",
            message=message,args=[dict(kind="str",value=message)]))
        actual_outcome = dict(kind="raised",exception=dict(module="builtins",name="TypeError",
            message=historical_message,args=[dict(kind="str",value=historical_message)]))
        need(reference["outcome"] == reference_outcome
             and actual["outcome"] == actual_outcome
             and reference["actual_torch_executed"] is True and reference["native_executed"] is False
             and actual["actual_torch_executed"] is False and actual["native_executed"] is True,
             "both complete literal TypeError records and their original execution attribution")
        extent = actual["native_trace_extent"]
        historical_actual = dict(reference,actual_torch_executed=False,native_executed=True,
            native_trace_extent=extent,outcome=actual_outcome)
        need(canonical(actual) == canonical(historical_actual)
             and row["rejected_predicates"] == [dict(predicate="compare.outcome",
                exception_type="ValueError",
                message="complete actual public value or literal exception differs from frozen Torch")]
             and row["all_differing_native_calls"] == [],
             "no other complete public row field or native call differs in the saved failure")
        words = row["complete_expected_trace_words"]
        need(words == row["complete_actual_trace_words_at_expected_interval"]
             == row["complete_actual_declared_interval_words"]
             and set(extent) == {"first","after"}
             and extent["after"]-extent["first"] == len(words) == (10 if left_bad else 11)
             and all(len(call) == 11 and call[0] == index and call[1] == extent["first"]+offset
                 and all(type(word) is int and 0 <= word < 2**64 for word in call)
                 for offset,call in enumerate(words)),
             "every complete native trace word and original interval boundary is retained")
        trace = b"".join(struct.pack("<11Q",*call) for call in words)
        status = (19 if positional else 20) if left_bad else (21 if positional else 22)
        need(trace.hex() == row["raw_trace_actual_declared_interval_hex"]
             == row["raw_trace_expected_interval_hex"]
             and any(call[-1] == status << 32 for call in words),
             "both entire raw intervals and the original native argument-error status agree")
        trace_calls += len(words)
        historical.append(dict(index=index,native_type_error_status=status,trace_calls=len(words),
            reference_outcome=reference_outcome,actual_failed_outcome=actual_outcome))
    need(trace_calls == 168
         and parsed[18] == dict(actual_Torch_executed=False,actual_reference_rows=30186,
             all_mismatch_indices={"first":indices},completed_cold_populations=["first"],
             native_executed=False,original_verdict="FAIL_COMPLETE_PUBLIC_DTYPE_ARGUMENT_RUNTIME",
             retained_code_executed=False,status="PASS_COMPLETE_FAILED_ARTIFACT_AND_ALL_ROW_DIAGNOSTICS",
             total_mismatches=16)
         and parsed[19] == dict(original_verdict="FAIL_COMPLETE_PUBLIC_DTYPE_ARGUMENT_RUNTIME",
             populations=[dict(cases=30186,cold="first",indices=indices,mismatches=16,trace_calls=361866)],
             status="PASS_COMPLETE_FAILED_ARTIFACT_AND_ALL_ROW_DIAGNOSTICS"),
         "the diagnostic enumerates the complete first cold and never changes the failed runtime verdict")
    return dict(status="PASS_COMPLETE_CONFIRMED_DTYPE_CLASS_DIAGNOSTIC_DATA_ONLY",
        whole_files={key:identity(value) for key,value in raw.items()},
        complete_job_response=jobs,complete_diagnostic_records=parsed,confirmed_rows=historical,
        original_failed_run=49802957356,original_failure_reclassified=False,
        current_runtime_executed=False,current_runtime_qualified=False)


def check(upstream=None):
    inputs = {}
    def read(path,expected=None):
        path = Path(path).resolve(strict=True)
        raw = path.read_bytes()
        fact = identity(raw)
        need(expected is None or all(fact[key] == value for key,value in expected.items()),
             "complete original/current source identity: "+str(path))
        need(str(path) not in inputs or inputs[str(path)] == fact,"whole repeated source remains stable")
        inputs[str(path)] = fact
        return raw
    read(Path(__file__))
    ledger = json.loads(read(HERE / "source-edits.json",dict(sha256=LEDGER_SHA)))
    need(ledger["schema"] == "heptatorch.public-dtype.arguments.runtime-source-inverse.v1",
         "complete explicit runtime source ledger")
    for group in ("current","original","native_sources"):
        for path,fact in ledger[group].items():
            read(ROOT / path,fact)
    corrections = ledger["complete_call_interface_corrections"]
    need(ledger["call_interface_base_commit"] == "9a0a8ec38be630794b43fc5b74333fa7badb7538"
         and len(corrections) == 7,
         "complete frozen source inverse for every existing adapter correction file")
    for path,record in corrections.items():
        original = record["original_text"].encode("utf-8")
        current = read(ROOT / path,record["current"])
        need(identity(original) == record["original"]
             and inverse(original,record["edits"]) == current
             and record["whole_inverse"] is True,
             "every original source byte recovered across the host call-interface correction: "+path)
        for name,fact in record["unchanged_definitions"].items():
            need(definition(original,name) == definition(current,name)
                 and identity(definition(current,name)) == fact,
                 "complete original functional/control predicate unchanged: "+path+"/"+name)
    need(ledger["planned_foreign_calls_per_load"] == 67344
         and ledger["planned_foreign_calls"] == 538752
         and ledger["planned_public_cases"] == 60372
         and ledger["planned_bridge_native_calls"] == 723732,
         "full corrected binding and native trace populations remain explicit")
    checker_inverse_path = HERE / "host-adapter-check-edits.json"
    checker_inverse = json.loads(read(checker_inverse_path))
    original_checker = checker_inverse["original_text"].encode("utf-8")
    need(checker_inverse["schema"] == "heptatorch.public-dtype.host-adapter-check-source-inverse.v1"
         and checker_inverse["base_commit"] == ledger["call_interface_base_commit"]
         and checker_inverse["path"] == Path(__file__).resolve().relative_to(ROOT).as_posix()
         and checker_inverse["original"] == dict(bytes=23063,sha256="f8dfc38e3e6659d1789eb71f968642b7232e8dc7fdd95787abd60f591a8679eb")
         and identity(original_checker) == checker_inverse["original"]
         and checker_inverse["current"] == identity(read(Path(__file__)))
         and inverse(original_checker,checker_inverse["edits"]) == read(Path(__file__))
         and checker_inverse["whole_inverse"] is True,
         "the complete checker correction inverse is independently bound and archived without a hash cycle")
    old_path = ROOT / "tests/public_dtype_shared_linker_v1/check.py"
    old = module(old_path,read(old_path),"argument_complete_original_source_gate")
    inherited = old.check(upstream)
    need(inherited["status"] == "PASS_COMPLETE_PUBLIC_DTYPE_SHARED_SOURCE_ONLY"
         and inherited["current_Python_files"] == 6 and inherited["unchanged_parent_helpers"] == 8
         and len(inherited["source_decoder_controls"]) == 3,
         "entire original shared/SysV/source/controls qualification is still required")
    for path,fact in inherited["inputs"].items():
        read(path,fact)
    need({path.name for path in HERE.glob("*.py")} == {name for name in FILES if name.endswith(".py")}
         and {path.name for path in BUILD.parent.glob("*.py")} == {"build.py"}
         and {path.name for path in BRIDGE.parent.glob("*.py")} == {"bridge.py"}
         and {path.name for path in CORE.glob("*.py")} == {"compose.py"},
         "exact11 runtime Python files and unchanged single core composer")
    direct = {HERE / "capture.py",HERE / "readback.py",HERE / "check.py",BUILD}
    paths = [HERE / name for name in FILES if name.endswith(".py")]+[BUILD,BRIDGE]
    for path in paths:
        raw = read(path)
        tree = ast.parse(raw,filename=str(path))
        compile(raw,str(path),"exec",dont_inherit=True,optimize=0)
        for node in ast.walk(tree):
            if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id == "need":
                need(len(node.args) == 2 and not node.keywords,"every complete precondition includes its reason")
        if path in direct:
            guards = [node for node in tree.body if isinstance(node,ast.If)
                and ast.dump(node.test) == ast.dump(ast.parse("__name__ == '__main__'",mode="eval").body)]
            need(len(guards) == 1 and any(isinstance(node,ast.Call) and isinstance(node.func,ast.Name)
                and node.func.id == "main" for node in ast.walk(guards[0])),
                "every directly executed subprocess invokes its actual main")
    modules = {name:module(HERE / (name+".py"),read(HERE / (name+".py")),
        "argument_source_"+name) for name in ("parent","cases","controls","loader","capture","compare","readback","host_adapter")}
    builder = module(BUILD,read(BUILD),"argument_source_complete_producer")
    bridge = module(BRIDGE,read(BRIDGE),"argument_source_thin_bridge")
    composer = module(CORE / "compose.py",read(CORE / "compose.py"),"argument_native_full_source")
    native_source,native = composer.compose()
    need(native_source == read(CORE / "exports.hepta") and native["current_functions"] == 16
         and native["unchanged_original_functions"] == 12 and native["added_functions"] == 4
         and native["complete_original_inverse"] is True,
         "whole original12 HIA functions and exact complete native16 source inverse")
    for path,fact in native["inputs"].items():
        read(path,fact)
    parent,cases,controls,capture = (modules[name] for name in ("parent","cases","controls","capture"))
    parent_inverses = []
    for phase in parent.PHASES:
        scalar,scalar_proof = parent.derive_scalar(phase)
        shared,shared_proof = parent.derive_shared(phase)
        for source,proof,which in ((scalar,scalar_proof,"scalar"),(shared,shared_proof,"shared")):
            original = read(parent.SCALAR if which == "scalar" else parent.SHARED)
            need(identity(source) == proof["receiving"]
                 and inverse(original,proof["edits"]) == source and proof["whole_inverse"] is True,
                 "entire original scalar/shared qualifier recovered at each receipt-only phase")
            ast.parse(source)
            compile(source,str(parent.SCALAR if which == "scalar" else parent.SHARED),"exec",
                    dont_inherit=True,optimize=0)
        parent_inverses.append(shared_proof)
    observed,observation_proof = capture.derive()
    observation = ledger["complete_original_public_observation"]
    original = read(ROOT / observation["path"],observation["original"])
    need(identity(observed) == observation["current"]
         and inverse(original,observation["edits"]) == observed
         and observation_proof["whole_inverse"] is True,
         "complete original30186 recipes, callbacks, ordering and raw observations recovered")
    ast.parse(observed)
    compile(observed,str(capture.REFERENCE),"exec",dont_inherit=True,optimize=0)
    specialized,control_proof = controls.derive()
    need(controls.LEDGER == ledger["original_control_inverse"]
         and inverse(definition(read(controls.ORIGINAL),"refused_objects"),controls.LEDGER["edits"]) == specialized,
         "all41 original malformed-object controls preserve the whole five-symbol object except the target mutation")
    full_shared = read(parent.SHARED)
    for name in ("flat","owned"):
        need(identity(definition(full_shared,name)) == ledger["whole_original_flat_owner_maps"][name],
             "entire original native/Owner reader retained: "+name)
    need(definition(read(ROOT / "tests/public_dtype_shared_linker_v1/cases.py"),"maps") ==
         definition(read(HERE / "loader.py"),"maps")
         and identity(definition(read(HERE / "loader.py"),"maps")) == ledger["whole_original_flat_owner_maps"]["maps"],
         "every complete original map field and line predicate retained")
    marker = b'    need([row["label"] for row in expected["processes"]] == [row[0] for row in targets],'
    end = b'             "complete standalone compiler/linker raw output and original exec/owner receipt")\n'
    start = full_shared.index(marker)
    original_loop = full_shared[start:full_shared.index(end,start)+len(end)]
    need(identity(original_loop) == ledger["complete_original_execution_loop"]
         and read(HERE / "readback.py").count(original_loop) == 1,
         "complete standalone native filter request/argv/Owner/output loop is byte-identical")

    reference,scalar = cases.originals()
    recipes = reference.recipes()
    need(len(recipes) == 30186 and reference.counts(recipes) ==
         dict(pair=29768,**{"bad-value":256,"arity-keywords":26,"mode":56,"override":72,"mode-bad-value":8})
         and len(scalar.requests()) == 6728,
         "all original reference recipes and every original scalar ABI boundary retained")
    raw_controls = cases.raw_controls()
    need(len(raw_controls) == 522 and len({row["label"] for row in raw_controls}) == 522
         and all(row["kind"] == "independent-raw-ABI-control" for row in raw_controls),
         "all independent raw64-bit argument ABI controls")
    synthetic = b"".join(struct.pack("<3Q",phase,index,row["expected"])
        for phase in range(2) for index,row in enumerate(raw_controls))
    need(cases.decode(synthetic,raw_controls) ==
         [[row["expected"] for row in raw_controls]]*2,
         "complete two-load raw argument decoder source-only framing control")
    refused = []
    altered = bytearray(synthetic)
    altered[-1] ^= 1
    for label,raw in (("missing-load",synthetic[:len(synthetic)//2]),
            ("partial-word",synthetic[:-1]),("changed-full-word",bytes(altered))):
        try:
            cases.decode(raw,raw_controls)
        except ValueError:
            refused.append(label)
        else:
            raise ValueError("new source decoder accepted corrupt input: "+label)
    need(len(refused) == 3,"all full raw reader negative controls")
    need(bridge._SYMBOLS == cases.SYMBOLS and bridge._ARITIES == cases.ARITIES == (2,2,7,2,3)
         and [row[:3] for row in bridge._ROWS] == reference.DTYPES
         and len(bridge._VALUES) == 47 and len(bridge._IDS) == 47,
         "complete47 public dtype IDs, names, aliases and five actual ABI signatures")
    host_controls = source_bridge_controls(bridge,cases)
    adapter_source = read(capture.CALL_ADAPTER_SOURCE,capture.CALL_ADAPTER_SOURCE_PIN)
    need(adapter_source == read(modules["host_adapter"].SOURCE)
         and identity(read(BRIDGE)) == capture.BRIDGE_PIN
         and b"#define Py_LIMITED_API 0x030C0000" in adapter_source
         and b"METH_VARARGS | METH_KEYWORDS" in adapter_source
         and b"PyObject_CallFunctionObjArgs(" in adapter_source
         and b"PyInit__heptatorch_dtype_call_adapter" in adapter_source,
         "complete pinned documented CPython host transport and ordinary extension interface")
    need(ledger["scope"]["host_assisted_C_API_infrastructure"] is True
         and ledger["scope"]["pure_HIA_CPython_frontend"] is False,
         "host extension transport never transfers pure-HIA frontend qualification")
    caller = read(HERE / "caller.c").decode()
    need("typedef uint64_t (*function7)(uint64_t,uint64_t,uint64_t,uint64_t,uint64_t,uint64_t,uint64_t);" in caller
         and "dlopen(library,RTLD_LOCAL|RTLD_NOW)" in caller
         and "for (unsigned phase=0;phase<2;++phase)" in caller
         and "memcpy" in caller and "dladdr" in caller and "dlclose(handle)" in caller
         and all(name in caller for name in cases.SYMBOLS),
         "actual typed seven-argument indirect call and five-symbol origin/reload test remain reachable")
    need(builder.BASE == modules["readback"].BASE and builder.BASE_SHA == modules["readback"].BASE_SHA
         and builder.BASE_SHA == identity(read(builder.BASE))["sha256"],
         "producer and pure reader use the same complete original process/input implementation")
    for key in ("integer","flag","field"):
        if key == "integer":
            need(modules["readback"].same({"value":2**64-1,"rows":(1,2)},{"value":2**64-1,"rows":[1,2]})
                 and not modules["readback"].same({"value":2**64-1},{"value":2**64-2}),
                 "JSON comparison retains all exact integers and only canonical tuple/list equivalence")
        elif key == "flag":
            need(not modules["readback"].same({"v":True},{"v":1}),"boolean and integer fields remain distinct")
        else:
            need(not modules["readback"].same({"a":1},{"b":1}),"no source or report field is discarded")
    confirmed_metaclass = metaclass_evidence(read,ledger)
    workflow = workflow_check(read,ledger)
    need("torch" not in sys.modules and not any(name.startswith("torch.") for name in sys.modules),
         "source preflight cannot import or execute Torch")
    for path,fact in inputs.items():
        need(identity(Path(path).read_bytes()) == fact,"all complete source inputs remain unchanged")
    return dict(schema="heptatorch.public-dtype.arguments.runtime-source.v1",
        status="PASS_COMPLETE_NATIVE_ARGUMENT_RUNTIME_SOURCE_ONLY",native=native,
        whole_original_source=inherited,whole_parent_receipt_inverses=parent_inverses,
        complete_observation_inverse=observation_proof,complete_control_inverse=control_proof,
        whole_original_flat_owner_maps=ledger["whole_original_flat_owner_maps"],
        original_execution_loop=ledger["complete_original_execution_loop"],
        current_Python_files=11,actual_export_arities=[2,2,7,2,3],
        raw_ABI_controls=522,source_raw_decoder_controls=refused,synthetic_host_interface_controls=host_controls,
        original_public_recipes=30186,original_scalar_requests=6728,
        complete_call_interface_inverses=len(corrections),
        complete_checker_source_inverse=identity(read(checker_inverse_path)),
        confirmed_metaclass_diagnostic=confirmed_metaclass,
        call_adapter_source=identity(adapter_source),host_assisted_C_API_infrastructure=True,
        host_adapter_compiled=False,host_adapter_executed=False,
        workflow=workflow,inputs=inputs,native_executed=False,Torch_executed=False,
        shared_library_executed=False,public_API_total_qualified=False,
        pure_HIA_CPython_frontend_qualified=False,production_registry_changed=False)


def workflow_check(read,ledger):
    old_path = ROOT / ".github/workflows/hia-public-dtype-shared.yml"
    original = read(old_path,ledger["original"][old_path.relative_to(ROOT).as_posix()])
    edits_path = HERE / "workflow-edits.json"
    edits = json.loads(read(edits_path))
    need(edits["schema"] == "heptatorch.public-dtype.arguments.runtime-workflow-inverse.v1"
         and edits["original"] == identity(original)
         and edits["original_path"] == old_path.relative_to(ROOT).as_posix(),
         "whole original actual shared workflow is a frozen input")
    current = read(ROOT / edits["current_path"])
    need(edits["current"] == identity(current) and inverse(original,edits["edits"]) == current,
         "all new workflow bytes recover the whole original workflow")
    text,old_text = current.decode(),original.decode()
    for variable,count in (("pins",39),("shared_pins",9)):
        pattern = r"^          "+variable+r" = (\{[^\n]+\})$"
        old_rows,new_rows = (re.findall(pattern,value,re.M) for value in (old_text,text))
        need(len(old_rows) == len(new_rows) == 1 and old_rows[0] == new_rows[0]
             and len(json.loads(old_rows[0])) == count,
             "all complete original workflow pins are unchanged: "+variable)
    rows = re.findall(r"^          argument_pins = (\{[^\n]+\})$",text,re.M)
    need(len(rows) == 1,"one complete native argument workflow pin census")
    declared = json.loads(rows[0])
    expected = {path:fact["sha256"] for path,fact in ledger["current"].items()}
    expected.update({path:fact["sha256"] for path,fact in ledger["native_sources"].items()})
    expected["tests/public_dtype_arguments_v1/check.py"] = identity(read(Path(__file__)))["sha256"]
    expected["tests/public_dtype_arguments_v1/source-edits.json"] = identity(read(HERE / "source-edits.json"))["sha256"]
    expected["tests/public_dtype_arguments_v1/host-adapter-check-edits.json"] = identity(
        read(HERE / "host-adapter-check-edits.json"))["sha256"]
    need(declared == expected and len(declared) == 26,"every new actual source, ABI and receiving ledger pin")
    for path,digest in declared.items():
        read(ROOT / path,dict(sha256=digest))
    for label in (
        "Bind all exact source identities and parse every direct Python entry",
        "Bind every new shared source and whole original scalar gate before native execution",
        "Authenticate the entire original30186 ZIP and re-evaluate its complete frozen pure qualifier",
        "First fresh stock native compiler chain and real HIA-linked C11 and C++17 callers",
        "Second independent cold compiler chain and all13456 actual foreign calls again",
        "Re-read every native byte and original raw reference after both cold C and C++ executions",
        "Compile both complete HIA shared linkers and load their outputs through real C and C++ symbols",
        "Read all shared bytes and actual loader lifetimes and repeat the whole original parent gate",
    ):
        selected = [step for step in old_text.split("\n      - name: ") if step.startswith(label+"\n")]
        need(len(selected) == 1 and "\n      - name: "+selected[0] in text,
             "whole original execution/source/private/reader step retained: "+label)
    checkout = text.split("          sparse-checkout: |\n",1)[1].split("\n\n",1)[0]
    checkout_paths = [line.strip().strip("/") for line in checkout.splitlines()]
    archive_lines = re.findall(r"^          includes \+= \[\"workspace/\"\+name for name in (\[[^\n]+\])\]$",text,re.M)
    need(len(archive_lines) == 3,"all original and new complete source archive lists")
    archived = [path for raw in archive_lines for path in json.loads(raw)]
    required = set(ledger["current"])|set(ledger["original"])|set(ledger["native_sources"])|set(declared)|{
        edits["current_path"],edits_path.relative_to(ROOT).as_posix()}
    for variable in ("pins","shared_pins"):
        required.update(json.loads(re.findall(r"^          "+variable+r" = (\{[^\n]+\})$",text,re.M)[0]))
    def covers(path,entries):
        return any(path == entry or path.startswith(entry.rstrip("/")+"/") for entry in entries)
    need(all(covers(path,checkout_paths) and covers(path,archived) for path in required),
         "every exact source and frozen report is both checked out and fully archived")
    for path in ("tools/current_runtime/public_dtype_argument_runtime_v1/build.py",
                 "tests/public_dtype_arguments_v1/check.py","tests/public_dtype_arguments_v1/readback.py"):
        need(text.count(path+" \\") == 1,"one actual executable complete gate: "+path)
    need(text.count('            --output "$RUNNER_TEMP/hia-public-dtype-arguments/application"') == 1
         and text.count('            --application "$RUNNER_TEMP/hia-public-dtype-arguments/application"') == 1
         and text.count('            --output "$RUNNER_TEMP/hia-public-dtype-arguments/qualification.json"') == 1
         and '          includes += ["runner-temp/hia-public-dtype-arguments"]' in text,
         "whole new actual producer, pure reader and retained evidence directory are reachable")
    need(text.count("      - name: Prepare documented CPython host call adapter headers\n") == 1
         and "sudo apt-get install -y --no-install-recommends python3.12-dev" in text,
         "public host extension headers are prepared before both independent adapter compilations")
    return dict(whole_original_inverse=True,workflow=identity(current),
        original_scalar_pins=39,original_shared_pins=9,current_pins=26,
        whole_original_steps=8,required_paths=len(required),
        checkout_and_archive_complete=True,whole_ledger=identity(read(edits_path)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--upstream",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated unoptimized complete source preflight")
    result = check(args.upstream)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(canonical(result)+"\n")
    print(canonical({key:result[key] for key in (
        "status","current_Python_files","raw_ABI_controls","original_public_recipes")}),flush=True)


if __name__ == "__main__":
    main()
