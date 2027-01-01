#!/usr/bin/env python3
"""Normal current3124 F32/F64/Half/BFloat16 matmul with all original Owner predicates."""
import argparse,gzip,hashlib,importlib.util,json,math,re,stat,struct,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE="e43c07e24033eac642b95c043127686161d50e1425f5044527e42da03f2baa9b"
IMAGE="54f69c0944a54001caed0979463f6411fd5316239b62f277e5e4b1ea934cd08b"
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    p=Path(p);a=p.lstat()
    need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,"ordinary complete input "+str(p))
    b=p.read_bytes();z=p.lstat()
    need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable whole input")
    return b
def save(p,value):p.write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
G=load(HERE/"original/probe.py","rankn_whole_original_F64_observer")
def strides(shape):
    step=1;out=[]
    for x in reversed(shape):out.append(step);step*=max(x,1)
    return list(reversed(out))
def raw_values(spec):
    return G.module("literal_encoding").encode(spec["dtype"],spec["values"])
class Observer(G.Observer):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs);self.bases={}
    def create(self,spec):
        if spec["requires"]:
            need(len(spec["shape"])<=4 and "strides" not in spec,"explicit original low-rank gradient control")
            return super().create(spec)
        dtype=spec["dtype"];raw=raw_values(spec)
        shape=[spec["storage_count"]] if "strides" in spec else spec["shape"]
        words=[dtype,len(shape),0,len(spec["values"]),*shape,*strides(shape)]
        geo=struct.pack("<"+"Q"*len(words),*words)
        row=self.one((147,1,1,self.wire.Payload(geo),len(geo),self.wire.Payload(raw),len(raw),0))
        token=row["value"];handles=[token]
        if "strides" in spec:
            words=[dtype,len(spec["shape"]),spec["offset"],spec["storage_count"],*spec["shape"],*spec["strides"]]
            geo=struct.pack("<"+"Q"*len(words),*words)
            base=token;token=self.one((60014,1,1,base,self.wire.Payload(geo),len(geo),0,0))["value"]
            handles.insert(0,token);self.bases[token]=base
        return token,handles
    def tensor(self,token):
        prior=self.memory.Memory(self.after["bytes"]).node(token)
        if prior[0]<=4 and prior[4]:
            return super().tensor(token)
        q=self.one((147,1,2,token))["payload"]
        data=self.one((147,1,3,token))
        raw=self.after["bytes"];m=self.memory.Memory(raw);node=m.node(token)
        tr=list(m.row(1,token));storage=list(m.row(2,node[27]));version=list(m.row(3,node[28]))
        rank,count=node[:2];dtype=node[72];width={0:4,1:1,2:8,4:8,5:2,6:2}[dtype]
        need(0<=rank<=64 and len(q)==112+16*rank,"whole original rank-N query length")
        query=list(struct.unpack("<"+"Q"*(14+2*rank),q))
        geo_observation=None
        if rank>4:
            need(node[12]==5931051888428469041 and node[14]==64+16*rank and node[15]==tr[6]
                 and node[16]==node[40] and node[17]==rank and list(node[18:20])==[0,0],"all original extended descriptor geometry fields")
            hold=list(m.row(6,node[13]));gs=list(m.row(2,hold[2]));size=64+16*rank
            need(hold[3:]==[1,4,tr[6],node[40],size],"complete registered private geometry hold and actual descriptor incarnation")
            need(gs[3]==gs[4]==size and gs[5:]==[1,1,0],"whole original private geometry Storage and ownership")
            at=m.start+gs[2];need(0<=at<=len(raw)-size,"entire original geometry lies in Owner")
            geo=raw[at:at+size];header=list(struct.unpack_from("<8Q",geo))
            need(header==[5931051888428470065,1,rank,tr[6],node[40],count,size,0],"every original geometry header word")
            shape=list(struct.unpack_from("<"+"Q"*rank,geo,64));steps=list(struct.unpack_from("<"+"Q"*rank,geo,64+8*rank))
            geo_observation=dict(hold_token=node[13],hold_row=hold,storage_token=hold[2],storage_row=gs,
                                 complete_geometry=pin(geo),geometry_hex=geo.hex(),header=header)
        else:
            shape=list(node[12:12+rank]);steps=list(node[16:16+rank])
        need(query[14:14+rank]==shape and query[14+rank:]==steps and math.prod(shape)==count,
             "every public rank-N shape/stride/count equals complete physical geometry")
        need(tuple(tr[2:5])==tuple(node[27:30]) and storage[5]>0 and storage[6]>0 and storage[7]==0
             and version[3]>0 and tr[5]==storage[3]-node[29],"complete Tensor/Storage/Version ownership rows")
        need(node[2]==(1<<63)+storage[2]+node[29] and node[29]%width==0,"exact original relative data pointer and offset")
        need(0<=m.start+storage[2]<=len(raw)-storage[3],"whole physical Storage bounds")
        physical=raw[m.start+storage[2]:m.start+storage[2]+storage[3]]
        logical=bytearray()
        for i in range(count):
            rem=i;offset=node[29]
            for axis in range(rank-1,-1,-1):
                offset+=(rem%shape[axis])*steps[axis]*width;rem//=shape[axis]
            need(rem==0 and offset+width<=len(physical),"each logical element within complete original Storage")
            logical.extend(physical[offset:offset+width])
        need(data["payload"]==bytes(logical) and data["value"]==token and len(data["payload"])==count*width,"all public rank-N data and returned public Tensor token equal complete owned input")
        base=self.bases.get(token,0)
        need(query[:11]==[1,dtype,rank,count,node[29]//width,storage[3]//width,node[27],node[28],version[2],node[4],node[51]]
             and query[11]==base and query[12:14]==([node[13],node[14]] if rank>4 else [0,0]),
             "all14 public rank-N query fields equal actual descriptors and literal alias source")
        if base:
            bn=m.node(base);br=list(m.row(1,base))
            need(bn[27:29]==node[27:29] and node[51]==1 and node[80]==br[6]
                 and node[81]==bn[40] and node[82]==version[2] and node[83]==1
                 and bn[40]<node[40] and bn[51]==bn[83]==0 and bn[72]==dtype
                 and bn[26]==bn[75]==1 and storage[5]==version[3]==2,
                 "whole actual AsStrided root edge, incarnation, version, child count, incoming edge and both storage owners")
        else:need(node[51]==0 and node[83]==0,"ordinary rank-N tensor has no hidden view base")
        return dict(dtype=dtype,element_size=width,shape=shape,strides=steps,numel=count,
                    storage_bytes=storage[3],storage_offset=node[29]//width,version=version[2],
                    requires_grad=bool(node[4]),is_leaf=node[5]==0,is_view=bool(node[51]),retains_grad=bool(tr[7]&1),
                    logical_hex=bytes(logical).hex(),storage_hex=physical.hex(),node_words=[hex(x) for x in node],
                    registered_geometry=geo_observation)
    def release(self,token):
        node=self.memory.Memory(self.after["bytes"]).node(token)
        if node[0]<=4 and node[4]:self.one((41,token))
        else:self.one((147,1,5,token))
def literal(spec,observed):
    need(observed["shape"]==spec["shape"] and observed["dtype"]==spec["dtype"]
         and observed["requires_grad"]==bool(spec["requires"]) and observed["version"]==0,
         "complete actual literal input metadata")
    expected=raw_values(spec);need(observed["storage_hex"]==expected.hex(),"every actual physical literal input byte")
    need(observed["strides"]==spec.get("strides",strides(spec["shape"]))
         and observed["storage_offset"]==spec.get("offset",0),"literal input shape/stride/offset")
def case(binary,out,wire,memory,lifetime,spec):
    n=Observer(binary,out,wire,memory,lifetime)
    row=dict(name=spec["name"],spec=spec,status="FAIL",error=None)
    handles=[];released=set();result=None
    try:
        a,ah=n.create(spec["a"]);handles+=ah;b,bh=n.create(spec["b"]);handles+=bh
        before_a=n.tensor(a);before_b=n.tensor(b);literal(spec["a"],before_a);literal(spec["b"],before_b)
        row["input_a"]=before_a;row["input_b"]=before_b
        initial=lifetime.capture(memory,n.after["bytes"]);row["lifetime_before_matmul"]=initial
        status,records=n.issue(wire.packet([(32,a,b)]),"matmul");row["observed_matmul_status"]=status
        if status==0:
            need(len(records)==1 and records[0]["opcode"]==32,"one actual original-opcode matmul result")
            result=records[0]["value"];handles.insert(0,result);observed=n.tensor(result);row["result"]=observed
            node=[int(x,16) for x in observed["node_words"]]
            offsets=(24,32,40,48,56,72,80,88,176,184,208,248,280,288,296,312,360,384,392,400,408,584,592,600,608,616,624,640,648,656,664)
            legacy_f32 = spec["a"]["dtype"] == spec["b"]["dtype"] == 0 and 1 <= len(spec["a"]["shape"]) <= 4 and 1 <= len(spec["b"]["shape"]) <= 4
            if legacy_f32:
                expected_batch_rank = max(0, len(spec["a"]["shape"]) - 2, len(spec["b"]["shape"]) - 2)
                need(node[176//8] == expected_batch_rank and node[184//8] == spec["a"]["shape"][-1],
                     "unchanged low-rank F32 matmul whole original batch-rank and contraction-K metadata")
                need(all(node[x//8] == 0 for x in offsets if x not in (176,184)) and not observed["requires_grad"] and observed["is_leaf"] and not observed["is_view"],
                     "unchanged low-rank F32 result has every original AD, view, and input-retention edge zero")
            else:
                need(all(node[x//8]==0 for x in offsets) and not observed["requires_grad"] and observed["is_leaf"] and not observed["is_view"],
                     "new high-rank result has no AD, view, or input-retention edge")
        need(n.tensor(a)==before_a and n.tensor(b)==before_b,"all complete input words and physical bytes unchanged")
        for token in ah+bh:
            if token not in released:n.release(token);released.add(token)
        if result is not None:
            need(n.tensor(result)==row["result"],"entire high-rank result remains owned after all input releases")
            n.release(result);released.add(result)
        need(n.one((53,))["value"]==1,"unchanged native full Owner audit")
        row["final_complete_lifetime"]=lifetime.finish(memory,n.after["bytes"],initial)
        need(status==spec["error"],"actual native matmul status matches exact declared domain")
        row["status"]="PASS_NORMAL_RANKN_REQUEST_AND_COMPLETE_OWNER"
    except BaseException:row["error"]=traceback.format_exc()
    finally:
        for token in handles:
            if token not in released:
                try:n.release(token);released.add(token)
                except BaseException:row.setdefault("cleanup_errors",[]).append(traceback.format_exc());break
        try:n.finish()
        except BaseException:row["finish_error"]=traceback.format_exc();row["status"]="FAIL"
        row["frames"]=len(n.frames);row["complete_Owner_endpoints"]=2*len(n.frames)
        row["actual_pid"]=n.s.pid;row["native_exit_code"]=n.s.exit_code
        if row["native_exit_code"]!=0:row["status"]="FAIL"
        save(out/"report.json",row)
    return row
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual -I -S -B with assertions")
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--build",type=Path,required=True);p.add_argument("--source-index-sha256",required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    index_raw=read(HERE/"source-index.json");need(pin(index_raw)["sha256"]==a.source_index_sha256,"entire frozen observer source index")
    index=json.loads(index_raw);all_files={p.relative_to(HERE).as_posix() for p in HERE.rglob("*") if p.is_file()}
    need(all_files==set(index["files"])|{"source-index.json"},"entire source package census")
    inputs={str(HERE/"source-index.json"):pin(index_raw)}
    for name,want in index["files"].items():
        b=read(HERE/name);need(pin(b)==want,"entire observer source "+name);inputs[str(HERE/name)]=want
    build_raw=read(a.build/"build.json");build=json.loads(build_raw);source=read(a.build/"runtime.hepta");image=read(a.build/"heptatorch")
    need(build["status"]=="PASS_NATIVE_BUILD_ONLY" and build["functions"]==3124 and build["units_planned"]==59
         and build["source_sha256"]==pin(source)["sha256"]==SOURCE and build["native_sha256"]==pin(image)["sha256"]==IMAGE
         and not build["objects_reused"] and build["all_inputs_unchanged"],"same complete actual cold build, source and image")
    contract_raw=read(HERE/"original-true-asstrided-contracts.json");contracts=json.loads(contract_raw)
    need(len(contracts)==10,"all ten complete original AsStrided and release contracts")
    complete_functions={m[1]:m[0] for m in re.finditer(r"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",source.decode(),re.M)}
    for name,body in contracts.items():need(complete_functions[name]==body,"complete original AsStrided contract "+name)
    for path,b in ((a.build/"build.json",build_raw),(a.build/"runtime.hepta",source),(a.build/"heptatorch",image)):inputs[str(path)]=pin(b)
    plan=json.loads(read(HERE/"cases.json"));need(len(plan["cases"])==352 and plan["success_cases"]==312 and plan["refusal_cases"]==40,"whole fixed literal352 floating plan")
    a.output.mkdir(parents=True,exist_ok=False);wire=G.module("protocol");memory=G.module("memory");lifetime=G.module("lifetime")
    rows=[]
    for i,spec in enumerate(plan["cases"]):
        row=case(a.build/"heptatorch",a.output/("%02d"%i),wire,memory,lifetime,spec);rows.append(row)
        print(json.dumps(dict(index=i,name=spec["name"],status=row["status"],native_status=row.get("observed_matmul_status"),frames=row["frames"])),flush=True)
    for name,want in inputs.items():need(pin(read(name))==want,"all original observer and build inputs unchanged")
    failed=[r["name"] for r in rows if r["status"]!="PASS_NORMAL_RANKN_REQUEST_AND_COMPLETE_OWNER"]
    report=dict(schema="heptatorch.rankn-floating352.actual-native-owner.v1",
        status="PASS_ALL352_FLOATING_MATMUL_CASES_AND_COMPLETE_OWNER" if not failed else "FAIL_RANKN_NATIVE_OR_OBSERVATION",
        cases=352,rows=rows,failed_cases=failed,frames=sum(r["frames"] for r in rows),
        complete_Owner_endpoints=sum(r["complete_Owner_endpoints"] for r in rows),
        expected_supported_forward_cases=312,shape_dtype_refusals=24,unsupported_gradient_refusals=8,native_resource_refusals=8,
        inputs=inputs,source=pin(source),native=pin(image),build_report=pin(build_raw),
        native_executed=True,Torch_executed=False,host_expected_numeric_values_computed=False,
        independent_numeric_oracle_join=False,complete_independent_pure_replay=False,full_pytorch_rewrite_complete=False)
    save(a.output/"report.json",report)
    print(json.dumps({k:report[k] for k in ("status","cases","failed_cases","frames","complete_Owner_endpoints")}),flush=True)
    return int(bool(failed))
if __name__=="__main__":raise SystemExit(main())
