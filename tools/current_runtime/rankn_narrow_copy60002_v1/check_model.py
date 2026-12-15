#!/usr/bin/env python3
"""Execute authored HIA text in a bounded development interpreter.
This checks the real SSA instructions and inherited indexing helpers against
an independently enumerated coordinate model. Allocation and descriptor services
are explicit fixtures: this is not native, Torch, or whole-Owner qualification.
"""
import argparse, hashlib, itertools, json, math, re, struct
from pathlib import Path
MASK=(1<<64)-1
PFX="rankn_narrow_copy"
TYPES={0:4,1:1,2:8,4:8,5:2,6:2}
FUNCTION=re.compile(r"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",re.M)

def need(ok,message):
    if not ok: raise AssertionError(message)

def functions(text):
    return {m[1]:m[0] for m in FUNCTION.finditer(text)}

def canonical(shape):
    out=[0]*len(shape);step=1
    for i in reversed(range(len(shape))):
        out[i]=step
        if i: step*=max(1,shape[i])
        if step>(1<<63)-1: raise ValueError("canonical stride overflow")
    return out

def coords(shape):
    return itertools.product(*(range(n) for n in shape))

def iscontiguous(shape,strides):
    if math.prod(shape)<=1: return True
    expected=1
    for n,s in reversed(list(zip(shape,strides))):
        if n==1: continue
        if s!=expected: return False
        expected*=n
    return True

