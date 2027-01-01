#!/usr/bin/env python3
"""Bind unchanged smoke and unique48 algorithms to the new F64-rank64 offline130 installation."""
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
    mraw=read(R/"release-v1/MANIFEST.json",dict(bytes=60512,sha256="26e80857568b587a48fe467bc383caae7706a6cc907b25ab48e938c0b626e6ac"))
    m=json.loads(mraw);old=json.loads(read(R/"provenance/ORIGINAL_DUPLICATE_RELEASE_MANIFEST.json",dict(bytes=60459,sha256="710158c57c5286792140e677511f3b08999e696ea758cf5fa734cc15e5758a9b")))
    need(m["name"]=="current8b83_mov32_f64_rank64_sgd_duplicates_release_v1" and m["file_count"]==130 and m["source_file_count"]==113 and m["client_file_count"]==14,"exact new release")
    need(m["original14_limits"]==old["original14_limits"],"all original14 caps unchanged")
    need(m["source_runtime"]==dict(bytes=15869210,sha256="8b83e0a19c9142758dd3c590645e15e236c5a51871d4c4f2c91490d99e41e6fd") and m["source_profile"]==dict(bytes=129472,sha256="6bcb9635dfc935c44239150c7507d83093bc7f72d0c28a94ad22ff33a8dd3b1b"),"exact root v2 whole source/profile")
    need(m["source_counts"]==dict(functions=4540,blocks=44506,instructions=210363,units_planned=64) and m["image"]==dict(bytes=16445440,sha256="663807752024027e9f3cb9f08348e58b8fc5d70fdc2117415324e06ffb5b5057"),"exact new image and source population")
    mb={r["path"]:r for r in m["files"]};ob={r["path"]:r for r in old["files"]};need(set(mb)==set(ob) and len(mb)==130,"all130 exact path set")
    changed=[p for p in sorted(mb)if mb[p]!=ob[p]]
    need(changed==["bin/heptatorch","client/heptatorch/optim.py","package/PROFILE.json","package/source82/tools/current_runtime/source/manifest.json","package/source82/tools/current_runtime/source/runtime.hepta","package/source82/tools/current_runtime/source/units/numeric_capacity_partition_r40_v1.hepta","package/source82/tools/current_runtime/source/units/scan3920v1_26.hepta"],"exact seven changed installed source/image/client members")
    need(mb["client/heptatorch/optim.py"]["git_blob_sha"]=="1b8258031fe1d1d2ec13607298c4aa7867d56be4" and all(mb[p]["mode"]==ob[p]["mode"]for p in mb),"fixed tested highrank-F64 client and every original member mode")
    need(all(mb[p]==ob[p]for p in mb if p.startswith("client/")and p!="client/heptatorch/optim.py"),"other13 installed client bodies byte-identical")
    installed=R/"installed-v1"
    need(read(installed/"RELEASE.json",{k:pin(mraw)[k]for k in("bytes","sha256")})==mraw,"actual installation release")
    for path,w in sorted(mb.items()):
        read(installed/path,{k:w[k]for k in("bytes","sha256","git_blob_sha")})
        need((installed/path).stat().st_mode&0o777==w["mode"],"installed file mode")
    installation=json.loads(read(installed/"INSTALLATION.json",{}));need(installation["status"]=="PASS_COMPLETE_OFFLINE_INSTALL","real complete installation")
    eraw=read(R/"release-v1/ENTRY.py",dict(bytes=11422,sha256="7bde45e9834b5dfba4cdaf34fdfbce0383b3508cfea07fb20ef0ef9d98490c9e"))
    installer=read(R/"release-v1/INSTALL.py",dict(bytes=8036,sha256="8856c93d20590ca637439103b68b5ccd26a01c1f2b7a66652dfd010db8c37c0b")).decode()
    oldinstaller=installer.replace("EXPECTED_MANIFEST = {'bytes': 60512, 'sha256': '26e80857568b587a48fe467bc383caae7706a6cc907b25ab48e938c0b626e6ac'}","EXPECTED_MANIFEST = {'bytes': 60459, 'sha256': '710158c57c5286792140e677511f3b08999e696ea758cf5fa734cc15e5758a9b'}")
    need(pin(oldinstaller.encode())["sha256"]=="09258b7e8d95b73f8b98b8b3c123714e98fdf20164a337225bf9fe2bc882bae6","whole prior INSTALL inverse")
    binding=json.loads(read(R/"release-v1/CONTROL_BINDINGS.json",dict(bytes=42126,sha256="cf6ec0b18c5a544b0c5970855f3c4a8ad61363e103efac5482817ed8c9ee774e")))
    eb=binding["entry"];need(eb["after_utf8"].encode()==eraw and eb["after_utf8"].replace(eb["after_literal"],eb["before_literal"])==eb["before_utf8"],"whole original ENTRY one-profile-binding inverse")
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
    smoke=derive("CHECK_INSTALL.py","basis/original_CHECK_INSTALL.py",dict(bytes=8446,sha256="bf64ebdc1fa6febab42574f5e33a792cb41eea7e249959426db1a9a36cabafa2"),[("(60459, '710158c57c5286792140e677511f3b08999e696ea758cf5fa734cc15e5758a9b')","(60512, '26e80857568b587a48fe467bc383caae7706a6cc907b25ab48e938c0b626e6ac')"),("(11422, '394eaf39111b8d700e5914239d7d550d826a6cdfcd8a81c167e5204239938fb0')","(11422, '7bde45e9834b5dfba4cdaf34fdfbce0383b3508cfea07fb20ef0ef9d98490c9e')"),("(16441344, '0193559b3183d252b90ccfd4dfa93fa7b52c6e612836fb5528de061833001d8d')","(16445440, '663807752024027e9f3cb9f08348e58b8fc5d70fdc2117415324e06ffb5b5057')")])
    unique=derive("CHECK_NATIVE_API48.py","basis/original_CHECK_NATIVE_API48.py",dict(bytes=9793,sha256="6ded2f80ef9155faae5b1ab50add51c250b49257a92f5acb58d7665c056c3e78"),[("3e659af1adaed6a70145e6b783d5b2193207577d42de0d0212656f5cc4953d75","c6e85cb582b6a213d66065d1e3dcc86cd5bdbc52a4368cf23f5b6bb160a949e0"),("0193559b3183d252b90ccfd4dfa93fa7b52c6e612836fb5528de061833001d8d","663807752024027e9f3cb9f08348e58b8fc5d70fdc2117415324e06ffb5b5057"),("need(pin(a.image.read_bytes())['sha256']==IMAGE_SHA and a.image.stat().st_size==16441344,'whole actual38b5 compact native image')","need(pin(a.image.read_bytes())['sha256']==IMAGE_SHA and a.image.stat().st_size==16445440,'whole actual8b83 compact native image')")])
    supervisor=read(R/"RUN_NATIVE_API_ONCE.py",dict(bytes=3705,sha256="8b2a92d11de429df63faf359256c0017f068dbda54d533a81af21d734bcc7f3f"))
    cases=read(R/"basis/CASES48.json",dict(bytes=24804,sha256="a143628f3aec2cee12f979dbe22ede574ecaacec2c4345aaf7097aa638fcc6e6"))
    need(len(json.loads(cases)["cases"])==48,"same exact48 cases")
    limits=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False)
    request_smoke=dict(schema="heptatorch.current8b83-mov32-f64-rank64-sgd-duplicates.installed-smoke.request.v1",worker=smoke,arguments=["--installed",str(installed),"--entry",str(R/"release-v1/ENTRY.py"),"--output",str(R/"actual-installed-smoke-v1/result")],limits=limits,native_executed=True,native_execution_requested=True,Torch_executed=False)
    request48=dict(schema="heptatorch.current8b83-mov32-f64-rank64-sgd-duplicates.unique48.request.v1",worker=unique,arguments=["--client",str(installed/"client"),"--image",str(installed/"bin/heptatorch"),"--cases",str(R/"basis/CASES48.json"),"--output",str(R/"actual-unique48-v1/result")],limits=limits,native_executed=True,native_execution_requested=True,Torch_executed=False)
    for n,q in[("REQUEST_INSTALLED_SMOKE.json",request_smoke),("REQUEST_UNIQUE48.json",request48)]:put(n,enc(q))
    inverse=dict(schema="heptatorch.f64-rank64-duplicate-SGD-release.all-regression-bindings.v1",controls=bindings,installer=dict(before_utf8=oldinstaller,after_utf8=installer,before=pin(oldinstaller.encode()),after=pin(installer.encode()),only_manifest_identity=True),ENTRY=dict(content=pin(eraw),only_profile_identity_changed=True,full_binding_relation=eb),supervisor=dict(content=pin(supervisor),entire_body_unchanged=True),all_numerical_algorithms_cases_trace_audits_and_original_resource_limits_unchanged=True,source113_and_image_match_new_root_v2_pins=True,changed_payload_members=changed,old_actual_results_not_reused_for_new_release=True,native_execution_in_this_preparation=False)
    put("COMPLETE_INSTALL_AND_REGRESSION_INVERSES.json",enc(inverse))
    for name,w in watch.items():
        p=Path(name);need(physical(p)==w["physical"] and pin(p.read_bytes())==w["content"] and physical(p)==w["physical"],"entire installed130 and allcontrols physical reread")
    report=dict(schema="heptatorch.f64-rank64-duplicate-SGD-release.regression-preflight.v1",status="PASS_COMPLETE130_INSTALL_BINDING_AND_EXACT_CONTROL_INVERSES",whole_inputs=watch,outputs=rows.copy(),original_limits=limits,installed_member_count=130,source_files=113,client_files=14,changed_payload_member=changed,new_native_executed=False,Torch_executed=False,compiler_executed=False,source_VM_executed=False,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,preflight_limits=dict(CPU_seconds=10,alarm_seconds=15,AS_bytes=256<<20,nice=19))
    put("REGRESSION_PREFLIGHT_REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],outputs=len(rows),CPU_seconds=report["CPU_seconds"],wall_seconds=report["wall_seconds"]),sort_keys=True),flush=True);signal.alarm(0)
if __name__=="__main__":main()
