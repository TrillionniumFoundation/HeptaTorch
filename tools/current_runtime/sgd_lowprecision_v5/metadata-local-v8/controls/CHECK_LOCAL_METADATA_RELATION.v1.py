#!/usr/bin/env python3
"""Check complete metadata-local source relations without running HIA or Torch.

Pure-call repetition is removed only after its first successful evaluation
in the same immutable-buffer epoch.  The checker keeps the ordered first
potentially trapping call/checked-operation trace and every branch outcome.
"""
import argparse, copy, hashlib, json, os, re, resource, signal, time, types
from pathlib import Path

MASK=(1<<64)-1
OLD=(15794403,"e64d22676ec9fe55c202d6e542b6695f10b90e69e231cf90d6f1c53a11d004f5")
NEW=(15800068,"944ef40aff613b22b1c8e215c95dd2bb4c425e31f7741dc41c28c9d299051beb")
PAT=re.compile(r"^fn (\w+)\([^\n]*\) -> [^\n]* entry\([^\n]*\)\n.*?^end\n",re.M|re.S)
INLINE={"rankn_shape_base","rankn_stride_base","r43_local_getw_silu_inplace_f32_forward_v1","r57_sgd_lowp_metadata_bases_v8"}
ROOTS=["dptr","getw","rankn_shape_base","rankn_stride_base","private_hold","so_storage_live","dtype_width","rankn_checked_linear_offset","r43_local_getw_silu_inplace_f32_forward_v1","r57_sgd_lowp_lane_v5"]
CHANGED={"r57_sgd_lowp_node_valid_v5","r57_sgd_lowp_lane_v5","r57_sgd_lowp_loop_v5","r57_sgd_lowp_checked_load_v5","r57_sgd_lowp_read_pair_v6","r57_sgd_lowp_store_address_v6"}
ADDED={"r57_sgd_lowp_metadata_bases_v8","r57_sgd_lowp_local_address_v8","r57_sgd_lowp_lane_pair_v8"}

def need(x,m):
    if not x: raise AssertionError(m)

def pin(b):
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())

def enc(v):
    return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def bodies(raw):
    hits=list(PAT.finditer(raw.decode()));d={m[1]:m[0]for m in hits}
    need(len(d)==len(hits),"all complete function bodies unique")
    return d

def physical(p):
    s=p.stat()
    return {k:getattr(s,k)for k in("st_dev","st_ino","st_size","st_mode","st_nlink","st_uid","st_gid","st_mtime_ns","st_ctime_ns")}

def read(p,want=None):
    st=physical(p);b=p.read_bytes()
    need(physical(p)==st,"full stable source input")
    if want:need((len(b),pin(b)["sha256"])==want,"exact whole source input")
    return b,dict(path=str(p),content=pin(b),physical=st)

def save(root,name,raw):
    p=root/name
    with p.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
    need(p.read_bytes()==raw,"full source-proof output readback")
    return pin(raw)

def closure(defs,roots,parse):
    todo=list(roots);closed={}
    while todo:
        n=todo.pop()
        if n in closed:continue
        need(n in defs,"every transitive original provider present")
        f=parse(defs[n]);closed[n]=defs[n]
        for block in f["blocks"].values():
            for ins in block["code"]:
                if ins[0]!="op":continue
                op=ins[2]
                need(op in ("const","call","select","buffer.load","buffer.len")or op.startswith(("compare.","bool.","bit.","int.")),"readonly deterministic opcode closure")
                if op=="call":todo.append(ins[4]["function"])
    return closed

def state():
    return dict(conditions={},seen=set(),events=[],epoch=0)

def term(op,values,attr):
    return (op,tuple(values),json.dumps(attr,sort_keys=True,separators=(",",":")))

def calculate(op,a,attr,st):
    if op=="const":return attr["value"]
    if op=="compare.eq"and a[0]==a[1]:return True
    if op=="compare.ne"and a[0]==a[1]:return False
    if op=="bool.and":
        if False in a:return False
        if a[0] is True:return a[1]
        if a[1] is True:return a[0]
    if op=="bool.or":
        if True in a:return True
        if a[0] is False:return a[1]
        if a[1] is False:return a[0]
    if op=="bool.not"and type(a[0])is bool:return not a[0]
    if op=="select"and type(a[0])is bool:return a[1]if a[0]else a[2]
    if all(type(x)in(int,bool)for x in a):
        if op.startswith("compare."):
            return {"eq":lambda:a[0]==a[1],"ne":lambda:a[0]!=a[1],"lt":lambda:a[0]<a[1],"le":lambda:a[0]<=a[1],"gt":lambda:a[0]>a[1],"ge":lambda:a[0]>=a[1]}[op[8:]]()
        if op in ("bit.and","bit.or","bit.xor"):
            return {"bit.and":lambda:a[0]&a[1],"bit.or":lambda:a[0]|a[1],"bit.xor":lambda:a[0]^a[1]}[op]()
        if op.startswith("int.")and op.endswith(".wrap"):
            return {"int.add.wrap":lambda:(a[0]+a[1])&MASK,"int.sub.wrap":lambda:(a[0]-a[1])&MASK,"int.mul.wrap":lambda:(a[0]*a[1])&MASK}[op]()
    x=term(op,a,attr)
    if op.startswith("int.")and op.endswith(".checked"):
        st["events"].append(("checked",x))
    return st["conditions"].get(x,x)

