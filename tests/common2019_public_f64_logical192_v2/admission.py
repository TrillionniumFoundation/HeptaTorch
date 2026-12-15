"""Complete current2019 build admission for the frozen public-F64 logical192 reader."""
import hashlib
import json
from pathlib import Path
import re
import sys
import types

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
SOURCE="0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
IMAGE="babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c"
BUILD="1d921763bdf6b848bfb155420547b9466716cfdf7dadbab2a726f1d9b5f9dbae"
RUNNER="8abb8cf8666c859d68038031efa24b426b2cc34a186d13a9905bac263fc868c5"
ORIGINAL_NATIVE_REPORT="83f1c181c02821a1d1730712e10699021171e6b7c2a414375ad347c9fdee1749"
F64_QUALIFIED_REPORT="1b16f4c1207c2f51a18bb4f24afb1375af0e94d4dc4bd12e1be8253852f26853"
F64_PHYSICAL_REPORT="2713cce24d2909effe82b4bdd28ccdcbe21196ee96f8f89e6a74d02f8ec311e7"
LOGICAL_BODIES={
"logical_axis_mask":"b82b7b28d800b8b5cb2c93ddaca944136eb5da1f706ee81de74057e43f9b8e7a",
"logical_dispatch":"e1eb5763786954a08dd96b511e5e7c3e0d7a0b28b5efd4f9c0ad349dde4a1700",
"logical_plan":"525187ad0e06046efc8941152a15c2abcc489ec7794c98efe361e3e908c51dd6",
"logical_reduce":"8cb6670460e8a3026481d9345c4d52a5998c5b9d5fb482df7a0a3820468f1826",
"logical_truth":"eb548563191ba8306bae3292fa3eac8fca576252c5ff86e5da41412b0fde6ebd",
"f64_valid":"4e624c46ae45c50fba95dab06bae626e9fe4136834eb5ceb23194c1c8e07e9d2",
"predicate_layout":"f9a17d456d082508b59798cbc782dd58f418268ede470b6d1fc1e7e71317865f",
"predicate_bits":"0d7aea5376ba7f5c543bb75fef997d8dc51820a526b84390f664e4a712ab78e7",
"predicate_tensor":"e3778e86470d700ebc0cc5b72617fcff0febef374cef98feb7ab23a857401d9e",
}

def require(ok,message):
    if not ok:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def module(path,name,inputs,expected=None):
    path=Path(path).resolve(strict=True)
    raw=inputs.bind(path,expected)
    value=types.ModuleType(name)
    value.__file__=str(path)
    sys.modules[name]=value
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
    return value

def original_inputs(repository,inputs):
    derive=module(HERE/"derive.py","current_public192_complete_source_derivation",inputs)
    proof=derive.verify(repository,inputs)
    # Execute the already frozen original six-to-nine-file derivation, including
    # its exact original view-scope successor. This does not execute the native.
    old=repository/"tests/public_f64_logical"
    original={name:inputs.bind(old/name,pin)for name,pin in derive.PINS.items()}
    deriving=module(old/"derive736.py","current_public192_original_derivation",inputs,derive.PINS["derive736.py"])
    generated,original_proof=deriving.derive(
        {name:original[name]for name in deriving.ORIGINAL_FILES},original["derive736.py"])
    require(set(generated)=={"run736.py","qualify736.py"}and
            all(raw==original[name]for name,raw in generated.items()),
            "the complete original six-file and three-wrapper transition remains exact")
    return proof,original_proof

def complete_build(repository,build,build_sha,inputs):
    repository=Path(repository).resolve(strict=True)
    build=Path(build).resolve(strict=True)
    require(repository==ROOT and build_sha==BUILD and not sys.flags.optimize,
            "one explicit current2019 image and complete unoptimized source admission")
    runner=module(repository/"tests/f64_view/run.py","current_public192_complete_F64_profile",inputs,RUNNER)
    bound,source_proof=runner.profile(repository,build,build_sha,inputs)
    require(bound["functions"]==2019 and bound["units"]==37
            and bound["source_sha256"]==SOURCE and bound["native_sha256"]==IMAGE
            and bound["runtime_qualified"]is False and bound["native_executed"]is False,
            "the fixed complete current reader supplies custody, without numerical PASS transfer")
    artifacts=bound["complete_native_artifacts"]["artifacts"]
    require(type(artifacts)is dict and len(artifacts)==117,
            "all117 independently enumerated native artifacts")
    for name,pin in sorted(artifacts.items()):
        relative=Path(name)
        require(not relative.is_absolute()and relative.parts and ".."not in relative.parts,
                "each complete native artifact has an ordinary relative path")
        raw=inputs.bind(build/relative,pin["sha256"])
        require(len(raw)==pin["bytes"],"every complete native artifact byte is retained")
    raw=inputs.bind(build/"build.json",build_sha)
    actual=json.loads(raw)
    require(actual["source_sha256"]==SOURCE and actual["native_sha256"]==IMAGE
            and actual["functions"]==actual["complete_core_bodies_matched"]==2019
            and actual["units_planned"]==len(actual["units"])==37
            and actual["all_inputs_unchanged"]is True and actual["objects_reused"]is False,
            "unmodified actual build report, never an old-count compatibility facade")
    source=inputs.bind(build/"runtime.hepta",SOURCE)
    old_source=inputs.bind(repository/"original800/runtime.hepta",
        "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c")
    pattern=rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n"
    bodies={m[1].decode():m[0]for m in re.finditer(pattern,source,re.M)}
    previous={m[1].decode():m[0]for m in re.finditer(pattern,old_source,re.M)}
    for name,pin in LOGICAL_BODIES.items():
        require(bodies[name]==previous[name]and sha(bodies[name])==pin,
                "complete unchanged logical observer core body: "+name)
    return actual,bound,source_proof,runner

