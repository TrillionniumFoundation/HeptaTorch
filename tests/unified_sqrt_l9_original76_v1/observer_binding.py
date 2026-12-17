"""Reconstruct the exact existing explicit-grad_fn adapter and bind every executed reader."""
import hashlib,importlib.util,json
from pathlib import Path
from binding import require,sha
ROOT=Path('/data/heptatorch-26f138-original35-remaining-source-v1/repository')
ADAPTER="tools/current_runtime/integrated_activation1177_gradfn_mode/observer_adapter.py"
ADAPTER_SHA="de17ccab84ee8367f9e0936b874c87da3ac02a9e3140d5bf0c066aa462331432"
def load_adapter(inputs):
    path=ROOT/ADAPTER;raw=inputs.bind(path,ADAPTER_SHA)
    spec=importlib.util.spec_from_file_location("fixed_existing_explicit_gradfn_adapter",path)
    module=importlib.util.module_from_spec(spec)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    return module
def originals(inputs,adapter,directory):
    return {role:inputs.bind(
        ROOT/"tests/differentiable_view_native_review/replay_direct_view14.py" if role=="support"
        else directory/"frozen"/name,pin)
        for role,(name,pin,_) in adapter.PINS.items()}
def verify_executed(directory,inputs):
    adapter=load_adapter(inputs);original=originals(inputs,adapter,directory)
    destination=directory/"explicit-gradfn-observers";target=destination/"frozen"
    readers={};derived={}
    for role in ("support","view14","view26","scalar32","input4"):
        raw,proof=adapter.derive(role,original[role],readers.get("support",{}).get("derived_sha256"))
        name=adapter.PINS[role][0]
        require(inputs.bind(destination/name)==raw and inputs.bind(destination/"original"/name)==original[role],
                "all five complete executed readers and unchanged originals")
        adapter.verify_generated(role,original[role],raw,proof,readers.get("support",{}).get("derived_sha256"))
        readers[role]=proof;derived[role]=raw
    proof=dict(schema="heptatorch.original76.explicit-gradfn-observer.v1",suite_order=["view26","scalar32","view14","input4"],
        original_case_denominators=[26,32,14,4],opcode=13,mode_word_index=2,metadata_mode=0,grad_fn_mode=1,
        readers=readers,comparisons_and_expectations_byte_unchanged=True,complete_original_file_inverse=True,
        metadata804_gate_modified=False,native_executed=False,original76_requires_fresh_execution=True)
    derivation=inputs.bind(destination/"derivation.json")
    require(json.loads(derivation)==proof,"complete existing adapter derivation report")
    original_configuration=json.loads(inputs.bind(directory/"frozen/configuration.json"))
    cfg=json.loads(json.dumps(original_configuration))
    cfg["fixed_dependencies"]["replay_direct_view14.py"]["sha256"]=readers["support"]["derived_sha256"]
    if "bytes" in cfg["fixed_dependencies"]["replay_direct_view14.py"]:
        cfg["fixed_dependencies"]["replay_direct_view14.py"]["bytes"]=len(derived["support"])
    changed={adapter.PINS[k][0]:derived[k] for k in adapter.PINS if k!="support"}
    expected={}
    for path in sorted((directory/"frozen").iterdir()):
        require(path.is_file() and not path.is_symlink(),"complete regular original frozen census")
        if path.name=="source-manifest.json":continue
        raw=inputs.bind(path)
        expected[path.name]=changed.get(path.name,raw)
    expected["configuration.json"]=(json.dumps(cfg,sort_keys=True,indent=2)+"\n").encode()
    original_manifest=inputs.bind(directory/"frozen/source-manifest.json")
    expected["original-source-manifest.json"]=original_manifest
    manifest=dict(schema="heptatorch.original76.explicit-gradfn-generated-inputs.v1",
        original_manifest_sha256=sha(original_manifest),derivation_sha256=sha(derivation),
        files={name:dict(bytes=len(raw),sha256=sha(raw)) for name,raw in expected.items()})
    expected["source-manifest.json"]=(json.dumps(manifest,sort_keys=True,indent=2)+"\n").encode()
    require({p.name for p in target.iterdir()}==set(expected),"complete exact executed frozen file population")
    for name,raw in expected.items():
        require(inputs.bind(target/name)==raw,"entire executed frozen file: "+name)
    binding=dict(proof,actual_support=str(destination/adapter.PINS["support"][0]),actual_frozen=str(target),
        original_frozen=str(directory/"frozen"),comparison_reader_transport_calls_modified=True,
        assertions_or_expectations_modified=False)
    require(json.loads(inputs.bind(directory/"explicit-gradfn-source-bindings.json"))==binding,
            "complete actual executed-versus-original observer binding")
    report=json.loads(inputs.bind(directory/"report.json"))
    for suite,original_suite in zip(report["native_suites"],cfg["suites"]):
        argv=suite["argv"]
        require(argv[4]==str(target/original_suite["reader"]),"actual executed original suite with explicit getter")
        if suite["name"]!="view14":
            require(argv[argv.index("--support-reader")+1]==binding["actual_support"],"actual derived support reader")
    return dict(status="PASS_COMPLETE_EXISTING_GRADFN_ADAPTER_AND_EXECUTED_INPUT_INVERSE",
        adapter_sha256=ADAPTER_SHA,original_producer_commit="f08fb9678c61be0d9a4ca536cda6ae8ba4a93de0",
        original_numeric_and_identity_predicates_unchanged=True,complete_reader_inverse=True,
        metadata_only_calls_unchanged=True,explicit_gradfn_calls_mode=1,readers=readers,
        executed_frozen_files={name:dict(bytes=len(raw),sha256=sha(raw)) for name,raw in expected.items()})
