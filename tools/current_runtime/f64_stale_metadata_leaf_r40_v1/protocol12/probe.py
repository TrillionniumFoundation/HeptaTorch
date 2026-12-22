#!/usr/bin/env python3
"""Execute both metadata frames using fixed input bytes and an explicit image profile."""
import argparse,hashlib,importlib,json,os,stat,struct,sys,types
from pathlib import Path
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def need(v,m):
    if not v:raise AssertionError(m)
def encode(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,pin=None):
    path=Path(path);a=path.lstat()
    need(path.is_absolute()and stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular absolute single-link input")
    need(not any(p.is_symlink()for p in(path,*path.parents)),"no input symlink")
    raw=path.read_bytes();b=path.lstat();physical={k:str(getattr(a,k))for k in FIELDS}
    need(physical=={k:str(getattr(b,k))for k in FIELDS},"stable complete input")
    row={"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),"physical":physical}
    if pin:need({k:row[k]for k in("bytes","sha256")}=={k:pin[k]for k in("bytes","sha256")},"exact input bytes")
    return raw,row
def put(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
def main():
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"fixed Python flags")
    p=argparse.ArgumentParser();p.add_argument("--mode",choices=("native","replay"),required=True)
    for name in("profile","plan","transport","output"):p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--profile-sha256",required=True);p.add_argument("--plan-sha256",required=True)
    p.add_argument("--replay",type=Path);a=p.parse_args();watch={}
    def bind(path,pin=None):
        raw,state=read(path,pin)
        if str(path)in watch:need(watch[str(path)]==state,"accepted input identity")
        watch[str(path)]=state;return raw
    pr=bind(a.profile);need(hashlib.sha256(pr).hexdigest()==a.profile_sha256,"external profile pin")
    profile=json.loads(pr);bindings=Path(profile["bindings"])
    raw=bind(a.plan);need(hashlib.sha256(raw).hexdigest()==a.plan_sha256,"external protocol plan pin")
    plan=json.loads(raw);need(len(plan)==12,"eight stale and four ordinary cases")
    for name,pin in profile["modules"].items():bind(bindings/name,pin)
    for pin in profile["products"].values():bind(Path(pin["path"]),pin)
    bind(Path(__file__))
    raw=bind(a.transport,{"bytes":11358,"sha256":"c53a4795a6552cc745642bc95f886b532c20046a4f98d32d423789c5c2478b34"})
    T=types.ModuleType("fixed_transport");T.__file__=str(a.transport);exec(compile(raw,str(a.transport),"exec"),T.__dict__)
    sys.path.insert(0,str(bindings.parent));api=importlib.import_module("heptatorch")
    need(Path(api.__file__).resolve()==bindings/"__init__.py","actual fixed import")
    if a.mode=="replay":need(a.replay is not None,"saved replay root");T.make_replay(api,a.replay)
    a.output.mkdir(parents=True);rows=[];metrics=[];image=profile["products"]["image"]
    for item in plan:
        case=item["case"];trace=a.output/"traces"/case["id"];events=[]
        with api.TensorSession(image["path"],expected_sha256=image["sha256"],trace_directory=trace)as session:
            need(session.audit()is True,"before create audit")
            base=session.from_bytes(bytes.fromhex(case["literal_hex"]),tuple(case["shape"]),dtype=api.float64,requires_grad=True)
            with api.no_grad()if case["creation"]=="no_grad"else api.enable_grad():
                spec=case["view"]
                if spec["kind"]=="as_strided":view=base.as_strided(tuple(spec["shape"]),tuple(spec["strides"]))
                elif spec["kind"]=="narrow":view=base.narrow(spec["dim"],spec["start"],spec["length"])
                else:view=base.transpose(*spec["dims"])
            if case["retain_grad"]:view.retain_grad()
            bh=base._handle;vh=view._handle
            def query(handle,mode,leaf,view_word):
                packet=api._native.encode_packet([(96,handle,mode)])
                need(packet[:8]==(b"HTORCH03"if mode==0 else b"HTINSP01"),"actual independent frame routes")
                row=session.native.command(96,handle,mode)
                need(len(row.payload)==(32 if mode==0 else 40)and row.value==4,"complete typed response")
                words=struct.unpack("<"+("4Q"if mode==0 else"5Q"),row.payload)
                need(words[:2]==(4,8)and words[2]>0 and words[3]==leaf,"exact dtype width incarnation and leaf marker")
                if mode==2:need(words[4]==view_word,"exact native view word")
                events.append({"kind":"query","target":"base"if handle==bh else"view","mode":mode,"words":list(words)})
                return words
            def snapshot():
                with api.no_grad():
                    row=session.native.command(13,vh)
                    return(row.value,row.payload.hex(),query(vh,0,item["after_leaf"],1),query(vh,2,item["after_leaf"],1))
            with api.no_grad():
                before=[query(vh,mode,item["before_leaf"],1)for mode in(0,2)]
                for mode in(0,2):query(bh,mode,1,0)
            if case["mutation"]!="none":
                with api.no_grad():(base if case["mutation"]=="base"else view).fill_(case["fill_scalar"])
            initial=snapshot()
            with api.no_grad():
                for mode in(0,2):
                    for word in range(3,8):
                        command=[96,vh,mode,0,0,0,0,0];command[word]=1
                        try:session.native.request([command])
                        except api.NativeError as error:status=error.status
                        else:raise AssertionError("reserved operand accepted")
                        need(status==7,"unchanged malformed operand error")
                        events.append({"kind":"reserved","mode":mode,"word":word,"native_status":status})
            need(snapshot()==initial,"refused requests preserve complete physical and typed observations")
            for mode in(0,2):
                with api.enable_grad():
                    if item["after_leaf"]==2:
                        try:session.native.command(96,vh,mode)
                        except api.NativeError as error:status=error.status
                        else:raise AssertionError("stale autograd metadata accepted with gradients enabled")
                        need(status==64115,"original stale semantic status")
                        events.append({"kind":"grad_enabled_stale","mode":mode,"native_status":status})
                    else:query(vh,mode,item["after_leaf"],1)
            with api.no_grad():
                metadata=view.metadata()
                if item["after_leaf"]==2:
                    try:metadata.is_leaf
                    except RuntimeError as error:need(str(error)==item["expected_message"],"frozen Torch error bytes")
                    else:raise AssertionError("paired decoder lost the autograd error")
                    events.append({"kind":"paired_decoder","exception":"RuntimeError","message":item["expected_message"]})
                else:need(metadata.is_leaf is False,"ordinary nonleaf metadata")
                need(metadata.shape==tuple(item["view_shape"]),"physical shape stays readable")
                need(session.audit()is True,"post-query complete audit")
            view.release();base.release()
            for handle in(vh,bh):
                try:session.native.command(96,handle,0)
                except api.NativeError as error:status=error.status
                else:raise AssertionError("released handle remains public")
                need(status==1,"queries acquired no public owner")
            need(session.audit()is True,"final audit")
        metrics.append(T.protocol(trace if a.mode=="native"else a.replay/"traces"/case["id"]))
        rows.append({"case_id":case["id"],"events":events,"before_words":[list(x)for x in before],
                     "all_audits_pass":True,"both_public_handles_revoked":True})
    raw=encode(rows);put(a.output/"observations.json",raw)
    if a.mode=="replay":need(raw==bind(a.replay/"observations.json"),"complete saved protocol observation bytes")
    for name,module in sys.modules.copy().items():
        if name=="heptatorch"or name.startswith("heptatorch."):
            path=getattr(module,"__file__",None)
            if path:need(Path(path).resolve().parent==bindings and Path(path).name in profile["modules"],"only fixed declared imported files")
    need("torch"not in sys.modules,"no Torch import")
    for path,state in watch.items():need(read(Path(path),state)[1]==state,"final full bytes and nine fields")
    report={"status":"PASS_BOTH_METADATA_MODES_PROTOCOL12","cases":12,"stale_cases":8,"ordinary_cases":4,
      "actual_native_sessions":12 if a.mode=="native"else 0,"saved_replay_sessions":12 if a.mode=="replay"else 0,
      "reserved_operand_refusals":120,"enabled_stale_refusals":16,"all_audits_pass":True,
      "all_released_public_handles_revoked":True,"frames":sum(x["frames"]for x in metrics),
      "commands":sum(x["commands"]for x in metrics),"products":profile["products"],"modules":profile["modules"],
      "source_inputs":watch,"complete_saved_replay_equal":a.mode=="replay",
      "observations":{"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()},"Torch_executed":False}
    put(a.output/"report.json",encode(report));put(a.output/"transport-census.json",encode(metrics))
    print(json.dumps({k:report[k]for k in("status","cases","frames","commands","actual_native_sessions","saved_replay_sessions")},sort_keys=True),flush=True)
if __name__=="__main__":main()