def companions(args,inputs,runner,wire):
    """Purely reapply unchanged original188 mutation/lifetime companions174/175/176."""
    ref=Path(args.f64_view_reference).resolve(strict=True)
    execution=Path(args.f64_view_reference_execution).resolve(strict=True)
    require(ref.name=="reference"and execution.name=="reference-execution"and
            ref.parent==execution.parent,"complete original view reference/execution siblings")
    old_output=ref.parent
    prior=json.loads(inputs.bind(old_output/"report.json",ORIGINAL_NATIVE_REPORT))
    require(prior["status"]=="FAIL"and prior["failures"]==["packet-controls"]
            and prior["source_sha256"]==SOURCE and prior["native_sha256"]==IMAGE
            and len(prior["results"])==1175,"actual whole original failed run remains failed")
    original,families,plans=runner.references(ref,execution,inputs)
    results=[]
    for index in (174,175,176):
        name="case-%03d"%index
        selected=[p for p in plans if p[0]==name]
        recorded=[r for r in prior["results"]if r["name"]==name]
        require(len(selected)==len(recorded)==1 and recorded[0]["status"]=="PASS",
                "each original lifetime companion actually completed before reuse")
        replayed=runner.execute_plan(args.build_directory,old_output,selected[0],wire,inputs,True)
        require(replayed==recorded[0],"complete original mutation/owner/lifetime companion pure replay")
        results.append(dict(index=index,name=name,record_sha256=sha(json.dumps(recorded[0],sort_keys=True,separators=(",",":")).encode()),
                            frames=replayed["finish"]["frames"],checks=replayed["checks"]))
    return dict(original_indices=[174,175,176],whole_original1124_gate_reexecuted=False,
                actual_native_execution_reused=True,all_three_full_physical_replays_equal=True,
                source_sha256=SOURCE,native_sha256=IMAGE,results=results)

def admit(args,inputs,run):
    require(args.repository==ROOT and run.ROOT==ROOT and
            Path(run.__file__).resolve()==HERE/"run2019.py",
            "current source, generated entry and actual repository identities")
    source_relation,original_relation=original_inputs(ROOT,inputs)
    inputs.bind(Path(run.__file__).resolve())
    inputs.bind(ROOT/"tests/differentiable_view_native_review/protocol.py",run.native.PROTOCOL_SHA)
    inputs.bind(ROOT/"tests/differentiable_view_native_review/owner_client.py",
        "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b")
    cold=run.common.Inputs()
    actual,bound,source_proof,runner=complete_build(ROOT,args.build_directory,args.expected_build_sha256,cold)
    require(len(cold.records)>117 and cold.recheck()==[],
            "all complete117 artifacts plus every actual current source/candidate/build input")
    for path,identity in cold.records.items():
        inputs.bind(Path(path),identity["sha256"])
        require(inputs.records[path]==identity,"every independent full cold input identity")
    reference,execution=run.admit_reference(args,inputs)
    args.current_actual_build=actual
    args.current_admission=dict(source_relation=source_relation,
        original_source_derivation=original_relation,complete_current_build=bound,
        complete_source_inverse=source_proof,logical_body_pins=LOGICAL_BODIES,
        exact_cold_input_count=len(cold.records),complete_actual_native_artifacts=117,
        actual_build_report_unmodified=True,original192_numerical_qualification_transferred=False)
    # The original required-group coordinator expected three separately executed
    # view companions. Re-read their actual frames and every old Owner predicate.
    context=module(HERE/"reference_context.py","current_public192_actual_reference_context",inputs)
    with context.actual_reference(ROOT,inputs) as (actual_reference_runner,reference_source_relation):
        args.reference_repository=context.REFERENCE_ROOT
        binding=module(HERE/"legacy_binding2019.py","current_public192_complete_view_binding",inputs)
        args.f64_view_successor=binding.from_arguments(args,inputs)
        args.current_admission["view_lifetime_companions"]=companions(
            args,inputs,actual_reference_runner,run.native.load_wire(ROOT))
    require(reference_source_relation["all_scoped_module_objects_restored"] is True,
            "complete reference/current module isolation and restoration")
    args.current_admission["actual_reference_source_relation"]=reference_source_relation
    require(inputs.recheck()==[],"all complete current/reference/companion inputs remain exact")
    return actual,reference,execution,dict(cold.records)
