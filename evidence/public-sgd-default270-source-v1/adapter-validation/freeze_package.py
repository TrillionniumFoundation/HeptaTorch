#!/usr/bin/env python3
"""Assemble and statically verify the explicit public-state270 adapter package.

Only complete fixed source generation, AST parsing, and inert client-plan
mechanics run here. No native subprocess, Torch or cold build is invoked.
"""
import argparse
import ast
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
import types

def need(value, rule):
    if not value:
        raise AssertionError(rule)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+"\n").encode()

def load(path, name):
    spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec)
    sys.modules[name]=value
    exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
    return value

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--inputs",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "actual isolated Python source verification")
    root=a.inputs.resolve(strict=True);out=a.output.absolute()
    need(out.parent.resolve(strict=True)==out.parent and not out.exists(),"fresh source-only output")
    original=root/"inputs/source-review"
    old_package=original/"repository/tests/public_sgd_owned_state_v1"
    paths={
      "entry.py":root/"entry.py",
      "archive_adapter.py":root/"archive_adapter.py",
      "owned_plan.py":root/"owned_plan.py",
      "public_sgd_default_consumer.py":original/"default-v2/public_sgd_default_consumer.py",
      "state_binding.py":old_package/"state_binding.py",
      "state_lifecycle.py":old_package/"state_lifecycle.py",
      "stream_capture.py":original/"stream_capture.py",
      "stream_rows.py":original/"stream_rows.py",
      "stream_inputs.py":root/"strict-stream_inputs.py",
      "stream_replay_record.py":original/"stream_replay_record.py",
      "ancestry/pytorch_oracle.parent.py":original/"default-derived-v1/pytorch_oracle.parent.py",
      "ancestry/pytorch_oracle.first.py":original/"default-derived-v1/pytorch_oracle.migrated.py",
      "ancestry/first-oracle-derivation.json":root/"inputs/first-oracle-derivation.json",
      "ancestry/run.py":root/"inputs/archive/run.py",
      "ancestry/admission270.py":root/"inputs/parents/admission270.py",
    }
    frozen_records=root/"frozen57-source-records.json"
    frozen_raw=frozen_records.read_bytes()
    need(pin(frozen_raw)["sha256"]=="5031586b266d8caedc1fd04f7c67cf7a54a057a849a6c53e453cdea83ae6ac52","complete immutable57 source census")
    frozen=json.loads(frozen_raw)
    all_input={str(frozen_records):pin(frozen_raw)}
    for item in frozen["files"]:
        path=original/item["path"];expected={key:item[key]for key in("bytes","sha256","git_blob_sha1")}
        need(pin(path.read_bytes())==expected,"all original source helpers remain whole "+item["path"])
        all_input[str(path)]=expected
    recovery_source=root/"recover_default_three.py"
    need(pin(recovery_source.read_bytes())["sha256"]=="551347d8add7832e4bcc8144313c430a88d30bb986c065825f506547c90c82d3","complete original Program extraction helper")
    all_input[str(recovery_source)]=pin(recovery_source.read_bytes())
    all_input[str(Path(__file__).resolve())]=pin(Path(__file__).read_bytes())
    all_input.update({str(path):pin(path.read_bytes())for path in paths.values()})
    files={name:path.read_bytes()for name,path in paths.items()}
    expected={
      "public_sgd_default_consumer.py":"ee1c256bda9473996848eb3b0ba09a67742823321d1217e1a534466036132992",
      "state_binding.py":"bf3dd06b92950f10c7bdc4045489c6edc814b2f72e84b09e77cb46ae88df8e10",
      "state_lifecycle.py":"d0d1305ce4d6864833f3ce841792ebeeb2c2aa7cad2d6f4d08ad26b7eb819ff4",
      "stream_inputs.py":"c2f734bd07d9d4f7eb0b55cab2e40500f9ce87fcd3ad4ee1208e5cb30a1d0b95",
      "ancestry/first-oracle-derivation.json":"36b4eb4f15a37c343ce71fda6dcf00b1509e8de5f2d4fe125877652b5d9cb9ac",
    }
    for name,wanted in expected.items():need(pin(files[name])["sha256"]==wanted,"fixed full ancestor "+name)
    for name,raw in files.items():
        if name.endswith(".py"):ast.parse(raw,filename=name)
    need(len(files)==15,"complete adapter source population")
    contract=dict(schema="heptatorch.public-state.default270-source.v1",
      candidate_source_sha256="aa030e1fb2bdc341884dc773b2fa417aa162390ad5729e0607bf8244da5f81df",
      scope=dict(original_cases=270,unchanged_consumers=267,migrated_SGD_consumers=3,
        original_steps_each=6,original_SGD_numeric_queries=21,original_SGD_numeric_values=63,
        original_refusals=14,legacy_frames=281,Version_exceptions_allowed=0),
      files={name:pin(raw)for name,raw in sorted(files.items())},
      native_image="ONLY_FROM_SAME_RUN_FORMAL2090_SOURCE_AND_DUAL38_COLD",
      actual_elf=None,actual_native270=None,actual_Torch=None,actual_pure3=None,
      old_public_state283="PRESERVED_HISTORICAL_DIFFERENT_API",
      required_existing_parent_packages=["tests/successor2090_inherited270_v1","tests/successor2090_owned_sgd_v1"],
      separate_prior_diagnostic_batch64866="UNKNOWN_NOT_REPLAYED",
      strict_stream_source_ancestor=dict(git_blob_sha1="1f475d5b7cfcd1a564f3b4c8dfc7372736bbf50b",
        bytes=8951,sha256=expected["stream_inputs.py"]),
      cli_budget=dict(outer_original270_seconds=1800,original_per_frame_seconds=10,
        owned_native_address_bytes=64<<20,minimum_output_free_bytes=512<<20),
      no_default_alias_or_main_ref_change=True)
    files["source-contract.json"]=encode(contract)
    out.mkdir()
    package=out/"package";package.mkdir()
    for name,raw in files.items():
        path=package/name;path.parent.mkdir(parents=True,exist_ok=True)
        with path.open("xb")as f:f.write(raw)
        need(path.read_bytes()==raw,"complete fresh package readback")
    sys.path[:0]=[str(package),str(old_package),str(root)]
    adapter=load(package/"archive_adapter.py","archive_adapter")
    ancestor=json.loads(files["ancestry/first-oracle-derivation.json"])
    oracle,oracle_proof=adapter.derive_oracle(files["ancestry/pytorch_oracle.parent.py"],
                                            files["ancestry/pytorch_oracle.first.py"],ancestor)
    runner,runner_proof=adapter.derive_runner(files["ancestry/run.py"])
    reader,reader_proof=adapter.derive_reader(files["ancestry/admission270.py"])
    generated={"pytorch_oracle.public-state.py":oracle,"run.py":runner,"admission_public270.py":reader}
    for name,raw in generated.items():ast.parse(raw,filename=name)
    # Compile only the complete historical Program and new program factory.
    # Fixed small input words below are inert mechanism fixtures, not oracle data.
    recovery=load(root/"recover_default_three.py","original270_input_mechanism")
    Original,Current=recovery.program_classes(files["ancestry/pytorch_oracle.parent.py"],
                                              files["public_sgd_default_consumer.py"])
    owned_plan=load(package/"owned_plan.py","owned_plan")
    positives=[];negatives=[]
    f32=lambda v:struct.unpack("<f",struct.pack("<f",v))[0]
    for case,dampening,nesterov in zip(owned_plan.CASES,[0.0,f32(.2),0.0],[False,False,True]):
        program=Current()
        def tensor(values,requires=False):
            at=len(program.commands)
            token=program.make(1,1,int(requires),3,0,0,0,0)
            program.blobs[at]=struct.pack("<3f",*values)
            return token
        parameter=tensor([f32(.1),f32(-.3),f32(.9)],True)
        state=tensor([0.0,0.0,0.0])
        for step in range(1,7):
            program.zero(parameter)
            gradient=tensor([.125,-.25,.5])
            program.backward(program.reduce(7,program.binary(3,parameter,gradient)))
            state=program.momentum(parameter,state,step,f32(.03),f32(.9),dampening,f32(.04),nesterov)
            program.read(parameter)
        program.read(state)
        frozen=owned_plan.freeze(program,case)
        rebuilt=owned_plan.restore(json.loads(encode(frozen)))
        need(rebuilt.commands==program.commands and rebuilt.blobs==program.blobs
             and rebuilt.state_steps==program.state_steps and rebuilt.outputs==program.outputs,
             "all original words, blobs, configuration and returned-state links exactly reconstructed")
        positives.append(dict(case=case,client_operations=len(program.commands),steps=6,
                              plan=pin(encode(frozen)),actual_native_or_reference=False))
        bad=copy.deepcopy(frozen);bad["state_steps"][str(sorted(program.state_steps)[1])]["prior_state"]=2
        alterations=[("old-state-reuse",bad)]
        bad=copy.deepcopy(frozen);bad["commands"][7][0]=25;alterations.append(("legacy-wire25",bad))
        bad=copy.deepcopy(frozen);bad["state_steps"][str(sorted(program.state_steps)[0])]["config"]["lr"]=f32(.031)
        alterations.append(("changed-lr-word",bad))
        bad=copy.deepcopy(frozen);bad["outputs"]["01"]=bad["outputs"]["1"]
        alterations.append(("noncanonical-logical-key",bad))
        for label,bad in alterations:
            try:owned_plan.restore(bad)
            except (AssertionError,ValueError,KeyError):negatives.append(dict(case=case,control=label,rejected=True))
            else:raise AssertionError("invalid client plan accepted: "+label)
    for name,p in all_input.items():need(pin(Path(name).read_bytes())==p,"all complete input sources unchanged")
    report=dict(schema="heptatorch.public-state.default270-static.v1",status="PASS_SOURCE_ONLY",
      files={n:pin(r)for n,r in files.items()},generated={n:pin(r)for n,r in generated.items()},
      source_input_records=all_input,positive_client_mechanics=positives,negative_client_mechanics=negatives,
      complete_original_inverse=oracle_proof,whole_runner_inverse=runner_proof,whole_reader_inverse=reader_proof,
      all_python_AST=True,all_original_numerical_blocks_unchanged=True,
      legacy267_entire_physical_loop_unchanged=True,original14_refusals_unchanged=True,
      same_run2090_admission_required=True,actual_same_run_admission_executed=False,
      product_executed=False,Torch_executed=False,original_session64866="UNKNOWN_NOT_REPLAYED",
      runtime_qualification=False)
    for name,raw in generated.items():
        (out/name).write_bytes(raw)
    (out/"complete-static-result.json").write_bytes(encode(report))
    print(json.dumps(dict(status=report["status"],files=len(files),generated=len(generated),
                         positive_mechanics=len(positives),negative_mechanics=len(negatives),
                         actual_native_or_Torch=False),sort_keys=True))

if __name__=="__main__":main()
