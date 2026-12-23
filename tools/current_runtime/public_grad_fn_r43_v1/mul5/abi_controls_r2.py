#!/usr/bin/env python3
"""Actual native Mul Node ABI acceptance, old-client refusal, and decoder controls."""
from __future__ import annotations
import argparse,dataclasses,gc,hashlib,importlib.util,json,os,stat,struct,sys,traceback,types,weakref
from pathlib import Path
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
NEW_INDEX={"bytes":1786,"sha256":"0335573c6b8198f0ad2ae5c5d336ecdb7f57c5f984c6cc611b2fc2e165a005da"}
OLD_INDEX={"bytes":1786,"sha256":"848b7ee4cdad34f02f4f79bcfbcf9b7a98290bb1ceed5574d8472c4239032196"}
HELPER_PIN={"bytes":19219,"sha256":"acd6f6503d21d0a7022eb996cc4498fa51096211455e12fb29560cb1a39af80b"}
MUL_INPUTS_PIN={"bytes":638,"sha256":"ab64401f796e51b46dcb84d3a57c998e6be5336edbb5df8a5cd8843cf13c1496"}

def need(value,message):
    if not value: raise AssertionError(message)
def pin(raw): return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def enc(value): return (json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def put(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw); stream.flush(); os.fsync(stream.fileno())
    need(path.read_bytes()==raw,"complete output bytes")
def read(path,watched):
    need(path.is_absolute() and path.resolve(strict=True)==path,"physical absolute input")
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"one regular input")
    raw=path.read_bytes(); after=path.lstat()
    a=[getattr(before,k) for k in FIELDS]; b=[getattr(after,k) for k in FIELDS]
    need(a==b,"input stable during read")
    row={**pin(raw),"physical9":b}
    need(str(path) not in watched or watched[str(path)]==row,"complete bytes and nine physical fields unchanged")
    watched[str(path)]=row
    return raw
def failure(error):
    return {"type":type(error).__name__,"message":str(error),"native_status":getattr(error,"status",None),"traceback":traceback.format_exc()}
def load_api(parent,name):
    path=parent/"heptatorch/__init__.py"
    spec=importlib.util.spec_from_file_location(name,path,submodule_search_locations=[str(path.parent)])
    module=importlib.util.module_from_spec(spec); sys.modules[name]=module; spec.loader.exec_module(module)
    return module
def cache_state(session):
    return sorted((list(key),type(value).__name__,list(value._description),id(value))
                  for key,value in list(session._grad_nodes.items()))
def expect_protocol(api,session,action,label):
    before=cache_state(session)
    try: action()
    except api.ProtocolError as error:
        need(cache_state(session)==before,"rejected decoder preserves cache: "+label)
        return {"type":type(error).__name__,"message":str(error),"cache_unchanged":True}
    raise AssertionError("decoder accepted "+label)
def stale(api,session,handle):
    try: session.native.command(96,handle,5)
    except api.NativeError as error:
        need(error.status==1,"released query5 handle returns status1")
        return {"status":error.status,"message":str(error)}
    raise AssertionError("released query5 handle survived")
def describe_row(row):
    return {"opcode":row.opcode,"value":row.value,"payload_hex":row.payload.hex(),"payload":pin(row.payload)}

