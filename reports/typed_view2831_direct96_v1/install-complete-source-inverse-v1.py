#!/usr/bin/env python3
"""Install an exactly inverted 2831 image adapter without changing any original case loop."""
import ast,base64,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
BASE=Path("/data/heptatorch-view2831-c10d");ROOT=BASE/"HeptaTorch"
OLD=ROOT/"tests/typed_clone_view_common2765_v1/bounded_reader_v5"
NEW=ROOT/"tests/typed_clone_view2831_v1/bounded_reader_v5"
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(path,value):
    with path.open("x") as f:json.dump(value,f,sort_keys=True,indent=2);f.write("\n")
def load(path,name):
    raw=path.read_bytes();spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    need(path.read_bytes()==raw,"whole producer unchanged during import");return module
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "original isolated unoptimized preparation")
    payload=(BASE/"native96-source-payload-v1.json").read_bytes()
    need(pin(payload)==dict(bytes=76842,sha256="a1129f4e6ace0d172eae501d1e393bcda54e09f48629867cd3d40425d4889c84"),
         "entire declared adapter payload")
    document=json.loads(payload);NEW.mkdir(parents=True,exist_ok=False);proofs={}
    for row in document["files"]:
        original=(OLD/row["name"]).read_bytes();derived=base64.b64decode(row["content_base64"],validate=True)
        need(pin(original)==row["original"] and pin(derived)==row["derived"],"entire frozen original and candidate source")
        text=original.decode()
        for edit in row["edits"]:
            need(text.count(edit["before"])==edit["count"] and edit["after"] not in text,"exact counted source edit")
            text=text.replace(edit["before"],edit["after"])
        need(text.encode()==derived,"every generated candidate source byte")
        recovered=text
        for edit in reversed(row["edits"]):
            need(recovered.count(edit["after"])==edit["count"],"exact complete inverse count")
            recovered=recovered.replace(edit["after"],edit["before"])
        need(recovered.encode()==original,"every complete old source byte independently recovered")
        compile(derived,str(NEW/row["name"]),"exec",dont_inherit=True,optimize=0)
        with (NEW/row["name"]).open("xb") as f:f.write(derived)
        os.chmod(NEW/row["name"],0o644)
        proofs[row["name"]]={k:v for k,v in row.items() if k!="content_base64"}
        proofs[row["name"]]["complete_original_byte_inverse"]=True
    helpers={"basis-normal4-replay.py":dict(bytes=6852,sha256="8f6be73caa5c03f1457ab15f5ed733dfcfaa917f890b68d8c1acb7a72147378f"),
             "complete_report_rows.py":dict(bytes=13049,sha256="7bdac0539984885c1a5a96d632b3dc200ab9e779d0c2e5201b389f5424cd4820")}
    for name,expected in helpers.items():
        raw=(OLD/name).read_bytes();need(pin(raw)==expected,"entire original bounded replay helper")
        with (NEW/name).open("xb") as f:f.write(raw)
        os.chmod(NEW/name,stat.S_IMODE((OLD/name).stat().st_mode))
        need((NEW/name).read_bytes()==(OLD/name).read_bytes(),"whole helper remains byte identical")
    binding=base64.b64decode(document["binding"]["content_base64"],validate=True)
    need(pin(binding)=={k:document["binding"][k] for k in ("bytes","sha256")},"entire full 2831 binder")
    compile(binding,str(NEW.parent/"binding.py"),"exec",dont_inherit=True,optimize=0)
    with (NEW.parent/"binding.py").open("xb") as f:f.write(binding)
    os.chmod(NEW.parent/"binding.py",0o644)
    adapter=load(NEW/"native96_adapter.py","new2831_original96_adapter_preflight")
    original_sources,original=adapter.check_originals()
    generated,native_proof=adapter.native("0"*64)
    need(native_proof["complete_original_case_loop_byte_identical"] is True
         and native_proof["complete_original_owner_extent_and_byte_delta_predicates_byte_identical"] is True
         and native_proof["complete_original_tensor_storage_version_incarnation_and_publication_predicates_byte_identical"] is True
         and native_proof["original_reference_admission_function_byte_identical"] is True,
         "all complete original native96 numerical and Owner loops")
    reader=load(NEW.parent/"binding.py","new2831_full_cold_binding_preflight")
    cold=reader.bind(BASE/"cold-desktop-v1/native/build.json",BASE/"cold-desktop-v1/native/heptatorch")
    need(cold["functions"]==2831 and cold["units"]==54 and cold["external_inputs"]==14
         and len(cold["objects"])==54 and cold["exact_source_reconstructed"]
         and cold["exact_full_artifact_reader"],"complete real new cold inputs and artifacts")
    final=dict(status="PASS_COMPLETE_2831_ORIGINAL96_ADAPTER_SOURCE_AND_BUILD_ONLY",
        schema="heptatorch.typed-view2831.original96-source.v1",source_files=proofs,
        original_source_check=original,original_source_inputs=original_sources,
        native_generated_source=pin(generated),complete_native_source_inverse=native_proof,
        original_bounded_replay_helpers=helpers,full_build_binding=cold,
        all_original_numerical_case_loops_and_owner_predicates_retained=True,
        native_executed=False,Torch_executed=False,prior_numeric_qualification_transferred=False,
        runtime_qualified=False,full_pytorch_rewrite_complete=False)
    save(BASE/"native96-source-and-build-preflight.json",final)
    print(json.dumps({k:final[k] for k in ("status","native_executed","Torch_executed","prior_numeric_qualification_transferred")},sort_keys=True),flush=True)
if __name__=="__main__":main()