class Machine:
    def __init__(self, bodies, recipe, fail_allocation=None):
        self.bodies=bodies;self.mem=bytearray(2<<20);self.next=16384
        self.nodes={};self.allocations=0;self.fail_allocation=fail_allocation
        self.steps=0;self.calls={};self.writes=[]
        width=TYPES[recipe["dtype"]];shape=recipe["shape"];strides=recipe["strides"]
        raw=bytes.fromhex(recipe["raw_hex"])
        data=1024;self.mem[data:data+len(raw)]=raw
        shape_at=2048;stride_at=shape_at+8*len(shape);ptr=8192
        for i,n in enumerate(shape): self.put(shape_at+8*i,n)
        for i,n in enumerate(strides): self.put(stride_at+8*i,n)
        self.put(ptr,len(shape));self.put(ptr+8,math.prod(shape))
        self.put(ptr+16,data+recipe["offset"]*width);self.put(ptr+232,recipe["offset"]*width)
        self.put(ptr+576,recipe["dtype"])
        self.nodes[1]=dict(ptr=ptr,shape=shape_at,strides=stride_at,dtype=recipe["dtype"],
            storage_start=data,storage_bytes=len(raw),storage_id=1,version_id=1,version=0)
        self.original=bytes(self.mem)
    def get(self,p): need(0<=p<=len(self.mem)-8,"u64 read bound");return struct.unpack_from("<Q",self.mem,p)[0]
    def put(self,p,v): need(0<=p<=len(self.mem)-8,"u64 write bound");struct.pack_into("<Q",self.mem,p,v&MASK)
    def allocate(self,n):
        self.allocations+=1
        if self.fail_allocation==self.allocations:
            self.put(0,3);return 0
        p=self.next;self.next+=(n+7)//8*8+16
        need(self.next<len(self.mem),"fixture memory bound")
        self.put(80,self.allocations);return p
    def service(self,name,a):
        if name=="getw": return self.get(a[1])
        if name=="putw": self.put(a[1],a[2]);return 1
        if name=="dptr": return self.nodes[a[1]]["ptr"]
        if name=="rankn_shape_base":return self.nodes[a[1]]["shape"]
        if name=="rankn_stride_base":return self.nodes[a[1]]["strides"]
        if name=="tensor_dtype":return self.nodes[a[1]]["dtype"]
        if name=="dtype_width":return TYPES.get(a[0],0)
        if name=="terror":
            if self.get(0)==0:self.put(0,a[1])
            return 0
        if name=="rankn_views_admit":return 1
        if name=="rankn_i64_dim_normalize":
            rank,dim=a[1:];dim=dim if dim<1<<63 else dim-(1<<64)
            if not -rank<=dim<rank:self.put(0,2);return 0
            return dim%rank+1
        if name=="alloc":return self.allocate(a[1])
        if name=="rankn_clone_common_available":
            node=self.nodes[a[1]];available=(node["storage_bytes"]-self.get(node["ptr"]+232))//TYPES[node["dtype"]]
            if available==0:self.put(0,9)
            return available
        if name=="typed_load":
            _,at,width=a;need(0<=at<=len(self.mem)-width,"typed source bound")
            return int.from_bytes(self.mem[at:at+width],"little")
        if name=="typed_store":
            _,at,width,value=a;need(0<=at<=len(self.mem)-width,"typed dest bound")
            self.mem[at:at+width]=(value&((1<<(8*width))-1)).to_bytes(width,"little")
            self.writes.append((at,width));return 1
        if name=="rankn_make_descriptor":
            _,dtype,rank,count,storage,offset,geo,hold,source=a
            need(source==0 and offset==0 and storage==count,"new independent canonical descriptor")
            ptr=self.allocate(768)
            if self.get(0):return 0
            data=self.allocate(storage*TYPES[dtype])
            if self.get(0):return 0
            node=len(self.nodes)+1
            self.put(ptr,rank);self.put(ptr+8,count);self.put(ptr+16,data);self.put(ptr+576,dtype)
            self.nodes[node]=dict(ptr=ptr,shape=geo+64,strides=geo+64+8*rank,dtype=dtype,
                storage_start=data,storage_bytes=storage*TYPES[dtype],storage_id=node,version_id=node,version=0)
            return node
        if name=="rankn_descriptor_valid":
            node=self.nodes[a[1]];p=node["ptr"];rank=self.get(p)
            shape=[self.get(node["shape"]+8*i) for i in range(rank)]
            strides=[self.get(node["strides"]+8*i) for i in range(rank)]
            return int(math.prod(shape)==self.get(p+8) and strides==canonical(shape) and
                node["storage_bytes"]==math.prod(shape)*TYPES[node["dtype"]])
        raise ValueError("unimplemented fixture service "+name)
    def run(self,name,*a):
        self.calls[name]=self.calls.get(name,0)+1
        if name not in self.bodies: return self.service(name,a)
        text=self.bodies[name];matches=list(re.finditer(r"^block (\w+)\(([^\n]*)\)\n",text,re.M))
        blocks={}
        for i,m in enumerate(matches):
            names=[x.split(":")[0] for x in m[2].split(",") if x]
            lines=text[m.end():matches[i+1].start() if i+1<len(matches) else len(text)-4].splitlines()
            blocks[m[1]]=(names,lines)
        block=re.search(r" entry\((\w+)\)",text)[1];args=list(a)
        while True:
            names,lines=blocks[block];need(len(names)==len(args),"block arity")
            values=dict(zip(names,args))
            for line in lines:
                self.steps+=1;need(self.steps<2000000,"bounded interpreter steps")
                m=re.fullmatch(r"  (\w+):(\w+) = (\S+)\(([^)]*)\)(?: (.+))?",line)
                if m:
                    out,typ,op,argstr,attrs=m.groups();aa=[values[x] for x in argstr.split(",") if x]
                    attrs=json.loads(attrs) if attrs else {}
                    if op=="const":v=attrs["value"]
                    elif op=="call":v=self.run(attrs["function"],*aa)
                    elif op=="select":v=aa[1] if aa[0] else aa[2]
                    elif op=="int.add.wrap":v=(aa[0]+aa[1])&MASK
                    elif op=="int.sub.wrap":v=(aa[0]-aa[1])&MASK
                    elif op=="int.mul.wrap":v=(aa[0]*aa[1])&MASK
                    elif op=="int.div.checked":v=aa[0]//aa[1]
                    elif op=="int.rem.checked":v=aa[0]%aa[1]
                    elif op=="bit.or":v=aa[0]|aa[1]
                    elif op=="bool.and":v=aa[0] and aa[1]
                    elif op=="bool.or":v=aa[0] or aa[1]
                    elif op.startswith("compare."):
                        v={"eq":lambda x,y:x==y,"ne":lambda x,y:x!=y,"lt":lambda x,y:x<y,
                           "le":lambda x,y:x<=y,"gt":lambda x,y:x>y,"ge":lambda x,y:x>=y}[op[8:]](*aa)
                    else:raise ValueError("unsupported instruction "+op)
                    values[out]=v;continue
                if line.startswith("  ret("):return values[line[6:-1]]
                if line.startswith("  jump "):
                    target,alist=re.fullmatch(r"  jump (\w+)\(([^)]*)\)",line).groups()
                elif line.startswith("  branch "):
                    cond,y,ya,n,na=re.fullmatch(r"  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)",line).groups()
                    target,alist=(y,ya) if values[cond] else (n,na)
                else:raise ValueError("unparsed HIA instruction "+line)
                block=target;args=[values[x] for x in alist.split(",") if x];break
            else:raise ValueError("missing terminator")
    def result(self,node):
        n=self.nodes[node];rank=self.get(n["ptr"]);shape=[self.get(n["shape"]+8*i) for i in range(rank)]
        strides=[self.get(n["strides"]+8*i) for i in range(rank)]
        data=n["storage_start"];raw=bytes(self.mem[data:data+n["storage_bytes"]])
        return dict(shape=shape,strides=strides,raw_hex=raw.hex(),storage_id=n["storage_id"],version_id=n["version_id"],version=n["version"])