class Symbolic:
    def __init__(self,defs,V,pure):
        self.defs=defs;self.V=V;self.pure=pure;self.parsed={};self.transitions=0

    def parsed_fn(self,name):
        if name not in self.parsed:self.parsed[name]=self.V.parse(self.defs[name])
        return self.parsed[name]

    def run(self,name,values,st,stop=None,force_inline=False):
        if not force_inline and name not in INLINE:
            if name in self.pure:
                key=("readonly-call",name,tuple(values),st["epoch"])
                if key not in st["seen"]:
                    st["events"].append(key);st["seen"].add(key)
                return [(st,(("value",key),))]
            need(name=="terror","only exact unchanged terminal write callee may be opaque")
            key=("ordered-write-call",name,tuple(values),st["epoch"])
            st["events"].append(key);st["epoch"]+=1;st["seen"].clear()
            return [(st,(("value",key),))]
        f=self.parsed_fn(name);pending=[(f["entry"],tuple(values),st)];finished=[]
        while pending:
            label,vs,s=pending.pop();self.transitions+=1;need(self.transitions<20000,"finite symbolic source boundary")
            if label==stop:
                finished.append((s,("jump",label,vs)));continue
            block=f["blocks"][label];need(len(vs)==len(block["params"]),"whole block edge arity")
            active=[(dict(zip([n for n,t in block["params"]],vs)),s)]
            for ins in block["code"]:
                if ins[0]=="op":
                    next_active=[]
                    for scope,current in active:
                        _,outs,op,args,attr=ins;av=[scope[n]for n in args]
                        if op=="call":results=self.run(attr["function"],av,current)
                        else:results=[(current,(calculate(op,av,attr,current),))]
                        for ns,result in results:
                            need(len(result)==len(outs),"whole symbolic result arity")
                            cp=dict(scope);cp.update({n:v for(n,t),v in zip(outs,result)});next_active.append((cp,ns))
                    active=next_active
                elif ins[0]=="jump":
                    for scope,current in active:pending.append((ins[1],tuple(scope[n]for n in ins[2]),current))
                    active=[];break
                elif ins[0]=="branch":
                    for scope,current in active:
                        test=scope[ins[1]];known=test if type(test)is bool else current["conditions"].get(test)
                        choices=[known]if type(known)is bool else[False,True]
                        for choice in choices:
                            ns=copy.deepcopy(current)
                            if type(test)is not bool:ns["conditions"][test]=choice
                            target,args=(ins[2],ins[3])if choice else(ins[4],ins[5])
                            pending.append((target,tuple(scope[n]for n in args),ns))
                    active=[];break
                elif ins[0]=="ret":
                    for scope,current in active:finished.append((current,tuple(scope[n]for n in ins[1])))
                    active=[];break
                else:raise AssertionError("unsupported complete source operation")
            need(not active,"whole source terminator")
        return finished

def normalized(results):
    rows=[]
    for st,result in results:
        rows.append(dict(conditions=sorted([[k,v]for k,v in st["conditions"].items()],key=repr),ordered_first_potential_traps=st["events"],memory_epoch=st["epoch"],result=result))
    return sorted(rows,key=lambda r:json.dumps(r,sort_keys=True,separators=(",",":")))

PAIR_REFERENCE="""fn pair_reference(s:mutbuf,left:u64,right:u64,index:u64,left_mask:u64,right_mask:u64) -> (u64,u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,left:u64,right:u64,index:u64,left_mask:u64,right_mask:u64)
  a:u64 = call(s,left,index,left_mask) {"function":"r57_sgd_lowp_lane_v5"}
  b:u64 = call(s,right,index,right_mask) {"function":"r57_sgd_lowp_lane_v5"}
  ret(a,b)
end
"""

