#!/usr/bin/env python3
"""Observe native Half/BFloat16 matmul and unchanged F32/F64 through complete physical Owners."""
import argparse
import gzip
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import stat
import struct
import sys
import traceback

HERE=Path(__file__).resolve().parent
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
def read(p):
    p=Path(p);a=p.lstat()
    need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),"complete ordinary input")
    b=p.read_bytes();z=p.lstat()
    need(all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable full input")
    return b
def module(name):
    p=HERE/(name+".py");s=importlib.util.spec_from_file_location("matmul_"+name,p)
    m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

class Observer:
    def __init__(self,binary,out,wire,memory,lifetime):
        self.out=out;out.mkdir();self.wire=wire;self.memory=memory;self.lifetime=lifetime;self.frames=[]
        self.s=wire.Session(binary,directory=out/"raw");self.after=None
        (out/"owners").mkdir()
    def owner(self,value):
        raw=value["bytes"];digest=pin(raw)["sha256"];p=self.out/"owners"/(digest+".gz")
        if not p.exists():p.write_bytes(gzip.compress(raw,compresslevel=1,mtime=0))
        compressed=read(p)
        need(gzip.decompress(compressed)==raw,"complete physical Owner archive")
        return dict(pointer=value["pointer"],length=value["length"],live=value["live"],
                    raw=pin(raw),archive=dict(path=str(p),**pin(compressed)))
    def issue(self,packet,label):
        before=self.s.owner();raw=self.s.exchange(packet);after=self.s.owner()
        status,records=self.wire.parse(raw)
        row=dict(frame=len(self.frames)+1,label=label,request=pin(packet),response=pin(raw),
                 status=status,before=self.owner(before),after=self.owner(after))
        self.frames.append(row);self.after=after
        if status:
            need(before==after,"refused normal request preserves every original Owner byte and mapping")
        return status,records
    def one(self,command):
        status,rows=self.issue(self.wire.packet([command]),"opcode-"+str(command[0]))
        need(status==0 and len(rows)==1 and rows[0]["opcode"]==command[0],"one successful actual public request")
        return rows[0]
    def create(self,spec):
        dtype=spec["dtype"];raw=module("literal_encoding").encode(dtype,spec["values"])
        shape=spec["shape"] if "strides" not in spec else [spec["storage_count"]]
        cfg=struct.pack("<8Q",len(shape),spec["requires"],*shape,*([0]*(4-len(shape))),160,len(raw))
        packet=b"HTORCH03"+struct.pack("<3Q",1,160+len(raw),0)+struct.pack("<8Q",97,dtype,96,0,0,0,0,0)+cfg+raw
        status,rows=self.issue(packet,"literal-typed-create")
        need(status==0 and len(rows)==1 and rows[0]["opcode"]==97,"actual original typed factory")
        token=rows[0]["value"];handles=[token]
        if "strides" in spec:
            shape=spec["shape"];strides=spec["strides"]
            cfg=struct.pack("<10Q",len(shape),*shape,*([0]*(4-len(shape))),*strides,*([0]*(4-len(shape))),spec["offset"])
            token=self.one((111,token,self.wire.Payload(cfg),80))["value"];handles.insert(0,token)
        return token,handles
    def tensor(self,token):
        meta=self.wire.meta(self.one((13,token)))
        dtype,width,incarnation,leaf=struct.unpack("<4Q",self.one((96,token,0))["payload"])
        data=self.one((98,token,0,meta["numel"]))
        raw=self.after["bytes"];m=self.memory.Memory(raw);node=m.node(token)
        tr=m.row(1,token);storage=m.row(2,node[27]);version=m.row(3,node[28])
        need(dtype in (0,4,5,6) and width=={0:4,4:8,5:2,6:2}[dtype] and node[72]==dtype and node[40]==incarnation,
             "complete public dtype and original owned descriptor identity")
        need(tuple(tr[2:5])==tuple(node[27:30]) and storage[5]>0 and storage[6]>0 and storage[7]==0 and version[3]>0,
             "complete current Tensor/Storage/Version rows")
        start=m.start+storage[2];need(start+storage[3]<=len(raw),"whole Storage lies in Owner")
        physical=raw[start:start+storage[3]];rank,count=node[:2];shape=list(node[12:12+rank]);strides=list(node[16:16+rank])
        logical=bytearray()
        for i in range(count):
            rem,offset=i,node[29]
            for axis in range(rank-1,-1,-1):
                offset+=(rem%shape[axis])*strides[axis]*width;rem//=shape[axis]
            need(offset+width<=len(physical),"every logical byte is owned")
            logical.extend(physical[offset:offset+width])
        need(data["payload"]==bytes(logical) and data["value"]==count==math.prod(shape),"public bytes equal complete actual owned logical bytes")
        need([meta["rank"],meta["numel"],meta["shape"],meta["strides"],meta["storage_id"],meta["version_id"],
              meta["storage_offset"],meta["storage_bytes"],meta["version"],meta["requires_grad"],leaf]
             ==[rank,count,list(node[12:16]),list(node[16:20]),node[27],node[28],node[29],storage[3],version[2],node[4],int(node[5]==0)],
             "all public low-rank metadata agrees with the complete original Owner reader")
        return dict(dtype=dtype,element_size=width,shape=shape,strides=strides,numel=count,
            storage_bytes=storage[3],storage_offset=node[29]//width,version=version[2],requires_grad=bool(node[4]),
            is_leaf=node[5]==0,is_view=bool(node[51]),retains_grad=bool(tr[7]&1),
            logical_hex=bytes(logical).hex(),storage_hex=physical.hex(),node_words=[hex(x) for x in node])
    def finish(self):
        self.s.finish()
        save(self.out/"frames.json",self.frames)

def original94_case(binary,out,wire,memory,lifetime,spec,predecessor):
    n=Observer(binary,out,wire,memory,lifetime);row=dict(name=spec["name"],spec=spec,status="FAIL",error=None)
    handles=[];released=set();result=None
    try:
        a,ah=n.create(spec["a"]);handles+=ah
        b,bh=n.create(spec["b"]);handles+=bh
        before_a=n.tensor(a);before_b=n.tensor(b)
        lifetime_before=lifetime.capture(memory,n.after["bytes"])
        row["lifetime_before_matmul"]=lifetime_before
        status,records=n.issue(wire.packet([(32,a,b)]),"matmul")
        row["observed_matmul_status"]=status
        expected=7 if predecessor and (spec["a"]["dtype"] in (5,6) or spec["b"]["dtype"] in (5,6)) else spec["error"]
        row["expected_status_for_this_image_scope"]=expected
        if status==0:
            need(len(records)==1 and records[0]["opcode"]==32,"one matmul result")
            result=records[0]["value"];handles.insert(0,result)
            observed=n.tensor(result);row["result"]=observed
            if observed["dtype"] in (4,5,6):
                node=[int(x,16) for x in observed["node_words"]]
                offsets=(32,40,48,56,72,80,88,176,184,208,248,280,288,296,312,360,384,392,400,408,584,592,600,608,616,624,640,648,656,664)
                need(all(node[x//8]==0 for x in offsets),"wide or half matmul creates no hidden AD/view/input ownership edge")
                need(not observed["requires_grad"] and observed["is_leaf"] and not observed["is_view"],"new no-gradient wide or half output semantics")
        row["input_a"]=before_a;row["input_b"]=before_b
        need(n.tensor(a)==before_a and n.tensor(b)==before_b,"all original input descriptor words and complete bytes unchanged")
        for token in ah+bh:
            if token not in released:n.one((41,token));released.add(token)
        if result is not None:
            need(n.tensor(result)==row["result"],"complete result remains owned after input release")
            n.one((41,result));released.add(result)
        need(n.one((53,))["value"]==1,"original full native Owner audit after public release")
        final=lifetime.finish(memory,n.after["bytes"],lifetime_before)
        row["final_complete_lifetime"]=final
        row["final_all_eight_live_object_counts"]=final["counts"]
        need(status==expected,"actual matmul status differs from explicit image scope")
        row["status"]="PASS_NORMAL_REQUEST_AND_COMPLETE_SELECTED_OWNER"
    except BaseException:
        row["error"]=traceback.format_exc()
    finally:
        for token in handles:
            if token not in released:
                try:n.one((41,token));released.add(token)
                except BaseException:
                    row.setdefault("cleanup_errors",[]).append(traceback.format_exc());break
        try:n.finish()
        except BaseException:row["finish_error"]=traceback.format_exc();row["status"]="FAIL"
        row["frames"]=len(n.frames);row["complete_Owner_endpoints"]=2*len(n.frames)
        row["actual_pid"]=n.s.pid;row["native_exit_code"]=n.s.exit_code
        save(out/"report.json",row)
    return row


def bounded_ad_spec(spec):
    names=("reject-F64-grad-left","reject-F64-grad-right")
    if spec["name"] not in names:return None
    raw=read(HERE/"bounded-ad-case2.json")
    need(pin(raw)==dict(bytes=1508,sha256="3d88df0c595911b4479f3405d0889dda961590bc12e83ad7631889cc4a1f4646"),"whole exact original94 two-case support boundary")
    plan=json.loads(raw);expected={x["name"]:x for x in plan["cases"]}
    need(len(expected)==2 and set(expected)==set(names) and spec==expected[spec["name"]],
         "all and only two unchanged original F64 gradient literal cases")
    need(spec["error"]==5 and spec["a"]["dtype"]==spec["b"]["dtype"]==4
         and (spec["a"]["requires"],spec["b"]["requires"]) in ((1,0),(0,1)),
         "exact two original one-sided F64 AD inputs")
    return dict(name=spec["name"],a=spec["a"]["shape"],b=spec["b"]["shape"],
        av=spec["a"]["values"],bv=spec["b"]["values"],ra=spec["a"]["requires"],rb=spec["b"]["requires"],
        seed=plan["exact_two_new_backward_seed"],implicit=False,shared=False,clear=True,early_release=False)

def case(binary,out,wire,memory,lifetime,spec,predecessor):
    ad_spec=bounded_ad_spec(spec)
    if ad_spec is None:return original94_case(binary,out,wire,memory,lifetime,spec,predecessor)
    need(not predecessor,"new exact supported domain is qualified only on the selected image")
    ad=module("ad-lifecycle")
    row=ad.execute(binary,out,0,ad_spec,wire,memory,lifetime,type("CompleteOriginalOwnerObserver",(),{"Observer":Observer}))
    passed=row["status"]=="PASS_ACTUAL_NATIVE_EXACT_INTEGER_F64_LEAF_MATMUL_AD" and row["native_exit_code"]==0
    result=dict(name=spec["name"],spec=spec,status="PASS_NORMAL_REQUEST_AND_COMPLETE_SELECTED_OWNER" if passed else "FAIL",
        error=row["error"],observed_matmul_status=0 if "output_before_retain" in row else None,
        expected_status_for_this_image_scope=0,original_expected_refusal=5,
        AD_lifecycle=row,frames=row["frames"],complete_Owner_endpoints=row["complete_Owner_endpoints"],
        actual_pid=row["actual_pid"],native_exit_code=row["native_exit_code"],
        actual_fixed94_backward_reference_present=False)
    if "before" in row:result.update(input_a=row["before"][0],input_b=row["before"][1])
    if "output_before_retain" in row:result["result"]=row["output_before_retain"]
    if "final_lifetime" in row:
        result["final_complete_lifetime"]=row["final_lifetime"]
        result["final_all_eight_live_object_counts"]=row["final_lifetime"]["counts"]
    save(out/"extended-case-report.json",result)
    return result

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--build-directory",type=Path,required=True)
    p.add_argument("--expected-source-sha256",required=True)
    p.add_argument("--predecessor",action="store_true")
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"real isolated native observer")
    out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
    build_raw=read(a.build_directory/"build.json");build=json.loads(build_raw)
    source=read(a.build_directory/"runtime.hepta");binary=a.build_directory/"heptatorch";image=read(binary)
    need(build["status"]=="PASS_NATIVE_BUILD_ONLY" and build["source_sha256"]==a.expected_source_sha256==pin(source)["sha256"]
         and build["native_sha256"]==pin(image)["sha256"] and build["functions"]==(2781 if a.predecessor else 2851),
         "entire original native build report, source and image")
    wire=module("protocol");memory=module("memory");lifetime=module("lifetime")
    cases_raw=read(HERE/"cases.json");plan=json.loads(cases_raw)
    need(pin(cases_raw)["sha256"]=="7890c4c2b0e9495a254820945130894539d7f37e6da84653c8b464cf4c93cb3f"
         and len(plan["cases"])==94,"complete fixed literal 94-case input plan")
    inputs={str(x):pin(read(x)) for x in sorted(HERE.iterdir()) if x.is_file()}
    rows=[]
    for i,spec in enumerate(plan["cases"]):
        row=case(binary,out/("%02d"%i),wire,memory,lifetime,spec,a.predecessor);rows.append(row)
        print(json.dumps(dict(index=i,name=spec["name"],status=row["status"],native_status=row.get("observed_matmul_status"),
                              frames=row["frames"])),flush=True)
    need(pin(read(binary))==pin(image) and pin(read(a.build_directory/"runtime.hepta"))==pin(source)
         and pin(read(a.build_directory/"build.json"))==pin(build_raw),"whole actual native inputs unchanged")
    for name,expected in inputs.items():need(pin(read(name))==expected,"whole observation sources unchanged")
    failures=[row["name"] for row in rows if row["status"]!="PASS_NORMAL_REQUEST_AND_COMPLETE_SELECTED_OWNER"]
    result=dict(schema="heptatorch.typed-matmul2789.actual-normal-native94-observation.v1",
       status="PASS_ALL_NORMAL_CASES_AND_COMPLETE_SELECTED_OWNER" if not failures else "FAIL_NORMAL_CASES",
       cases=94,rows=rows,failed_cases=failures,frames=sum(r["frames"] for r in rows),
       complete_Owner_endpoints=sum(r["complete_Owner_endpoints"] for r in rows),
       native_executed=True,Torch_executed=False,independent_numeric_oracle_join=False,
       complete_independent_pure_replay=False,host_expected_numeric_values_computed=False,
       predecessor=a.predecessor,source=pin(source),native=pin(image),build_report=pin(build_raw),
       inputs=inputs,full_pytorch_rewrite_complete=False)
    save(out/"report.json",result)
    print(json.dumps({k:result[k] for k in ("status","cases","failed_cases","frames","complete_Owner_endpoints")}),flush=True)
    return int(bool(failures))
if __name__=="__main__":raise SystemExit(main())