def observe(api,session,case,helper,decoder,directory):
    shape=(1,)*(case["rank"]-2)+(2,3); dtype=getattr(api,case["dtype"])
    pack=lambda values:struct.pack("<6"+("f" if case["dtype"]=="float32" else "d"),*values)
    left=session.from_bytes(pack([1.,-2.,.5,4.,2.,-1.]),shape,dtype=dtype,requires_grad=True)
    leaf_row=session.native.command(96,left._handle,5)
    need(leaf_row.value==0 and not leaf_row.payload,"actual native leaf has empty Node")
    need(decoder._native_grad_node(session,leaf_row) is None,"actual empty Node decodes as None")
    right=left if case["self"] else session.from_bytes(pack([2.,.5,-1.,3.,-2.,4.]),shape,dtype=dtype,requires_grad=True)
    product=left*right; before=helper.snapshot(product)
    raw=session.native.command(96,product._handle,5)
    need(raw.opcode==96 and raw.value==5 and len(raw.payload)==48,"actual native Mul type5 frame")
    words=struct.unpack("<6Q",raw.payload); abi,node,birth,epoch,kind,provenance=words
    need(abi==1 and node>0 and birth>0 and epoch==birth and kind==3 and provenance==3,"complete actual native Mul descriptor")
    put(directory/"actual-mul-response.json",enc(describe_row(raw)))
    checks=[]; held=None
    if case["client"]=="old":
        checks.append({"id":"old-decoder-rejects-actual-type5","scope":"actual native response through old decoder",
                       "result":expect_protocol(api,session,lambda:decoder._native_grad_node(session,raw),"unknown type5")})
        checks.append({"id":"old-public-getter-rejects-actual-type5","scope":"actual native command through Tensor.grad_fn",
                       "result":expect_protocol(api,session,lambda:product.grad_fn,"old public type5")})
    else:
        held=product.grad_fn
        need(type(held).__name__=="MulBackward0" and held.name()=="MulBackward0","public Mul Node name")
        need(held._identity==(node,birth,epoch) and held._description==(5,3,3),"public complete Node identity")
        need(decoder._native_grad_node(session,raw) is held,"raw decoder shares held identity")
        for unused in range(32): need(product.grad_fn is held,"held identity across actual queries")
        clone_parent=session.from_bytes(pack([1.,-2.,.5,4.,2.,-1.]),(2,3),dtype=dtype,requires_grad=True)
        clone=clone_parent.clone(); clone_row=session.native.command(96,clone._handle,5); clone_node=clone.grad_fn
        need(clone_row.value==4 and type(clone_node).__name__=="CloneBackward0","actual original class4 remains supported")
        put(directory/"actual-clone-response.json",enc(describe_row(clone_row)))
        cw=list(struct.unpack("<6Q",clone_row.payload)); mutations=[]
        for label,index,value in [
            ("abi-zero",0,0),("abi-future",0,2),("node-zero",1,0),("birth-zero",2,0),
            ("epoch-before-birth",3,birth-1),("epoch-after-birth",3,birth+1),
            ("kind-zero",4,0),("kind-view",4,44),("provenance-zero",5,0),("provenance-view",5,144)]:
            changed=list(words); changed[index]=value
            mutations.append((label,dataclasses.replace(raw,payload=struct.pack("<6Q",*changed))))
        mutations.extend([
            ("short-empty",dataclasses.replace(raw,payload=b"")),
            ("short47",dataclasses.replace(raw,payload=raw.payload[:-1])),
            ("long49",dataclasses.replace(raw,payload=raw.payload+b"\0")),
            ("unknown6",dataclasses.replace(raw,value=6)),
            ("unknown-u64max",dataclasses.replace(raw,value=(1<<64)-1)),
            ("none-with-payload",dataclasses.replace(raw,value=0)),
            ("same-identity-different-class",dataclasses.replace(raw,value=1,payload=struct.pack("<6Q",abi,node,birth,epoch,10,10))),
            ("clone-same-identity-different-kind",dataclasses.replace(clone_row,payload=struct.pack("<6Q",*cw[:4],44,cw[5]))),
            ("clone-same-identity-different-provenance",dataclasses.replace(clone_row,payload=struct.pack("<6Q",*cw[:5],cw[5]+1))),
        ])
        for label,changed in mutations:
            record={"id":label,"scope":"local decoder mutation of an actual response; no forged native request",
                    "response":describe_row(changed),
                    "result":expect_protocol(api,session,lambda changed=changed:decoder._native_grad_node(session,changed),label)}
            put(directory/"decoder-controls"/(label+".json"),enc(record)); checks.append(record)
        need(product.grad_fn is held and clone.grad_fn is clone_node,"controls preserve both held Nodes")
        del clone_node
    need(helper.snapshot(product)==before and session.audit(),"inspection preserves Tensor bytes and native ownership")
    left_handle=left._handle; left.release(); parent_refusal=stale(api,session,left_handle)
    if right is not left:
        right_handle=right._handle; right.release(); right_refusal=stale(api,session,right_handle)
    else: right_refusal=parent_refusal
    need(helper.snapshot(product)==before,"product survives public parent release")
    if case["client"]=="new": need(product.grad_fn is held,"identity survives public parent release")
    else:
        checks.append({"id":"old-getter-rejects-after-parent-release","scope":"actual native command",
                       "result":expect_protocol(api,session,lambda:product.grad_fn,"old type5 after parent release")})
    handle=product._handle; product.release(); released=stale(api,session,handle)
    try: product.grad_fn
    except RuntimeError as error: public_released={"type":type(error).__name__,"message":str(error)}
    else: raise AssertionError("released Tensor public getter survived")
    collected=None
    if held is not None:
        need(held.name()=="MulBackward0" and held._identity==(node,birth,epoch),"held Node survives public Tensor release")
        ref=weakref.ref(held); del held; gc.collect(); collected=ref() is None
        need(collected,"weak cache does not retain Mul wrapper")
    need(session.audit(),"native audit after controls and releases")
    return {"actual_leaf":describe_row(leaf_row),"actual_mul":describe_row(raw),"before":before,
            "decoder_controls":checks,"local_mutation_controls":sum(c["scope"].startswith("local decoder") for c in checks),
            "parent_refusal":parent_refusal,"right_refusal":right_refusal,"product_refusal":released,
            "released_public_getter":public_released,"weak_cache_collected":collected,
            "native_queries_repeat":32 if case["client"]=="new" else 0,"backward_execution":False}