def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for n in("old","new","vm","output"):ap.add_argument("--"+n,type=Path,required=True)
    a=ap.parse_args();resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
    start,cpu=time.monotonic(),time.process_time();a.output.mkdir(parents=True,exist_ok=False)
    ob,oi=read(a.old,OLD);nb,ni=read(a.new,NEW);vb,vi=read(a.vm,(7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"))
    V=types.ModuleType("unchanged_original_source_parser");V.__file__=str(a.vm);exec(compile(vb,str(a.vm),"exec"),V.__dict__)
    old,new=bodies(ob),bodies(nb)
    need(len(old)==4541 and len(new)==4544 and set(new)-set(old)==ADDED and set(old)<=set(new),"complete exact populations")
    actual={n for n in old if old[n]!=new[n]};need(actual==CHANGED,"exact six changed whole bodies")
    for n in old:
        before,after=V.HEAD.fullmatch(old[n].splitlines()[0]),V.HEAD.fullmatch(new[n].splitlines()[0])
        need((before[2],before[3],before[4])==(after[2],after[3],after[4]),"all old complete parameter/return/effect signatures unchanged")
    pure_old=closure(old,ROOTS,V.parse);pure_new=closure(new,ROOTS+["r57_sgd_lowp_metadata_bases_v8"],V.parse)
    for n in set(pure_old)&set(pure_new)-{"r57_sgd_lowp_lane_v5"}:need(pure_old[n]==pure_new[n],"all original readonly providers unchanged")
    old_lane,new_lane=V.parse(old["r57_sgd_lowp_lane_v5"]),V.parse(new["r57_sgd_lowp_lane_v5"])
    need(set(old_lane["blocks"])==set(new_lane["blocks"]),"all lane blocks retained")
    for n in old_lane["blocks"]:
        if n!="start":need(old_lane["blocks"][n]==new_lane["blocks"][n],"entire lane loop and first-trap suffix unchanged")
    sym_old=Symbolic(old,V,set(pure_old));sym_new=Symbolic(new,V,set(pure_new))
    inputs=[("input","s"),("input","node"),("input","index"),("input","mask")]
    left=normalized(sym_old.run("r57_sgd_lowp_lane_v5",inputs,state(),stop="loop",force_inline=True))
    right=normalized(sym_new.run("r57_sgd_lowp_lane_v5",inputs,state(),stop="loop",force_inline=True))
    need(left==right and len(left)==2,"both inline/extended lane-prefix traces and full successor values equal")
    proof={"lane_prefix":dict(paths=left,old=pin(old["r57_sgd_lowp_lane_v5"].encode()),new=pin(new["r57_sgd_lowp_lane_v5"].encode()))}
    inputs=[("input","s"),("input","node"),("input","index"),("input","cached_rank")]
    left=normalized(sym_old.run("r56_sgd_rankn_cached_address_v4",inputs,state(),force_inline=True))
    right=normalized(sym_new.run("r57_sgd_lowp_local_address_v8",inputs,state(),force_inline=True))
    need(left==right,"all complete address paths, error calls, first traps and returns equal")
    proof["complete_address"]=dict(paths=left,old=pin(old["r56_sgd_rankn_cached_address_v4"].encode()),new=pin(new["r57_sgd_lowp_local_address_v8"].encode()))
    pairs=[]
    ref={**new,"pair_reference":PAIR_REFERENCE}
    for same_node in (False,True):
        for same_mask in(False,True):
            s,l,i,lm=("input","s"),("input","left"),("input","index"),("input","left_mask")
            r=l if same_node else("input","right");rm=lm if same_mask else("input","right_mask")
            st=state()
            if not same_node:st["conditions"][term("compare.eq",[l,r],{})]=False
            if not same_mask:st["conditions"][term("compare.eq",[lm,rm],{})]=False
            values=[s,l,r,i,lm,rm];S=Symbolic(ref,V,set(pure_new))
            left=normalized(S.run("pair_reference",values,copy.deepcopy(st),force_inline=True))
            right=normalized(S.run("r57_sgd_lowp_lane_pair_v8",values,copy.deepcopy(st),force_inline=True))
            need(left==right and len(left)==1,"complete node/mask equality partition and ordered lane-call relation")
            pairs.append(dict(same_node=same_node,same_mask=same_mask,paths=left))
    proof["lane_pair"]=pairs
    oldcalls='"function":"r56_sgd_rankn_cached_address_v4"';newcalls='"function":"r57_sgd_lowp_local_address_v8"'
    for n,count in(("r57_sgd_lowp_checked_load_v5",1),("r57_sgd_lowp_read_pair_v6",2),("r57_sgd_lowp_store_address_v6",1)):
        need(old[n].count(oldcalls)==count and old[n].replace(oldcalls,newcalls)==new[n],"only exact complete equivalent callee substitution")
    first='  element_lane:u64 = call(element_s,element_target,element_index,element_mask) {"function":"r57_sgd_lowp_lane_v5"}\n  element_neg_lane:u64 = call(element_s,element_left,element_index,element_neg_mask) {"function":"r57_sgd_lowp_lane_v5"}'
    second='  element_lane:u64,element_neg_lane:u64 = call(element_s,element_target,element_left,element_index,element_mask,element_neg_mask) {"function":"r57_sgd_lowp_lane_pair_v8"}'
    need(old["r57_sgd_lowp_loop_v5"].count(first)==1 and old["r57_sgd_lowp_loop_v5"].replace(first,second)==new["r57_sgd_lowp_loop_v5"],"complete element load/rounding/store/iteration order unchanged")
    removed='block old(os:mutbuf,on:u64,od:u64,orr:u64)\n  inherited:u64 = call(os,on,od,orr) {"function":"r43_sgd_node_valid_v2"}\n  ret(inherited)\n'
    need(old["r57_sgd_lowp_node_valid_v5"].count(removed)==1 and old["r57_sgd_lowp_node_valid_v5"].replace(removed,"")==new["r57_sgd_lowp_node_valid_v5"],"exact unreachable-block repair retained")
    f=V.parse(old["r57_sgd_lowp_node_valid_v5"]);seen=set();todo=[f["entry"]]
    while todo:
        n=todo.pop()
        if n in seen:continue
        seen.add(n);t=f["blocks"][n]["code"][-1]
        if t[0]=="jump":todo.append(t[1])
        elif t[0]=="branch":todo.extend((t[2],t[4]))
    need(set(f["blocks"])-seen=={"old"},"only removed block unreachable")
    for n in("r57_sgd_lowp_element_v5","r57_sgd_lowp_coefficient_v5","r57_sgd_lowp_alpha_overflow_v5","r57_sgd_lowp_inner_v5","r57_sgd_lowp_checked_store_v5"):
        need(old[n]==new[n],"every fixed float/rounding/NaN/store boundary byte-exact")
    proof.update(readonly_old=sorted(pure_old),readonly_new=sorted(pure_new),exact_changed=sorted(CHANGED),exact_added=sorted(ADDED),original_vm_executed=False,native_executed=False,Torch_executed=False,arbitrary_buffer_mutation_tests=False,malformed_wire_tests=False,scope="sequential deterministic HIA buffers; complete first potentially trapping event order, all returns and original effects retained; repeated successful pure-call reads omitted")
    outputs={}
    outputs["COMPLETE_READONLY_CLOSURE.json"]=save(a.output,"COMPLETE_READONLY_CLOSURE.json",enc(dict(original=pure_old,candidate=pure_new)))
    outputs["COMPLETE_SOURCE_PROOF.json"]=save(a.output,"COMPLETE_SOURCE_PROOF.json",enc(proof))
    outputs["ALL_CHANGED_AND_ADDED_BODIES.json"]=save(a.output,"ALL_CHANGED_AND_ADDED_BODIES.json",enc(dict(before={n:old[n]for n in CHANGED},after={n:new[n]for n in CHANGED|ADDED},pair_reference=PAIR_REFERENCE)))
    for p,row in((a.old,oi),(a.new,ni),(a.vm,vi)):
        raw,current=read(p);need(current==row,"all complete proof inputs and physical versions final equal")
    report=dict(status="PASS_COMPLETE_READONLY_CSE_AND_ORDERED_SOURCE_RELATIONS_ONLY",inputs=[oi,ni,vi],outputs=outputs,old_functions=len(old),new_functions=len(new),readonly_old=len(pure_old),readonly_new=len(pure_new),lane_paths=2,address_paths=len(proof["complete_address"]["paths"]),pair_cases=4,all_old_signatures_preserved=True,all_other_whole_bodies_unchanged=len(old)-len(CHANGED),all_numeric_rounding_NaN_functions_unchanged=True,source_VM_executed=False,native_executed=False,Torch_executed=False,new_qualification=False,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=10,wall=15,AS=268435456,nice=19))
    need(report["CPU_seconds"]<=10 and report["wall_seconds"]<=15,"original static source proof budget")
    rp=save(a.output,"REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=rp,lane_paths=2,address_paths=report["address_paths"],pair_cases=4,CPU_seconds=report["CPU_seconds"],wall_seconds=report["wall_seconds"])),flush=True)

if __name__=="__main__":main()
