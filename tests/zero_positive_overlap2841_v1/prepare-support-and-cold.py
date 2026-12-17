#!/usr/bin/env python3
from pathlib import Path
import ast,base64,hashlib,importlib.util,json,os,shutil,sys
ROOT=Path("/data/heptatorch-zero-overlap2841-c10d-v1")
OLD=Path("/data/heptatorch-view2831-c10d/original-cold")
def pin(path):
    p=Path(path)
    with p.open("rb") as f:return dict(bytes=p.stat().st_size,sha256=hashlib.file_digest(f,"sha256").hexdigest())
def save(path,data):
    path.write_text(json.dumps(data,sort_keys=True,indent=2)+"\n")
def load(path,name):
    before=pin(path);s=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
    assert before==pin(path);return m
def main():
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    assert shutil.disk_usage(ROOT).free>=25*1024**3
    encoded=ROOT/"upstream/FunctionsManual.cpp"
    before=pin(encoded)
    assert before["sha256"]=="f4a77b4d3692b426fc1a9e8ba822490624ef0487f51f542977cdd7e57565a22c"
    archive=ROOT/"source-preparation-failures";archive.mkdir()
    encoded.rename(archive/"FunctionsManual.cpp.encoded-response.txt")
    raw=base64.b64decode((archive/"FunctionsManual.cpp.encoded-response.txt").read_bytes())
    assert len(raw)==322787 and hashlib.sha256(raw).hexdigest()=="a8603d6309822a3f93fa4fcb5ada05e2f0f7e29a1b96db64fe6f59ce0c730558"
    encoded.write_bytes(raw)
    save(ROOT/"upstream-source-decoding.json",dict(status="PASS_EXACT_OFFICIAL_BASE64_RESPONSE_DECODE",
        original_encoded_response=before,decoded=pin(encoded),original_source_unchanged=True,
        native_executed=False,Torch_executed=False))
    records=json.loads((OLD/"cold-support/actual-inputs.json").read_bytes())
    support_prefix="/tmp/heptatorch-root2776-cli-v1/repo/"
    copies=[]
    for item in records:
        source=OLD/item["snapshot"]
        assert pin(source)=={k:item[k] for k in ["bytes","sha256"]}
        assert source.stat().st_mode&0o7777==item["mode"]
        if item["recorded_path"].startswith(support_prefix):
            target=ROOT/"repo"/item["recorded_path"][len(support_prefix):]
        elif item["sha256"]=="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f":
            target=ROOT/"toolchain/stack-module-compiler"
        elif item["sha256"]=="63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68":
            target=ROOT/"toolchain/stack-linker-session"
        else:continue
        assert not target.exists();target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(source,target);assert pin(target)==pin(source)
        copies.append(dict(source=str(source),target=str(target),**pin(target),mode=target.stat().st_mode&0o7777))
    parent=ROOT/"inputs/parent2831.hepta";parent.parent.mkdir()
    shutil.copy2(OLD/"cold-a-v1/aggregate.hepta",parent)
    assert pin(parent)==dict(bytes=9255978,sha256="b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963")
    shutil.copytree(OLD/"cold-support/original-reader",ROOT/"reader")
    reader=ROOT/"reader/tools/current_runtime/linker_image16_v1/application_reader.py"
    assert pin(reader)["sha256"]=="f91c93b10c2456c5d48a1d82a5aaa09617f0da1e92c9a3a4a0bbfd80d4c6b6a2"
    save(ROOT/"support-materialization.json",dict(status="PASS_COMPLETE_FIXED_SUPPORT_COPY",copies=copies,
        original_manifest=pin(OLD/"cold-support/actual-inputs.json"),parent=pin(parent),
        native_executed=False,Torch_executed=False))
    builder=load(ROOT/"repo/tools/current_runtime/multiple_zero2831_v1/build.py","zero_overlap_original_frozen_builder")
    flags=[sys.executable,"-I","-S","-B"]
    terminal=builder.run([*flags,str(ROOT/"repo/tools/current_runtime/multiple_zero2831_v1/build.py"),
        "--parent",str(parent),"--compiler",str(ROOT/"toolchain/stack-module-compiler"),
        "--linker-image16",str(ROOT/"toolchain/stack-linker-session"),"--repo-root",str(ROOT/"repo"),
        "--output",str(ROOT/"cold-v1")],ROOT/"cold-process-v1",1200)
    binding=load(ROOT/"fixture/binding.py","zero_overlap_complete_original2841_binding")
    full=binding.bind(ROOT/"cold-v1/build.json",ROOT/"cold-v1/native/heptatorch",artifact_reader=reader)
    save(ROOT/"cold-full-binding.json",full)
    save(ROOT/"cold-summary.json",dict(status="PASS_ACTUAL_DESKTOP_MULTIPLE_ZERO2841_COLD_AND_COMPLETE_BINDING",
        source=full["source_sha256"],native=full["native_sha256"],functions=full["functions"],
        objects=full["objects"],native_processes=full["native_processes"],
        complete_outer_build=full["complete_outer_build"],terminal=terminal,
        numerical_tests_executed=False,full_pytorch_rewrite_complete=False))
    print(json.dumps(dict(status="PASS_ACTUAL_DESKTOP_MULTIPLE_ZERO2841_COLD_AND_COMPLETE_BINDING",
        source=full["source_sha256"],native=full["native_sha256"],objects=full["objects"]),sort_keys=True),flush=True)
if __name__=="__main__":main()