def oracle(r):
    shape=r["shape"];rank=len(shape);dim=r["dim"]
    if not rank:return 7,None
    if dim>=rank:return 7,None
    if dim < -rank:return 2,None
    axis=dim%rank;start=r["start"];length=r["length"];size=shape[axis]
    if not -size<=start<=size:return 2,None
    if length<0:return 7,None
    if start<0:start+=size
    if start+length>size:return 7,None
    outshape=shape[:];outshape[axis]=length
    try:strides=canonical(outshape)
    except ValueError:return 2,None
    width=TYPES[r["dtype"]];raw=bytes.fromhex(r["raw_hex"]);out=bytearray()
    normalize=r["dtype"]==1 and not iscontiguous(shape,r["strides"])
    for coord in coords(outshape):
        origin=list(coord);origin[axis]+=start
        index=r["offset"]+sum(x*s for x,s in zip(origin,r["strides"]))
        word=raw[index*width:(index+1)*width]
        need(len(word)==width,"independent oracle source extent")
        out.extend(bytes([int(any(word))]) if normalize else word)
    return 0,dict(shape=outshape,strides=strides,raw_hex=out.hex())

def recipes():
    geometries=[]
    for rank in [1,2,3,4,5,8,16,64]:
        shape=[1]*rank;shape[0]=3;shape[-1]=4
        if rank==1:shape=[7]
        dense=canonical(shape)
        layouts=[("dense",dense),("gapped",[2*x for x in dense]),("broadcast",[0]*rank)]
        if rank>1:
            trans=dense[:];trans[0]=1;trans[-1]=shape[0]
            layouts += [("transposed",trans),("singleton-free",[17 if n==1 else st for n,st in zip(shape,dense)])]
        for label,strides in layouts:
            geometries.append((rank,label,shape,strides,2))
        empty=shape[:];empty[-1]=0
        geometries.append((rank,"empty",empty,canonical(empty),7))
    out=[]
    for dtype in TYPES:
        width=TYPES[dtype]
        for rank,label,shape,strides,offset in geometries:
            count=math.prod(shape)
            extent=offset+1+sum((n-1)*s for n,s in zip(shape,strides)) if count else 0
            # Every raw byte, including NaN payloads and noncanonical Bool, is retained.
            raw=bytes((i*37+255)%256 for i in range(max(0,extent)*width))
            for dim in sorted(set([0,rank-1,-rank,-1])):
                size=shape[dim%rank]
                ranges=[(0,size),(size,0),(0,0)]
                if size:ranges += [(-size,size),(-1,1),(0,1)]
                for start,length in ranges:
                    out.append(dict(dtype=dtype,shape=shape,strides=strides,offset=offset,dim=dim,
                        start=start,length=length,raw_hex=raw.hex(),layout=label))
    # Refusals are independent of any expected native status normalization.
    for dim,start,length in [(3,0,1),(-4,0,1),(0,-4,1),(0,4,0),(0,0,-1),(0,1,3),
                             (3,-4,-1),(-4,4,-1),(0,-4,-1),(0,4,-1)]:
        out.append(dict(dtype=0,shape=[3,2,1],strides=[2,1,1],offset=0,dim=dim,start=start,length=length,
            raw_hex=bytes(range(24)).hex(),layout="refusal"))
    out.append(dict(dtype=0,shape=[],strides=[],offset=0,dim=0,start=0,length=1,raw_hex="0000803f",layout="scalar-refusal"))
    return out

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--source",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    raw=a.source.read_bytes();bodies=functions(raw.decode())
    cases=recipes();results=[];failures=0
    for i,r in enumerate(cases):
        status,expected=oracle(r);vm=Machine(bodies,r)
        node=vm.run(PFX+"_tensor",0,1,r["dim"]&MASK,r["start"]&MASK,r["length"]&MASK)
        need(vm.get(0)==status,f"status case{i} expected{status} got{vm.get(0)}")
        if status:
            need(node==0,f"error has no result case{i}");failures+=1
        else:
            actual=vm.result(node)
            need({k:actual[k] for k in expected}==expected,f"data/geometry case{i}")
            need(actual["storage_id"]!=1 and actual["version_id"]!=1 and actual["version"]==0,"fresh fixture identity")
        need(vm.mem[1024:1024+len(bytes.fromhex(r["raw_hex"]))]==vm.original[1024:1024+len(bytes.fromhex(r["raw_hex"]))],"source bytes unchanged")
        results.append(dict(case=i,status=status,allocations=vm.allocations,instructions=vm.steps,
            result_sha256=hashlib.sha256(bytes.fromhex(expected["raw_hex"])).hexdigest() if expected else None))
    # A failure at each actual new allocation call must return no result.
    allocation=[]
    base=next(x for x in cases if x["dtype"]==1 and x["layout"]=="gapped" and x["length"]>0)
    for at in [1,2,3]:
        vm=Machine(bodies,base,at);node=vm.run(PFX+"_tensor",0,1,base["dim"]&MASK,base["start"]&MASK,base["length"])
        need(node==0 and vm.get(0)==3,"allocation failure propagation")
        allocation.append(dict(allocation=at,error=vm.get(0),returned=node))
    result=dict(schema="heptatorch.narrow-copy.literal-HIA-model.v1",status="PASS_SOURCE_INSTRUCTION_MODEL_ONLY",
        source=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),cases=len(cases),refusals=failures,
        allocation_failures=allocation,results=results,source_recipe_sha256=hashlib.sha256(json.dumps(cases,sort_keys=True).encode()).hexdigest(),
        HIA_instructions_interpreted=True,native_executed=False,Torch_executed=False,
        allocation_services="explicit fixture, not real Owner; actual all-eight-table and rollback qualification remains pending",
        upstream_expectations="independent coordinates and frozen TensorShape source semantics, not actual Torch results")
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/"report.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    (a.output/"recipes.json").write_text(json.dumps(cases,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:result[k] for k in ["status","cases","refusals","allocation_failures","native_executed","Torch_executed"]},sort_keys=True))
if __name__=="__main__":main()