def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for name in ("repository","client","old-client","binary","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--expected-image-sha256",required=True); args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"unoptimized isolated python -I -S -B")
    for name in ("repository","client","old_client","binary","output"):
        need(getattr(args,name).is_absolute(),"absolute paths")
    R=args.repository.resolve(strict=True); C=args.client.resolve(strict=True)
    OC=args.old_client.resolve(strict=True); B=args.binary.resolve(strict=True); O=args.output.absolute()
    need(not O.is_relative_to(C) and not O.is_relative_to(OC),"output outside accepted clients")
    O.mkdir(parents=True,exist_ok=False); watched={}
    read(Path(__file__).resolve(),watched)
    prior=read(Path(__file__).with_name("abi_controls.py"),watched)
    need(pin(prior)=={"bytes":17402,"sha256":"59bba1da5042577fe880c1f69bfec0f50d44cd6b8c8f0f56a5b6e0989233bd90"},"complete original ABI16 controller preserved")
    image=pin(read(B,watched)); need(image["sha256"]==args.expected_image_sha256,"explicit native image")
    package=R/"tools/current_runtime/public_grad_fn_r43_v1/mul5"
    input_raw=read(package/"INPUTS.json",watched)
    need(pin(input_raw)==MUL_INPUTS_PIN,"fixed complete Mul client source package")
    for name,expected in json.loads(input_raw).items():
        need(pin(read(package/name,watched))==expected,"fixed Mul source file "+name)
    clients={}
    for label,parent,index_name,index_pin in (
        ("new",C,"after-index.json",NEW_INDEX),("old",OC,"before-index.json",OLD_INDEX)):
        raw=read(package/index_name,watched); need(pin(raw)==index_pin,"fixed client index")
        index=json.loads(raw)
        need(len(index)==14 and set(p.name for p in (parent/"heptatorch").iterdir())==set(index),"exact fourteen modules")
        for name,expected in index.items():
            need(pin(read(parent/"heptatorch"/name,watched))==expected,"whole module "+label+"/"+name)
        clients[label]=index
    helper_path=R/"tools/current_runtime/rankn_f64_regression_r41_v1/run.py"
    raw=read(helper_path,watched); need(pin(raw)==HELPER_PIN,"fixed original replay helper")
    helper=types.ModuleType("_mul5_original_replay"); helper.__file__=str(helper_path)
    exec(compile(raw,str(helper_path),"exec"),helper.__dict__)
    apis={"new":load_api(C,"_mul5_new_client"),"old":load_api(OC,"_mul5_old_client")}
    decoders={label:sys.modules[api.__name__+"._tensor"] for label,api in apis.items()}
    cases=[{"id":label+"-"+dtype+"-rank"+str(rank)+"-"+("self" if same else "distinct"),
            "client":label,"dtype":dtype,"rank":rank,"self":same}
           for label in ("new","old")
           for dtype,rank in (("float32",2),("float64",2),("float64",5),("float64",64))
           for same in (True,False)]
    put(O/"plan.json",enc(cases)); put(O/"inputs-before.json",enc(watched))
    put(O/"request.json",enc({"argv":list(sys.orig_argv),"image":image,"clients":clients,
                             "scope":"8 actual new-client acceptances and 8 actual old-client rejections; local decoder controls separate"}))
    rows=[]
    for case in cases:
        api=apis[case["client"]]; D=O/"cases"/case["id"]; row={"case":case,"status":"FAIL"}
        session=None; original=None; owned=[]; errors=[]; revoked=set()
        try:
            session=api.TensorSession(B,expected_sha256=args.expected_image_sha256,trace_directory=D/"native",timeout=15)
            original=session._wrap
            def wrap(response,*,rankn=False):
                previous=session._tensors.get(response.value); value=original(response,rankn=rankn)
                if previous is None: owned.append(value)
                return value
            session._wrap=wrap
            row["observation"]=observe(api,session,case,helper,decoders[case["client"]],D)
            row["status"]="PASS"
        except BaseException as error: row["error"]=failure(error)
        finally:
            def cleanup(label,action):
                try: action()
                except BaseException as error: errors.append({"step":label,**failure(error)})
            if session is not None:
                cleanup("audit-before-release",lambda:need(session.audit(),"audit before cleanup"))
                for tensor in reversed(owned):
                    if not tensor._released: cleanup("release-"+str(tensor._handle),tensor.release)
                cleanup("audit-after-release",lambda:need(session.audit(),"audit after cleanup"))
                for handle in sorted({tensor._handle for tensor in owned}):
                    def revoke(handle=handle):
                        stale(api,session,handle); revoked.add(handle)
                    cleanup("revoke-"+str(handle),revoke)
                session._wrap=original; cleanup("close",session.close)
            else: errors.append({"step":"creation","message":"no usable native session"})
            row["lifetime"]={"status":"PASS" if not errors else "FAIL","owned_wrappers":len(owned),
                             "all_public_handles_revoked":revoked=={tensor._handle for tensor in owned},"errors":errors}
            if errors: row["status"]="FAIL"
        try:
            transport=json.loads((D/"native/transport.json").read_bytes())
            need(transport["clean_eof"] and transport["exit_code"]==0,"original native EOF and exit")
            row["transport"]=transport
        except BaseException as error: row["transport_error"]=failure(error); row["status"]="FAIL"
        try:
            row["replayed_frames"]=helper.replay(B,args.expected_image_sha256,D/"replay",D/"native",api.NativeSession,api.NativeError)
            transport=json.loads((D/"replay/transport.json").read_bytes())
            need(transport["clean_eof"] and transport["exit_code"]==0,"replay EOF and exit")
            row["wire_replay"]=True; row["replay_transport"]=transport
        except BaseException as error:
            row["wire_replay"]=False; row["replay_error"]=failure(error); row["status"]="FAIL"
        put(D/"result.json",enc(row)); rows.append(row)
        print(json.dumps({"id":case["id"],"status":row["status"],"life":row["lifetime"]["status"],"wire":row["wire_replay"]}),flush=True)
    for path in list(watched): read(Path(path),watched)
    put(O/"inputs-after.json",enc(watched)); passed=sum(row["status"]=="PASS" for row in rows)
    report={"schema":"heptatorch.public-mul-node-abi-controls.r43.v2",
            "status":"PASS" if passed==len(cases) else "FAILURES_PRESERVED",
            "cases":len(cases),"passed":passed,"failed":len(cases)-passed,"new_client_cases":8,"old_client_cases":8,
            "local_decoder_mutations":sum(row.get("observation",{}).get("local_mutation_controls",0) for row in rows),
            "local_mutations_are_not_native_test_cases":True,
            "image":image,"clients":clients,"runner":pin(Path(__file__).read_bytes()),
            "input_count":len(watched),"all_inputs_unchanged":True,"inputs":pin((O/"inputs-after.json").read_bytes()),
            "lifetime_passed":sum(row["lifetime"]["status"]=="PASS" for row in rows),
            "wire_replay_passed":sum(row["wire_replay"] is True for row in rows),
            "frames_replayed":sum(row.get("replayed_frames",0) for row in rows),
            "original_populations_rewritten":False,"backward_qualification":False,
            "class4_collision_control_fixture_rank":2,"all_original_mul_case_shapes_retained":True,
            "original_v1_result":{"cases":16,"passed":12,"failed":4,"report_sha256":"6873377f46c0c0a48006c3b7d1120bbca8b54edfd7a009a1bfcf73df960d8d65"},
            "rank5_rank64_clone_still_unqualified":True,
            "results":[{"id":row["case"]["id"],"status":row["status"],"error":row.get("error")} for row in rows]}
    put(O/"report.json",enc(report))
    print(json.dumps({key:report[key] for key in ("status","cases","passed","failed","local_decoder_mutations","lifetime_passed","wire_replay_passed")}),flush=True)
    return 0 if passed==len(cases) else 2
if __name__=="__main__": raise SystemExit(main())
