#!/usr/bin/env python3
"""Derive an independent offline release from the exact proven duplicate-SGD client."""
import argparse, ast, hashlib, json, os, resource, signal, stat, time
from pathlib import Path
def need(x,m):
    if not x:raise AssertionError(m)
def pin(b):
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(j):return (json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(p):
    need(not any(x.is_symlink() for x in (p,*p.parents)),"ordinary complete input")
    s=p.lstat();need(stat.S_ISREG(s.st_mode),"regular input")
    return tuple(getattr(s,"st_"+k)for k in("dev","ino","mode","size","mtime_ns","ctime_ns"))
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for n in("base","output"):ap.add_argument("--"+n,type=Path,required=True)
    a=ap.parse_args();B=a.base.resolve();R=a.output.resolve()
    need(not R.exists(),"new independent preparation identity")
    resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(512<<20,512<<20));signal.alarm(60);os.nice(max(0,19-os.nice(0)))
    start=time.monotonic();cpu=time.process_time();watched={};rows=[]
    I=B/"integration38b5-mov32-v1";D=B/"owner/sgd-duplicate-parameters-v1"
    def read(p,expected):
        before=physical(p);b=p.read_bytes();actual=pin(b)
        need(physical(p)==before and all(actual[k]==v for k,v in expected.items()),"complete fixed input "+str(p))
        watched[str(p)]=dict(physical=before,content=actual);return b
    def put(n,b):
        p=R/n;p.parent.mkdir(parents=True,exist_ok=True)
        with p.open("xb")as f:need(f.write(b)==len(b),"whole new output");f.flush();os.fsync(f.fileno())
        need(p.read_bytes()==b,"whole output readback");r=dict(path=n,**pin(b));rows.append(r);return r
    manifest_raw=read(D/"source-v1/CLIENT14_MANIFEST.json",dict(bytes=2683,sha256="12799bf0cf1e076e727cb9d7f3381045c0fa8884bd59995a28da4c8fb142c6d1"))
    cm=json.loads(manifest_raw);need(len(cm)==14,"all14 actually validated client files")
    original_release_raw=read(I/"release-v1/MANIFEST.json",dict(bytes=60442,sha256="15b475537474ff32a8d4c7f475f73d3f6c319fea9f1069fa8a1c925aec4d843e"))
    original_release=json.loads(original_release_raw)
    oldrows={Path(r["path"]).name:r for r in original_release["files"]if r["path"].startswith("client/heptatorch/")}
    need(set(oldrows)==set(cm),"same complete14 filenames")
    result_raw=read(D/"actual-candidate-native26-v2/result/REPORT.json",dict(bytes=3442348,sha256="fe1e5c0f22fa6a5bcb2d59231f020beefe340969e48cdf530998c444b034e2b5"))
    terminal_raw=read(D/"actual-candidate-native26-v2/TERMINAL.json",dict(bytes=15302,sha256="5e9c906f8bd17ad69f1b7bcfc0dc68c9ffa6ac6720fdb733c846a8e358213e93"))
    j=json.loads(result_raw);t=json.loads(terminal_raw)
    need(j["status"]=="PASS_ACTUAL_NATIVE_SGD26_ALL261_FIXED_TORCH_STAGES" and j["completed_cases"]==j["passed_cases"]==26 and j["completed_stages"]==261,"actual complete duplicate26 result")
    need(j["client_kind"]=="candidate" and j["native_executed"]is True and j["Torch_executed"]is False and j["source_VM_executed"]is False,"actual native role")
    need(j["ordinary_valid_inputs_only"]is True and j["observed_original_resource_bounds"]is True and j["whole_inputs_before"]==j["whole_inputs_after"],"whole original actual input and resource result")
    need(t["status"]=="PASS_COMPLETE_REQUESTED_COHORT_AND_ORIGINAL_TERMINAL" and t["exit_code"]==0 and not t["timed_out"] and t["retry_count"]==0 and t["child_reaped"] and t["stdout_EOF"] and t["stderr_EOF"] and t["all_owned_process_identities_gone"] and t["actual_child_CPU_within_original_bound"] and t["final_readback_within_original_outer_bound"] and t["worker_report"]==pin(result_raw),"exact original terminal/result association")
    relation_raw=read(D/"source-v1/COMPLETE_SOURCE_RELATION.json",dict(bytes=92154,sha256="988a308686405491b8221b9e9318ce25d77f9d005975f6c36285826ced399c84"))
    relation=json.loads(relation_raw);need(len(relation["hunks"])==8 and relation["HIA_modified"]is False and relation["other13_byte_exact"]is True,"eight original client-only edits")
    old=relation["before_text"];new=relation["after_text"];cur=old
    for h in relation["hunks"]:
        need(cur.count(h["before"])==1,"one original whole edit");cur=cur.replace(h["before"],h["after"])
    need(cur==new,"whole original forward")
    for h in reversed(relation["hunks"]):
        need(cur.count(h["after"])==1,"one original whole inverse");cur=cur.replace(h["after"],h["before"])
    need(cur==old and pin(old.encode())==relation["before"] and pin(new.encode())==relation["after"],"whole original reverse")
    need(relation["after"]["git_blob_sha"]=="e2030a190896a4da8b9efbe2a3a002f20d0bc3ef","fixed proven candidate")
    candidate=D/"source-v1/client/heptatorch";oldclient=I/"installed-v1/client/heptatorch"
    need({p.name for p in candidate.iterdir()if p.is_file()}==set(cm) and not any(p.is_symlink()for p in candidate.iterdir()),"ordinary exact candidate14")
    client_rows=[];copied=[];changed=[]
    for name,w in sorted(cm.items()):
        p=candidate/name;b=read(p,w);o=read(oldclient/name,{k:oldrows[name][k]for k in("bytes","sha256","git_blob_sha")})
        if b!=o:changed.append(name)
        else:need(name!="optim.py","the expected actual client change")
        if name=="optim.py":need(b.decode()==new and o.decode()==old,"whole actual before and after client")
        prior=[q for q in j["whole_inputs_before"]if q["path"]==str(p)]
        need(prior and all(q["content"]==w for q in prior),"actual complete native26 bound client "+name)
        after=[q for q in j["whole_inputs_after"]if q["path"]==str(p)]
        need(prior==after,"same native26 before/after full role population")
        put("basis/client/heptatorch/"+name,b)
        client_rows.append(dict(path="basis/client/heptatorch/"+name,**w))
        copied.append(dict(name=name,source=str(p),source_content=w,native26_role_occurrences=len(prior),same_as_original_release=b==o))
    need(changed==["optim.py"],"only optim.py changes; thirteen complete files unchanged")
    binding=enc(dict(schema="heptatorch.validated-duplicate-SGD26-client14-binding.v1",files=client_rows,original_manifest=pin(manifest_raw),original_native26_report=pin(result_raw),original_native26_terminal=pin(terminal_raw),complete_native26_cases=26,complete_native26_stages=261,original_native26_image=original_release["image"],same_HIA_source_and_image=True,new_installed_smoke_and_unique48_acceptance_are_separate=True))
    binding_row=put("VALIDATED_CLIENT14_BINDING.json",binding)
    builder_before=read(I/"BUILD_RELEASE.py",dict(bytes=11187,sha256="2c9fd72c995e851ba1c33d130999721fa2a83f5b94ce3e768ae00d08516a4321")).decode()
    edits=[
      ('CAPTURE_INDEX = {"bytes": 3821, "sha256": "e150c1f8bcd2200f9d6fa75a2f15733e3ea9e62672faf8f134d9d51b21bc4e72"}','CAPTURE_INDEX = '+json.dumps({k:pin(binding)[k]for k in("bytes","sha256")})),
      ("HeptaTorch_current38b5_mov32_release_v1.zip","HeptaTorch_current38b5_mov32_sgd_duplicates_release_v1.zip"),
      ('"name": "current38b5-adam-held-view-mov32"','"name": "current38b5_mov32_sgd_duplicates_release_v1"'),
      ('"client_from_complete_native28_binding": CAPTURE_INDEX','"client_from_complete_duplicate_SGD26_binding": CAPTURE_INDEX')]
    builder_after=builder_before
    for x,y in edits:
        need(builder_after.count(x)==1 and y not in builder_after,"exact release binding edit");builder_after=builder_after.replace(x,y)
    rev=builder_after
    for x,y in reversed(edits):need(rev.count(y)==1,"exact release inverse");rev=rev.replace(y,x)
    need(rev==builder_before,"whole release forward/reverse");ast.parse(builder_after)
    put("BUILD_RELEASE.py",builder_after.encode());put("basis/original_BUILD_RELEASE.py",builder_before.encode())
    put("COMPLETE_RELEASE_BUILDER_RELATION.json",enc(dict(schema="heptatorch.duplicate-SGD-release.complete-builder-inverse.v1",before=pin(builder_before.encode()),after=pin(builder_after.encode()),before_utf8=builder_before,after_utf8=builder_after,edits=edits,whole_forward_reverse_inverse=True,only_client_binding_release_identity_and_provenance_field_changed=True,all130_archive_install_algorithms_limits_source_profile_image_and_ENTRY_unchanged=True,native_executed=False,compiler_executed=False)))
    controls=[
      ("INSTALL_TEMPLATE.py",I/"INSTALL_TEMPLATE.py",7946,"728b86fe8ecda286dab5441ae4752a70313d931e1578570240383a7d28156c98"),
      ("basis/ENTRY.py",I/"basis/ENTRY.py",11421,"a18fd45520cd432482180d9236bff82214a6dd0e1058d89ceeed8338ad681a20"),
      ("basis/LICENSE",I/"installed-v1/LICENSE",3624,"56949dad217187f33c66bd498606b9408143c23f3f4066ea17a3fd86cc0ba8de"),
      ("basis/NOTICE",I/"installed-v1/NOTICE",414,"f4f96374ea60ea4722994cf2abab0ed9d7b02945492906785297c952bb6f302f"),
      ("basis/original_CHECK_INSTALL.py",I/"CHECK_INSTALL.py",8446,"3fc8d1c8d740ad9052c98bb6868e7a17ebb07e1833416c5f25055f9cf3f14f11"),
      ("RUN_NATIVE_API_ONCE.py",I/"RUN_NATIVE_API_ONCE.py",3705,"8b2a92d11de429df63faf359256c0017f068dbda54d533a81af21d734bcc7f3f"),
      ("basis/original_CHECK_NATIVE_API48.py",B/"native38b5-mov32-regression48-v1/CHECK_NATIVE_API48.py",9793,"286e771c9c5cc6036153299a9e9f69b3112882d6a9e2db685f8f5adfb113c7ed"),
      ("basis/CASES48.json",B/"frontend-rankn-sgd-v1/CASES.json",24804,"a143628f3aec2cee12f979dbe22ede574ecaacec2c4345aaf7097aa638fcc6e6")]
    for dest,path,size,sha in controls:put(dest,read(path,dict(bytes=size,sha256=sha)))
    put("provenance/OWNER_CLIENT14_MANIFEST.json",manifest_raw);put("provenance/OWNER_COMPLETE_CLIENT_SOURCE_RELATION.json",relation_raw)
    put("provenance/OWNER_NATIVE26_REPORT.json",result_raw);put("provenance/OWNER_NATIVE26_TERMINAL.json",terminal_raw);put("provenance/ORIGINAL_RELEASE_MANIFEST.json",original_release_raw)
    for name,w in watched.items():
        p=Path(name);need(physical(p)==w["physical"] and pin(p.read_bytes())==w["content"] and physical(p)==w["physical"],"all complete original bodies and physical inputs unchanged")
    report=dict(schema="heptatorch.duplicate-SGD-release.preparation.v1",status="PASS_COMPLETE_PROVEN_CLIENT14_AND_EXACT_RELEASE_CONTROL_BINDING",new_release_name="current38b5_mov32_sgd_duplicates_release_v1",client=client_rows,source_to_copy=copied,only_changed_client=changed,whole_original_inputs=watched,source_package=original_release["source_profile"],source_runtime=original_release["source_runtime"],image=original_release["image"],new_release_executed=False,new_native_executed=False,Torch_executed=False,compiler_executed=False,source_VM_executed=False,global_qualification_changed=False,formal_CI_old_client_unchanged=True,binding=binding_row,outputs=rows.copy(),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU_seconds=30,alarm_seconds=60,AS_bytes=512<<20,nice=19))
    put("PREPARATION_REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],binding=binding_row,outputs=len(rows),CPU_seconds=report["CPU_seconds"],wall_seconds=report["wall_seconds"]),sort_keys=True),flush=True);signal.alarm(0)
if __name__=="__main__":main()
