#!/usr/bin/env python3
"""Restore fixed reference and original native observation sources; no native/model execution."""
import base64, hashlib, importlib.util, io, json, os, resource, signal, stat, time, zipfile, zlib
from pathlib import Path
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175")
OUT=ROOT/"owner/native-sgd28-49ca-local-v2"
CASE_PIN=(37254,"5128ca6a166dca9287937e4af118f564516bf8caf53e608a11490e1303330aa7")
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def version(p):
    s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1,"regular whole "+str(p))
    return [s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p,want=None):
    a=version(p);b=p.read_bytes();need(a==version(p)and len(b)==a[6],"stable complete "+str(p))
    if want is not None:need(all(pin(b)[k]==v for k,v in want.items()if k in pin(b)),"exact fixed "+str(p))
    return b,a
def enc(x):return(json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def put(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb")as f:f.write(b)
    need(p.read_bytes()==b,"readback "+str(p))
def module(path,name):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
    start=time.monotonic();cpu=time.process_time()
    resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(2<<30,2<<30));signal.alarm(60)
    need(not OUT.exists(),"new native28 execution root");OUT.mkdir()
    inputs=[];copied=[]
    def record(p,want=None,role=None):
        b,v=read(p,want);inputs.append(dict(path=str(p),role=role or p.name,content=pin(b),physical=v));return b
    def copy(src,rel,want=None):
        b=record(src,want);put(OUT/"frozen"/rel,b);copied.append(dict(path=rel,**pin(b)))
        return b
    basis=ROOT/"ci53130452329-v2/complete/native22-preparation/owner-root/observer-basis"
    assets_raw=record(ROOT/"ci53130452329-v2/complete/native22-preparation/inputs/ALL75_ASSETS.json",dict(bytes=2635411,sha256="add5ef9642a69bb57cdccc16b1fc33910bab40fe21aae0ac801a5854c17b6e70"))
    assets=json.loads(assets_raw);need(len(assets["files"])==75,"whole fixed original75")
    index_raw=record(basis/"source-index.json");idx=json.loads(index_raw)
    need(len(idx["files"])==18 and {str(p.relative_to(basis)) for p in basis.rglob("*")if p.is_file()}==set(idx["files"])|{"source-index.json"},"original complete19")
    for rel,want in sorted(idx["files"].items()):
        b=copy(basis/rel,"observer-basis/"+rel,want)
        found=[a for a in assets["files"] if a.get("utf8","").encode()==b and a["bytes"]==len(b) and a["sha256"]==pin(b)["sha256"]]
        need(found,"whole observer source bound to original75 "+rel)
    copy(basis/"source-index.json","observer-basis/source-index.json")
    fr=ROOT/"sgd-finalaf72-public28-v1/frozen"
    cb=copy(fr/"CASES.json","CASES.json",dict(bytes=CASE_PIN[0],sha256=CASE_PIN[1]));cases=json.loads(cb)
    need(len(cases["cases"])==28 and [c["case"]for c in cases["cases"]]==list(range(28)),"all original28")
    ixraw=copy(fr/"REFERENCE_INDEX.json","REFERENCE_INDEX.json",dict(bytes=30257,sha256="094f2af98f4a7b97db263390f02a973d27f0f189637df2a59e8be58e79f9b6b9"))
    part=copy(fr/"REFERENCE_PART000.json","REFERENCE_PART000.json",dict(bytes=126230,sha256="d06566bafffd5dc541f8095d2383d3f9292c8c6d67304fd09b5609d6c50123e5"))
    ix=json.loads(ixraw);pj=json.loads(part);zb=base64.b64decode(pj["content_base64"],validate=True)
    need(pin(zb)==ix["ZIP"] and len(zb)==94313,"whole actual original Torch ZIP")
    z=zipfile.ZipFile(io.BytesIO(zb));need(len(z.infolist())==37 and z.testzip()is None,"all37 reference CRC")
    rows={r["path"]:r for r in ix["members"]};need(set(z.namelist())==set(rows),"whole fixed reference membership")
    for zi in z.infolist():
        b=z.read(zi);want=rows[zi.filename]
        need(all(pin(b)[k]==want[k]for k in pin(b))and zi.CRC==want["zip_crc32"],"entire fixed reference member")
        rawat=zi.header_offset;head=zb[rawat:rawat+30];n=int.from_bytes(head[26:28],"little");e=int.from_bytes(head[28:30],"little")
        compressed=zb[rawat+30+n+e:rawat+30+n+e+zi.compress_size]
        if zi.compress_type==8:
            d=zlib.decompressobj(-15);decoded=d.decompress(compressed);decoded+=d.flush()
            need(d.eof and not d.unused_data and not d.unconsumed_tail and decoded==b,"whole reference raw-DEFLATE EOF")
        else:need(zi.compress_type==0 and compressed==b,"stored original reference")
        put(OUT/"frozen/reference"/zi.filename,b);copied.append(dict(path="reference/"+zi.filename,**pin(b)))
    rr=json.loads(z.read("actual-v1/result/REPORT.json"));term=json.loads(z.read("actual-v1/process/TERMINAL.json"))
    need(rr["status"]=="PASS_ALL_28_ACTUAL_FIXED_TORCH_CASES_ONLY"and len(rr["cases"])==28,"complete actual Torch status")
    need(term["exit_code"]==0 and not term["timed_out"]and term["stdout_EOF"]and term["stderr_EOF"]and term["reaped"]and term["process_group_gone"],"original actual reference termination")
    for i,c in enumerate(cases["cases"]):
        raw=z.read("actual-v1/result/case-%02d.json"%i);ref=json.loads(raw);rp=rr["cases"][i]["report"]
        need(pin(raw)["bytes"]==rp["bytes"]and pin(raw)["sha256"]==rp["sha256"]and ref["exact_source_fixture_spec"]==c,"exact whole reference case")
    copy(ROOT/"sgd-finalaf72-public28-v1/controls/CHECK_PUBLIC_FINAL_AF72.py","ORIGINAL_SOURCE_CASE_WORKER.py")
    copy(ROOT/"sgd-finalaf72-public28-v1/frozen/ORIGINAL_COMPARE_FIXED22_23.py","ORIGINAL_SOURCE_TORCH_COMPARATOR.py")
    copy(ROOT/"ci53130452329-v2/complete/native22-preparation/controls/NATIVE_IO_CAPTURE.py","NATIVE_IO_CAPTURE.py",dict(bytes=7836,sha256="7cba156873f23903e466df5b0d6a82a46813de448aa283c3859a757468d91458"))
    ep=ROOT/"owner/machine49ca21e7-local-v1/ENTRY.py";copy(ep,"ENTRY49.py",dict(bytes=11421,sha256="2cbace49615849dfdac4643d14268eca38c8a70642f5277877535f13cddb9acc"))
    package=ROOT/"source/guarded-fixed-scalar-combination-v1/actual-v2/package"
    E=module(ep,"original_current49_complete_input_reader");loaded=E.load(package)
    need(len(loaded["data"])==113 and loaded["profile"]["source_counts"]==dict(functions=4525,blocks=44599,instructions=210229,units_planned=64),"exact current49 complete113 and count")
    for name,b in sorted(loaded["data"].items()):record(package/name,pin(b),"current49/"+name)
    old=Path("/workspace/scratch/d5c0a953b5f8/heptatorch-local-cp175/original-artifact-18382311829/native/result/cold")
    new=ROOT/"source/native49ca21e7-guarded-fixed89-local-v1/cold"
    image_sets={}
    for label,directory,source_sha,image_size,image_sha,build_sha,functions in [
      ("original6e6",old,"6e6f5e92532f2b72526d09a9d60b9f11d1323ba1d2bb311ebe482f14aa40defd",16719872,"d3c821ac6af1ebfbde2162231463102797cd4876259f1a288d140b4c8265fb45","351f830175c29e96d4429a139242ecb5eff8367de951dc03463e8997cfcb020d",4483),
      ("current49",new,"49ca21e7e9408395fd35d8883befeda6a5ff2a1f794d67299504265def701460",16777216,"c6a7f14227e93a55800c13473d42ef5199ee671f938fc9865e7ed9298cfe167f","08d24313e50ca01f7783ef011b3df02fdc7c2b2c38c11f182ee0ef650e9b0691",4525)]:
        bb=record(directory/"build.json",dict(sha256=build_sha),label+"/build");build=json.loads(bb)
        binary=record(directory/"heptatorch",dict(bytes=image_size,sha256=image_sha),label+"/image")
        runtime=record(directory/"runtime.hepta",dict(sha256=source_sha),label+"/runtime")
        need(build["status"]=="PASS_NATIVE_BUILD_ONLY"and build["native_sha256"]==image_sha and build["source_sha256"]==source_sha and build["functions"]==functions and build["units_planned"]==64 and not build["objects_reused"]and build["all_inputs_unchanged"],"actual source image build chain")
        image_sets[label]=dict(directory=str(directory),binary=str(directory/"heptatorch"),image=pin(binary),build=pin(bb),runtime=pin(runtime),functions=functions)
    record(ROOT/"owner/machine49ca21e7-local-v1/result/REPORT.json",dict(bytes=170439,sha256="488e59a6109068c7f56098f1dad9605f7041b6c8585622c28910c44a738460a0"),"current49/MACHINE_REPORT")
    record(ROOT/"owner/machine49ca21e7-local-v1/result/COMPLETE64_MACHINE_STACK_PROOF.json.zlib",dict(bytes=411048,sha256="076616223666f70ab8b5cfa841cef7fcae5967835b7544480d3e0e7385b9906a"),"current49/COMPLETE_MACHINE_PROOF")
    # Rebind every complete original source before recording new copied identities.
    for row in inputs:
        b,v=read(Path(row["path"]),row["content"]);need(v==row["physical"],"all original preparation inputs unchanged")
    copied_bindings=[]
    for row in copied:
        b,v=read(OUT/"frozen"/row["path"],row);copied_bindings.append(dict(relative_path=row["path"],content=pin(b),physical=v))
    manifest=dict(schema="heptatorch.current49.native-SGD28.fixed-inputs.v1",images=image_sets,original_inputs=inputs,copied_frozen=copied_bindings,original_cases=pin(cb),reference_ZIP=pin(zb),original14_limits=loaded["profile"]["original14_limits"],budgets=cases["budgets"],original_semantic_actions=16,original_cases_count=28,original_Torch_executed=False,native_or_model_executed=False)
    put(OUT/"INPUTS.json",enc(manifest))
    report=dict(schema="heptatorch.current49.native-SGD28.preparation.v1",status="PASS_FIXED_INPUTS_ONLY",inputs=pin(enc(manifest)),copied_members=len(copied_bindings),external_input_records=len(inputs),complete_package_files=113,reference_members=37,reference_cases=28,original_observer_members=19,wall_seconds=time.monotonic()-start,CPU_seconds=time.process_time()-cpu,native_executed=False,model_executed=False,Torch_executed=False)
    put(OUT/"PREPARATION_REPORT.json",enc(report));signal.alarm(0);print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()
