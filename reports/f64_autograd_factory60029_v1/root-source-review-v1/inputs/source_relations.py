"""Read-only source relations for explicit F64 factory60029.

The abstract call traces overapproximate every opaque return and explore both
sides of undecidable comparisons. No infeasible leaf is discarded. This proves
guard/call relationships; it does not interpret tensor values or run HIA/Torch.
"""
import argparse
import ast
from collections import deque
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import struct
from types import SimpleNamespace

U64=(1<<64)-1
P="f64factory60029_"
LEAVES={"getr","getw","putw","terror","typed_from_wire","publish_tensor","finish_command"}
MAP={P+"from_wire":"typed_from_wire",P+"typed_command":"typed_command",
     P+"scalar_typed_command":"scalar_previous_typed_command",
     P+"command":"view_previous_typed_command",P+"previous_command":"command"}
R=("input","request");O=("input","output");S=("input","state");AUX=("input","aux")
REC=("input","record_offset");AT=("input","response_offset");FLOOR=("input","payload_floor")

def need(v,m):
    if not v:raise ValueError("factory60029 source control: "+str(m))
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encode(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def norm(v):
    if isinstance(v,tuple) and v and v[0]=="opcode":return ("factory_opcode",)
    if isinstance(v,tuple):return tuple(norm(x) for x in v)
    return v
def key(v):return json.dumps(norm(v),sort_keys=True,separators=(",",":"))
def scalar(v):
    if type(v) in (int,bool):return v
    if isinstance(v,tuple) and v and v[0]=="opcode":return v[1]
    return None
def interval(v):
    q=scalar(v)
    if q is not None:return (q,q)
    if isinstance(v,tuple) and v and v[0]=="range":return v[2],v[3]
    return None
def contains(v,x):
    return v==x or isinstance(v,tuple) and any(contains(i,x) for i in v)

class Undecided(Exception):
    def __init__(self,expression):self.expression=expression;self.identity=key(expression)
class Stop(Exception):
    def __init__(self,name,block,args):self.name=name;self.block=block;self.args=args
class Boundary(Exception):
    def __init__(self,name,args):self.name=name;self.args=args

def parsed(raw):
    head=re.match(rb"fn (\w+)\(([^\n]*)\) -> \([^\n]*\) effects\([^\n]*\) entry\((\w+)\)\n",raw)
    need(head is not None,"complete function header")
    blocks={}
    for m in re.finditer(rb"^block (\w+)\(([^\n]*)\)\n(.*?)(?=^block |^end\n)",raw,re.M|re.S):
        name=m[1].decode();need(name not in blocks,"unique CFG block")
        parameters=[] if not m[2] else [x.split(":")[0] for x in m[2].decode().split(",")]
        lines=[x.strip() for x in m[3].decode().splitlines() if x.strip()]
        need(lines and lines[-1].startswith(("branch ","jump ","ret(")),"explicit CFG terminal")
        blocks[name]=(parameters,lines)
    need(head[3].decode() in blocks,"entry block exists")
    return head[1].decode(),head[3].decode(),blocks

class VM:
    def __init__(self,bodies,inline,decisions=None,leaf=None,stop=None):
        self.bodies=bodies;self.inline=set(inline);self.decisions={} if decisions is None else decisions
        self.leaf=leaf;self.stop=set() if stop is None else set(stop)
        self.trace=[];self.blocks=[];self.steps=0;self.calls=0
    def op(self,name,args,attrs):
        if name=="const":
            q=attrs["value"];need(type(q) is int and 0<=q<=U64,"unsigned literal");return q
        if name.startswith("compare."):
            op=name.split(".")[1];a,b=args;aa,bb=interval(a),interval(b)
            if aa is not None and bb is not None:
                lo,hi=aa;low,high=bb
                if op=="eq":
                    if hi<low or high<lo:return False
                    if lo==hi==low==high:return True
                elif op=="ne":
                    if hi<low or high<lo:return True
                    if lo==hi==low==high:return False
                elif op=="lt":
                    if hi<low:return True
                    if lo>=high:return False
                elif op=="le":
                    if hi<=low:return True
                    if lo>high:return False
                elif op=="gt":
                    if lo>high:return True
                    if hi<=low:return False
                elif op=="ge":
                    if lo>=high:return True
                    if hi<low:return False
                else:raise ValueError("unknown comparison")
            if a==b:return op in ("eq","le","ge")
            return ("expr",name,*args)
        if name in ("bool.and","bool.or"):
            a,b=args
            if name=="bool.and":
                if a is False or b is False:return False
                if a is True:return b
                if b is True:return a
            else:
                if a is True or b is True:return True
                if a is False:return b
                if b is False:return a
            return a if a==b else ("expr",name,*args)
        if name=="bool.not":
            return not args[0] if type(args[0]) is bool else ("expr",name,*args)
        if name in ("int.add.wrap","int.sub.wrap","int.mul.wrap","bit.and","bit.or","int.and","int.or"):
            a,b=args;aa,bb=scalar(a),scalar(b)
            if aa is not None and bb is not None:
                if name=="int.add.wrap":return (aa+bb)&U64
                if name=="int.sub.wrap":return (aa-bb)&U64
                if name=="int.mul.wrap":return (aa*bb)&U64
                if name in ("bit.and","int.and"):return aa&bb
                return aa|bb
            if name=="int.add.wrap" and b==0:return a
            if name=="int.add.wrap" and a==0:return b
            if name=="int.mul.wrap" and (a==0 or b==0):return 0
            if name=="int.mul.wrap" and b==1:return a
            if name=="int.mul.wrap" and a==1:return b
            if name=="int.sub.wrap" and a==b:return 0
            return ("expr",name,*args)
        if name=="int.cast":
            need(attrs=={"mode":"wrap"},"only complete wrap cast");return args[0]
        if name=="select":
            c,a,b=args
            if type(c) is bool:return a if c else b
            if a==b:return a
            return ("expr",name,*args)
        raise ValueError("unsupported source operation "+name)
    def choose(self,value):
        if type(value) is bool:return value
        k=key(value)
        if k not in self.decisions:raise Undecided(value)
        need(type(self.decisions[k]) is bool,"strict decision");return self.decisions[k]
    def call(self,name,args):
        if name in self.inline:return self.run(name,args)
        self.calls+=1
        need(self.leaf is not None,"no unknown leaf call")
        return self.leaf(self,name,args)
    def run(self,name,args,entry=None):
        need(name in self.bodies,"whole actual body present")
        _,first,blocks=parsed(self.bodies[name])
        block=first if entry is None else entry
        while True:
            self.steps+=1;need(self.steps<=4096,"complete bounded CFG, no partial pass")
            need(block in blocks,"real target block")
            if (name,block) in self.stop:raise Stop(name,block,args)
            params,lines=blocks[block];need(len(args)==len(params),"complete block argument arity")
            env=dict(zip(params,args));self.blocks.append([name,block])
            def values(text):return tuple(env[x] for x in text.split(",")) if text else ()
            for index,line in enumerate(lines):
                if line.startswith("ret("):
                    need(index==len(lines)-1,"ret is actual terminal")
                    out=values(line[4:-1]);need(len(out)==1,"one return")
                    return out[0]
                if line.startswith("jump "):
                    need(index==len(lines)-1,"jump is actual terminal")
                    m=re.fullmatch(r"jump (\w+)\(([^)]*)\)",line);need(m is not None,"actual jump")
                    block,args=m[1],values(m[2]);break
                if line.startswith("branch "):
                    need(index==len(lines)-1,"branch is actual terminal")
                    m=re.fullmatch(r"branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)",line);need(m is not None,"actual branch")
                    selected=self.choose(env[m[1]])
                    block,args=(m[2],values(m[3])) if selected else (m[4],values(m[5]));break
                m=re.fullmatch(r"(\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?",line)
                need(m is not None,"complete supported actual instruction: "+line)
                need(m[1] not in env,"SSA unique definition")
                vals=values(m[4]);attrs={} if m[5] is None else json.loads(m[5])
                env[m[1]]=self.call(attrs["function"],vals) if m[3]=="call" else self.op(m[3],vals,attrs)

def abstract_leaf(opcode,echo=True):
    def call(vm,name,args):
        mapped=MAP.get(name,name)
        need(mapped in LEAVES,"only declared full factory leaf: "+name)
        need(not contains(args,AUX),"selected complete factory path never consumes auxiliary buffer")
        n=len(vm.trace)
        vm.trace.append([mapped,norm(args)])
        if mapped=="getr":
            if args==(R,REC):return ("opcode",opcode)
            if args==(R,("expr","int.add.wrap",REC,8)):return 4
        return ("call_result",n,mapped)
    return call

def factory_relation(old,new):
    oldinline={"typed_command","scalar_previous_typed_command","view_previous_typed_command"}
    newinline={P+"typed_command",P+"scalar_typed_command",P+"command"}
    args=(R,O,S,AUX,REC,AT,FLOOR)
    pending=deque([{}]);complete=[];attempts=0
    while pending:
        decisions=pending.popleft();attempts+=1
        need(attempts<=2047,"all abstract factory leaves fit explicit full budget")
        a=VM(old,oldinline,decisions,abstract_leaf(97))
        try:x=a.run("typed_command",args)
        except Undecided as exc:
            for flag in (False,True):
                child=dict(decisions);child[exc.identity]=flag;pending.append(child)
            continue
        b=VM(new,newinline,decisions,abstract_leaf(60029))
        y=b.run(P+"typed_command",args)
        need(a.trace==b.trace and norm(x)==norm(y),"entire ordered calls/arguments/return relation")
        need(not contains(x,AUX) and not contains(y,AUX),"aux not returned")
        echoes=[row for row in b.trace if row[0]=="putw" and row[1][:2]==(O,AT)]
        need(len(echoes)==1 and echoes[0][1][2]==("factory_opcode",),"one exact response echo of actual60029")
        need("typed_command" in {r[0] for r in a.blocks}
             and "scalar_previous_typed_command" in {r[0] for r in a.blocks}
             and P+"typed_command" in {r[0] for r in b.blocks}
             and P+"scalar_typed_command" in {r[0] for r in b.blocks},"both full intermediate wrappers traversed")
        complete.append(dict(decisions=decisions,old_blocks=a.blocks,new_blocks=b.blocks,
                             identical_normalized_leaf_calls=b.trace,old_return=norm(x),new_return=norm(y),
                             exact_echo="60029 replaces97 only in response opcode"))
    need(complete and not pending,"all abstract leaves complete, none discarded")
    return dict(status="PASS_COMPLETE_ABSTRACT_FACTORY_CALL_RELATION",
                domain="dtype4/req1; every opaque read/return branch explored independently; parser continuation relation checked separately",
                attempts=attempts,complete_leaves=len(complete),discarded_leaves=0,remaining_leaves=0,
                auxiliary_buffer_not_consumed=True,all_calls_order_arguments_returns_preserved=True,
                all_complete_leaf_records=complete)

def evaluate_guard(bodies,wrapper,parser,dtype,rank,req):
    context=dict(status=0)
    cfg=("input","cfg")
    def leaf(vm,name,args):
        if name=="getr":
            if args==(R,cfg):return rank
            if args==(R,("expr","int.add.wrap",cfg,8)):return req
            raise ValueError("only original rank/requires reads in guard")
        if name=="terror":
            need(args[0]==S and type(args[1]) is int,"actual guard terror")
            context["status"]=args[1];return 0
        if name==parser:
            return vm.run(parser,(R,S,dtype,cfg,FLOOR,("input","width")),entry="b10")
        raise ValueError("unknown guard call "+name)
    vm=VM(bodies,{wrapper},leaf=leaf,stop={(parser,"b14")})
    try:
        value=vm.run(wrapper,(R,S,dtype,cfg,FLOOR))
        need(value==0 and context["status"] in (2,5,7),"actual guard rejection")
        result={"status":context["status"]}
    except Stop as stop:
        need(stop.name==parser and stop.block=="b14" and context["status"]==0,"original geometry continuation")
        result={"continuation":"complete original geometry/allocation body"}
    return dict(result=result,blocks=vm.blocks)

def all_guard_partitions(old,new):
    ranges=[("F32",0,0),("integral",1,2),("wrapped_scalar",3,3),("F64",4,4),("Half",5,5),("BF16",6,6),("unsupported",7,U64)]
    reqs=[("no_grad",0,0),("grad",1,1),("bad_requires",2,U64)]
    ranks=[("rank0_to4",0,4),("bad_rank",5,U64)]
    for intervals in (ranges,reqs,ranks):
        need(intervals[0][1]==0 and intervals[-1][2]==U64 and all(a[2]+1==b[1] for a,b in zip(intervals,intervals[1:])),"entire U64 partition without gaps/overlap")
    rows=[]
    for label,lo,hi in ranges:
        for rlabel,rlo,rhi in ranks:
            for qlabel,qlo,qhi in reqs:
                dt=("range","dtype",lo,hi);rank=("range","rank",rlo,rhi);req=("range","requires",qlo,qhi)
                prior=evaluate_guard(old,"typed_from_wire","scalar_previous_typed_from_wire",dt,rank,req)
                legacy=evaluate_guard(new,"typed_from_wire","scalar_previous_typed_from_wire",dt,rank,req)
                explicit=evaluate_guard(new,P+"from_wire",P+"parser",dt,rank,req)
                if label in ("wrapped_scalar","unsupported"):want0=want1=want2={"status":7}
                elif rlo>4 or qlo>1:want0=want1=want2={"status":2}
                else:
                    continuation={"continuation":"complete original geometry/allocation body"}
                    want0=continuation if qlo==0 or label in ("F32","F64","Half","BF16") else {"status":5}
                    want1=continuation if qlo==0 or label in ("F32","Half","BF16") else {"status":5}
                    want2=continuation if label=="F64" and qlo==1 else {"status":5}
                need(prior["result"]==want0 and legacy["result"]==want1 and explicit["result"]==want2,"complete original/legacy/explicit guard classification")
                rows.append(dict(dtype=[label,lo,hi],rank=[rlabel,rlo,rhi],requires=[qlabel,qlo,qhi],parent=prior,legacy97=legacy,explicit60029=explicit))
    return dict(status="PASS_FULL_U64_DTYPE_RANK_REQUIRES_PARTITIONS",classes=len(rows),
                all_U64_partitions_complete=True,original_header_validation_before_b10_unchanged=True,
                original_geometry_after_b14_unchanged=True,rows=rows)

def command_selection(new):
    records=[]
    for lo,hi in [(0,60028),(60029,60029),(60030,U64)]:
        opcode=("range","opcode",lo,hi)
        def leaf(vm,name,args):
            if name=="getr":
                need(args==(R,REC),"actual opcode source");return opcode
            raise Boundary(name,args)
        vm=VM(new,{"command"},leaf=leaf)
        try:vm.run("command",(R,O,S,REC,AT,FLOOR));raise ValueError("no whole command boundary")
        except Boundary as stop:
            if lo==60029:
                need(stop.name==P+"typed_command" and stop.args==(R,O,S,S,REC,AT,FLOOR),"six to seven arg complete factory wrapper")
            else:
                need(stop.name==P+"previous_command" and stop.args==(R,O,S,REC,AT,FLOOR),"all other opcodes preserve exact six arguments")
            records.append(dict(opcode=[lo,hi],target=stop.name,args=stop.args,blocks=vm.blocks))
    return dict(status="PASS_COMPLETE_U64_OUTER_COMMAND_PARTITION",rows=records)

def entry_selection(old):
    # A real command-loop iteration in the full original ua2019_entry.
    # Count/index/output floors stay opaque; only opcode is selected.
    index=("input","command_index")
    record=("expr","int.add.wrap",32,("expr","int.mul.wrap",index,64))
    args=(R,O,S,AUX,("input","command_count"),FLOOR,index,AT,("input","iteration_end"))
    rows=[]
    for opcode,target in [(97,"typed_command"),(60029,"command")]:
        def leaf(vm,name,values):
            if name=="putw":
                need(values==(S,104,index),"unchanged original loop marker");return 0
            if name=="getr":
                need(values==(R,record),"actual loop packet offset");return ("opcode",opcode)
            raise Boundary(name,values)
        vm=VM(old,{"ua2019_entry"},leaf=leaf)
        try:vm.run("ua2019_entry",args,entry="b12");raise ValueError("no original dispatch terminal")
        except Boundary as stop:
            expected=(R,O,S,AUX,record,AT,FLOOR) if opcode==97 else (R,O,S,record,AT,FLOOR)
            need(stop.name==target and stop.args==expected,"actual full dispatcher exact route and argument order")
            rows.append(dict(opcode=opcode,target=target,args=stop.args,blocks=vm.blocks))
    return dict(status="PASS_ACTUAL_UA2019_LOOP_ROUTE",rows=rows,
                pre_loop_frame_state_validation_unchanged=True,
                external_entry_path_not_claimed_from_this_slice=True)

def run_relations(producer,parent,candidate):
    old=producer.functions(parent);new=producer.functions(candidate)
    return dict(guards=all_guard_partitions(old,new),outer_command=command_selection(new),
                entry_slice=entry_selection(old),factory=factory_relation(old,new))

def mutated_bodies(producer,parent,candidate,label,fn,old,new):
    bodies=producer.functions(candidate)
    need(bodies[fn].count(old)==1,"unique semantic mutation "+label)
    bodies[fn]=bodies[fn].replace(old,new,1)
    return bodies

def semantic_controls(producer,parent,candidate):
    old=producer.functions(parent);new=producer.functions(candidate)
    cases=[
      ("legacy_F64_exception_restored","scalar_previous_typed_from_wire",
       b"  halfad_not_float1:bool = bool.and(v119,halfad_not_half)\n",
       producer.F64_GUARD+b"  halfad_not_float1:bool = bool.and(f64ad_non_float,halfad_not_half)\n","guard"),
      ("legacy_BF16_grad_refused","scalar_previous_typed_from_wire",
       b'  halfad_six:u64 = const() {"value":6}\n',b'  halfad_six:u64 = const() {"value":7}\n',"guard"),
      ("explicit_wrong_requires_condition",P+"parser",
       b"  f64factory_bad_requires:bool = compare.ne(v115,f64factory_requires)\n",
       b"  f64factory_bad_requires:bool = compare.eq(v115,f64factory_requires)\n","guard"),
      ("explicit_wrong_dtype",P+"parser",
       b'  f64factory_dtype:u64 = const() {"value":4}\n',b'  f64factory_dtype:u64 = const() {"value":5}\n',"guard"),
      ("outer_route60028","command",
       b'  factory_opcode:u64 = const() {"value":60029}\n',b'  factory_opcode:u64 = const() {"value":60028}\n',"outer"),
      ("legacy_six_arguments_swapped","command",
       b"call(pr,po,ps,prec,pat,pfloor)",b"call(pr,po,ps,prec,pfloor,pat)","outer"),
      ("wrong_factory_selector",P+"command",
       b'  v397:u64 = const() {"value":60029}\n',b'  v397:u64 = const() {"value":97}\n',"factory"),
      ("wrong_response_echo",P+"command",
       b'  v1664:u64 = call(v1649,v1653,v1655) {"function":"putw"}\n',
       b'  bad_echo:u64 = const() {"value":97}\n  v1664:u64 = call(v1649,v1653,bad_echo) {"function":"putw"}\n',"factory"),
      ("reserved_guard_weakened",P+"command",
       b"  v316:bool = bool.and(v313,v315)\n",b"  v316:bool = bool.and(v313,v310)\n","factory"),
      ("unexpected_aux_read",P+"command",
       b'  v431:u64 = call(v401,v430) {"function":"getw"}\n',
       b'  aux_read:u64 = call(v402,v430) {"function":"getw"}\n  v431:u64 = call(v401,v430) {"function":"getw"}\n',"factory"),
      ("from_wire_wrapper_skipped",P+"command",
       b'{"function":"f64factory60029_from_wire"}',b'{"function":"f64factory60029_parser"}',"factory"),
    ]
    results=[]
    for label,fn,a,b,mode in cases:
        bodies=mutated_bodies(producer,parent,candidate,label,fn,a,b)
        rejected=None
        try:
            if mode=="guard":all_guard_partitions(old,bodies)
            elif mode=="outer":command_selection(bodies)
            else:factory_relation(old,bodies)
        except (ValueError,Undecided,KeyError) as exc:rejected=repr(exc)
        need(rejected is not None,"semantic mutation must fail without outer pins: "+label)
        results.append(dict(name=label,rejected=rejected,outer_source_pins_bypassed=True))
    return results

def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--producer",type=Path,required=True)
    p.add_argument("--parent",type=Path,required=True)
    p.add_argument("--candidate",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    producer=load(a.producer,"f64_factory_source_relation_basis")
    parent=a.parent.read_bytes();candidate=a.candidate.read_bytes()
    regenerated,source_proof=producer.transform(parent)
    need(regenerated==candidate,"complete original derivation independently replayed")
    before={str(q):q.read_bytes() for q in [a.producer,a.parent,a.candidate,Path(__file__).resolve()]}
    relations=run_relations(producer,parent,candidate)
    controls=semantic_controls(producer,parent,candidate)
    report=dict(status="PASS_SOURCE_GUARD_AND_COMPLETE_FACTORY_TRACE_RELATIONS_ONLY",
        parent=pin(parent),candidate=pin(candidate),source=pin(before[str(Path(__file__).resolve())]),
        source_inverse=source_proof,relations=relations,semantic_rejections=controls,
        semantic_rejection_count=len(controls),native_or_Torch_executed=False,
        native_factory_acceptance_not_yet_observed=True,qualification_transferred=False)
    need(all(Path(q).read_bytes()==raw for q,raw in before.items()),"all original physical source inputs unchanged")
    (a.output/"report.json").write_bytes(encode(report))
    print(json.dumps(dict(status=report["status"],full_U64_guard_classes=relations["guards"]["classes"],
        complete_factory_leaves=relations["factory"]["complete_leaves"],discarded_leaves=0,
        semantic_rejections=len(controls),native_or_Torch_executed=False),sort_keys=True),flush=True)

if __name__=="__main__":main()
