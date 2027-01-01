#!/usr/bin/env python3
"""Bind unchanged smoke and unique48 algorithms to the new complete installation."""
import argparse,ast,hashlib,json,os,resource,signal,time
from pathlib import Path
def need(x,m):
    if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(j):return (json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--root",type=Path,required=True);a=ap.parse_args();R=a.root.resolve()
    resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(256<<20,256<<20));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
    start=time.monotonic();cpu=time.process_time();watch={}
    def physical(p):
        need(not any(q.is_symlink()for q in(p,*p.parents)),"ordinary input")
        s=p.stat();return tuple(getattr(s,"st_"+k)for k in("dev","ino","mode","size","mtime_ns","ctime_ns"))
    def read(p,expect):
        ph=physical(p);b=p.read_bytes();v=pin(b);need(physical(p)==ph and all(v[k]==x for k,x in expect.items()),"complete fixed input "+str(p));watch[str(p)]=dict(physical=ph,content=v);return b
    rows=[]
    def put(n,b):
        p=R/n;p.parent.mkdir(parents=True,exist_ok=True)
        with p.open("xb")as f:need(f.write(b)==len(b),"whole output");f.flush();os.fsync(f.fileno())
        need(p.read_bytes()==b,"whole output readback");v=dict(path=str(p),**pin(b));rows.append(v);return v
    mraw=read(R/"release-v1/MANIFEST.json",dict(bytes=60459,sha256="710158c57c5286792140e677511f3b08999e696ea758cf5fa734cc15e5758a9b"))
    m=json.loads(mraw);old=json.loads(read(R/"provenance/ORIGINAL_RELEASE_MANIFEST.json",dict(bytes=60442,sha256="15b475537474ff32a8d4c7f475f73d3f6c319fea9f1069fa8a1c925aec4d843e")))
    need(m["name"]=="current38b5_mov32_sgd_duplicates_release_v1" and m["file_count"]==130 and m["source_file_count"]==113 and m["client_file_count"]==14,"exact new release")
    for key in("source_runtime","source_profile","source_counts","image","original14_limits"):need(m[key]==old[key],"complete retained source/image/caps "+key)
    mb={r["path"]:r for r in m["files"]};ob={r["path"]:r for r in old["files"]};need(set(mb)==set(ob) and len(mb)==130,"all130 exact path set")
    changed=[p for p in sorted(mb)if mb[p]!=ob[p]]
    need(changed==["client/heptatorch/optim.py"],"only one actual installed member changes")
    need(mb[changed[0]]["git_blob_sha"]=="e2030a190896a4da8b9efbe2a3a002f20d0bc3ef" and mb[changed[0]]["mode"]==ob[changed[0]]["mode"],"fixed proven candidate and mode")
    installed=R/"installed-v1"
    need(read(installed/"RELEASE.json",{k:pin(mraw)[k]for k in("bytes","sha256")})==mraw,"actual installation release")
    for path,w in sorted(mb.items()):
        read(installed/path,{k:w[k]for k in("bytes","sha256","git_blob_sha")})
        need((installed/path).stat().st_mode&0o777==w["mode"],"installed file mode")
    installation=json.loads(read(installed/"INSTALLATION.json",{}));need(installation["status"]=="PASS_COMPLETE_OFFLINE_INSTALL","real complete installation")
    eraw=read(R/"release-v1/ENTRY.py",dict(bytes=11422,sha256="394eaf39111b8d700e5914239d7d550d826a6cdfcd8a81c167e5204239938fb0"))
    installer=read(R/"release-v1/INSTALL.py",dict(bytes=8036,sha256="09258b7e8d95b73f8b98b8b3c123714e98fdf20164a337225bf9fe2bc882bae6")).decode()
    oldinstaller=installer.replace("EXPECTED_MANIFEST = {'bytes': 60459, 'sha256': '710158c57c5286792140e677511f3b08999e696ea758cf5fa734cc15e5758a9b'}","EXPECTED_MANIFEST = {'bytes': 60442, 'sha256': '15b475537474ff32a8d4c7f475f73d3f6c319fea9f1069fa8a1c925aec4d843e'}")
    need(pin(oldinstaller.encode())["sha256"]=="d2896b0c41f4842331de4b73fb8a8d5727b119e687e177129967e666d8370998","whole prior INSTALL inverse")
    bindings=[]
    def derive(dest,source,expect,edits):
        before=read(R/source,expect).decode();after=before
        for x,y in edits:
            need(after.count(x)==1 and y not in after,"one exact identity binding");after=after.replace(x,y)
        rev=after
        for x,y in reversed(edits):need(rev.count(y)==1,"one inverse identity binding");rev=rev.replace(y,x)
        need(rev==before,"complete control inverse");ast.parse(after);row=put(dest,after.encode())
        bindings.append(dict(path=dest,before=pin(before.encode()),after=pin(after.encode()),before_utf8=before,after_utf8=after,edits=edits,whole_forward_reverse_equal=True))
        return row
    smoke=derive("CHECK_INSTALL.py","basis/original_CHECK_INSTALL.py",dict(bytes=8446,sha256="3fc8d1c8d740ad9052c98bb6868e7a17ebb07e1833416c5f25055f9cf3f14f11"),[("(60442, '15b475537474ff32a8d4c7f475f73d3f6c319fea9f1069fa8a1c925aec4d843e')","(60459, '710158c57c5286792140e677511f3b08999e696ea758cf5fa734cc15e5758a9b')")])
    unique=derive("CHECK_NATIVE_API48.py","basis/original_CHECK_NATIVE_API48.py",dict(bytes=9793,sha256="286e771c9c5cc6036153299a9e9f69b3112882d6a9e2db685f8f5adfb113c7ed"),[("c0a8abb602d48b5a9da942a03470376df9f141f2d5022018e8311fc6b9f2fc1d","3e659af1adaed6a70145e6b783d5b2193207577d42de0d0212656f5cc4953d75")])
    supervisor=read(R/"RUN_NATIVE_API_ONCE.py",dict(bytes=3705,sha256="8b2a92d11de429df63faf359256c0017f068dbda54d533a81af21d734bcc7f3f"))
    cases=read(R/"basis/CASES48.json",dict(bytes=24804,sha256="a143628f3aec2cee12f979dbe22ede574ecaacec2c4345aaf7097aa638fcc6e6"))
    need(len(json.loads(cases)["cases"])==48,"same exact48 cases")
    limits=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False)
    request_smoke=dict(schema="heptatorch.current38b5-mov32-sgd-duplicates.installed-smoke.request.v1",worker=smoke,arguments=["--installed",str(installed),"--entry",str(R/"release-v1/ENTRY.py"),"--output",str(R/"actual-installed-smoke-v1/result")],limits=limits,native_executed=True,native_execution_requested=True,Torch_executed=False)
    request48=dict(schema="heptatorch.current38b5-mov32-sgd-duplicates.unique48.request.v1",worker=unique,arguments=["--client",str(installed/"client"),"--image",str(installed/"bin/heptatorch"),"--cases",str(R/"basis/CASES48.json"),"--output",str(R/"actual-unique48-v1/result")],limits=limits,native_executed=True,native_execution_requested=True,Torch_executed=False)
    for n,q in[("REQUEST_INSTALLED_SMOKE.json",request_smoke),("REQUEST_UNIQUE48.json",request48)]:put(n,enc(q))
    inverse=dict(schema="heptatorch.duplicate-SGD-release.all-regression-bindings.v1",controls=bindings,installer=dict(before_utf8=oldinstaller,after_utf8=installer,before=pin(oldinstaller.encode()),after=pin(installer.encode()),only_manifest_identity=True),ENTRY=dict(content=pin(eraw),entire_body_unchanged=True),supervisor=dict(content=pin(supervisor),entire_body_unchanged=True),all_numerical_algorithms_cases_trace_audits_and_original_resource_limits_unchanged=True,all113_source_and_image_members_byte_equal_old_release=True,only_changed_payload_member=changed,old_actual_results_not_reused_for_new_release=True,native_execution_in_this_preparation=False)
    put("COMPLETE_INSTALL_AND_REGRESSION_INVERSES.json",enc(inverse))
    for name,w in watch.items():
        p=Path(name);need(physical(p)==w["physical"] and pin(p.read_bytes())==w["content"] and physical(p)==w["physical"],"entire installed130 and allcontrols physical reread")
    report=dict(schema="heptatorch.duplicate-SGD-release.regression-preflight.v1",status="PASS_COMPLETE130_INSTALL_BINDING_AND_EXACT_CONTROL_INVERSES",whole_inputs=watch,outputs=rows.copy(),original_limits=limits,installed_member_count=130,source_files=113,client_files=14,changed_payload_member=changed,new_native_executed=False,Torch_executed=False,compiler_executed=False,source_VM_executed=False,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,preflight_limits=dict(CPU_seconds=10,alarm_seconds=15,AS_bytes=256<<20,nice=19))
    put("REGRESSION_PREFLIGHT_REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],outputs=len(rows),CPU_seconds=report["CPU_seconds"],wall_seconds=report["wall_seconds"]),sort_keys=True),flush=True);signal.alarm(0)
if __name__=="__main__":main()
