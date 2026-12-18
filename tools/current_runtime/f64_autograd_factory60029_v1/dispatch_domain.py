"""Prove the exact parent's60029 command path was unallocated.

This reads all original bodies, traverses every low family byte, and separately
checks the complete old object fallback. It executes no native tensor program.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re

def need(v,m):
    if not v:raise ValueError("factory60029 prior dispatch: "+str(m))
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(v):return (json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def load(p,n):
    s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

def terminal(m,bodies):
    # resolve_handle's whole actual body only reads and may call terror(1).
    # Its arbitrary returned word is deliberately overapproximated here.
    resolve=bodies["resolve_handle"]
    calls=set(x.decode() for x in re.findall(rb'\{"function":"(\w+)"\}',resolve))
    need(calls=={"getw","terror"},"complete resolver has only original read/error calls")
    noncalls=[line.strip().split(b" = ",1)[1].split(b"(",1)[0] for line in resolve.splitlines() if b" = " in line and b" = call(" not in line]
    need({x.decode() for x in noncalls}<={"const","int.shr.checked","bit.and","compare.eq","compare.gt","int.sub.wrap","int.mul.wrap","int.add.wrap"},"complete resolver has only pure unsigned instructions")
    terror_calls=re.findall(rb'call\(([^)]*)\) \{"function":"terror"\}',resolve)
    need(terror_calls==[b"v37,v43"] and resolve.count(b'  v43:u64 = const() {"value":1}\n')==1,
         "complete resolver only possible error call is terror(state,1)")
    # The historical effects annotation overstates mutation. Inspect every
    # instruction and callee in the complete actual getter closure instead.
    readonly_names={"getw","object_address","so_uget","so_data_base"}
    readonly_ops={"const","int.add.wrap","int.mul.wrap","int.cast","int.shl.checked",
                  "bit.and","bit.or","compare.lt","compare.ge","buffer.load"}
    readonly={};todo=["getw"]
    while todo:
        name=todo.pop()
        if name in readonly:continue
        need(name in readonly_names,"unexpected getter callee")
        raw=bodies[name]
        actual_calls=[x.decode() for x in re.findall(rb'\{"function":"(\w+)"\}',raw)]
        ops=[line.strip().split(b" = ",1)[1].split(b"(",1)[0].decode()
             for line in raw.splitlines() if b" = " in line and b" = call(" not in line]
        need(set(ops)<=readonly_ops,"complete getter closure contains no writing operation")
        need(set(actual_calls)<=readonly_names,"complete getter closure has no external or writing callee")
        readonly[name]=dict(body=pin(raw),all_operations=ops,all_callees=actual_calls)
        todo.extend(actual_calls)
    need(set(readonly)==readonly_names,"all four actual getter bodies consumed")
    rows=[]
    for initial in [0,("range","existing_errno",1,m.U64)]:
        for first in (False,True):
            for second in (False,True):
                state={"errno":initial,"resolve":0,"writes":[]}
                def leaf(vm,name,args):
                    if name=="getr":
                        if args==(m.R,m.REC):return 60029
                        return ("read","request",*args)
                    if name=="getw":
                        if args==(m.S,0):return state["errno"]
                        if args==(m.S,8):return ("input","next_node")
                        raise ValueError("unexpected fallback state read")
                    if name=="resolve_handle":
                        need(args[0]==m.S and state["resolve"]<2,"exact original resolver invocation")
                        bad=(first,second)[state["resolve"]];state["resolve"]+=1
                        if bad and state["errno"]==0:state["errno"]=1
                        return ("input","resolved_handle")
                    if name=="putw":
                        if args[0]==m.S:
                            need(args[1]==0 and args[2] in (1,4),"actual terror sets only nonzero errno")
                            state["errno"]=args[2]
                        else:
                            need(args[0]==m.O,"only response write")
                            state["writes"].append(args)
                        return 0
                    raise ValueError("unallocated opcode reached another operation: "+name)
                vm=m.VM(bodies,{"object_command","dtype_original_object_command","terror"},leaf=leaf)
                returned=vm.run("object_command",(m.R,m.O,m.S,m.REC,m.AT))
                expected_return=("expr","int.add.wrap",m.AT,32)
                need(returned==expected_return,"one ordinary32B refusal response")
                want_status=m.interval(state["errno"])
                need(want_status is not None and want_status[0]>=1,"all actual old fallback branches refuse")
                writes=state["writes"]
                need(len(writes)==4 and writes[0]==(m.O,m.AT,60029),"complete original response opcode")
                need(writes[1]==(m.O,("expr","int.add.wrap",m.AT,8),state["errno"]),"complete nonzero response status")
                need(writes[2]==(m.O,("expr","int.add.wrap",m.AT,16),0) and
                     writes[3]==(m.O,("expr","int.add.wrap",m.AT,24),0),"no result handle or payload")
                rows.append(dict(initial_errno=initial,resolver_first_may_error=first,
                    resolver_second_may_error=second,actual_resolver_calls=state["resolve"],
                    final_errno=state["errno"],response_writes=writes,returned=returned,blocks=vm.blocks))
    return dict(status="PASS_COMPLETE_ORIGINAL_OBJECT_REFUSAL",
                resolver_overapproximation="Each of at most two resolver calls may retain errno or first set1; no return-word restriction is assumed.",
                cases=len(rows),rows=rows,complete_readonly_getter_closure=readonly,
                normal_return_scope="All completed original reads are arbitrary words; malformed-buffer traps are not claimed to emit a refusal packet, and never supply an acceptance witness.",
                complete_actual_bodies={n:pin(bodies[n]) for n in ["resolve_handle","getw","terror","object_command","dtype_original_object_command"]})

def dispatch(m,bodies):
    family=bodies["ua_family"]
    need(family.count(b'const() {"value":255}')==1,"complete original family mask255")
    need(re.findall(rb'\{"function":"(\w+)"\}',family)==[b"getw"],"one complete family read")
    rows=[];visited=set()
    for low in range(256):
        reads=[]
        def leaf(vm,name,args):
            if name=="object_command":raise m.Boundary(name,args)
            if name=="getr":
                need(args==(m.R,m.REC),"only whole command opcode read on unallocated route")
                reads.append([name,args]);return 60029
            if name=="getw":
                need(args==(m.S,4088) and vm.blocks[-1][0]=="ua_family","every family read goes through original low-byte mask")
                reads.append([name,args]);return low
            raise ValueError("unknown prior dispatch leaf "+name)
        vm=m.VM(bodies,set(bodies)-{"getr","getw","object_command"},leaf=leaf)
        try:
            vm.run("command",(m.R,m.O,m.S,m.REC,m.AT,m.FLOOR))
            raise ValueError("old command accepted or returned before refusal boundary")
        except m.Boundary as end:
            need(end.name=="object_command" and end.args==(m.R,m.O,m.S,m.REC,m.AT),"entire original command chain exact refusal boundary")
        visited.update(x[0] for x in vm.blocks)
        rows.append(dict(family_low_byte=low,blocks=vm.blocks,read_calls=reads,
                         terminal="object_command",terminal_args=(m.R,m.O,m.S,m.REC,m.AT)))
    return dict(status="PASS_ALL256_FAMILY_BYTES_COMPLETE_OLD_DISPATCH",
                full_U64_family_argument_reduction="Every4088 read in this path occurs only inside unchanged ua_family; its only transformation is mask255.",
                family_partitions=256,all_high_family_bits_irrelevant_on_this_path=True,
                complete_reachable_functions={n:pin(bodies[n]) for n in sorted(visited)},
                rows=rows)

def whole_checks(m,bodies):
    return dict(dispatch=dispatch(m,bodies),terminal=terminal(m,bodies))

def negatives(m,bodies):
    changes=[
      ("family_mask_changed","ua_family",b'const() {"value":255}',b'const() {"value":511}'),
      ("unsupported_opcode_upper_bound_removed","dtype_original_object_command",b'  v20:u64 = const() {"value":59}\n',b'  v20:u64 = const() {"value":60029}\n'),
      ("fallback_error_code_zeroed","dtype_original_object_command",b'  v50:u64 = const() {"value":4}\n',b'  v50:u64 = const() {"value":0}\n'),
      ("existing_error_response_zeroed","object_command",b'call(v199,v214,v216) {"function":"putw"}',b'call(v199,v214,v215) {"function":"putw"}'),
      ("resolver_extra_write","resolve_handle",b'  ret(v9)\n',b'  invalid:u64 = call(v8,v9,v9) {"function":"putw"}\n  ret(v9)\n'),
      ("getter_hidden_write","so_uget",b'  ret(v15)\n',b'  invalid:u64 = buffer.store(v13,v15,v15)\n  ret(v15)\n'),
      ("resolver_error_cleared","resolve_handle",b'  v43:u64 = const() {"value":1}\n',b'  v43:u64 = const() {"value":0}\n'),
    ]
    rows=[]
    for name,function,a,b in changes:
        need(bodies[function].count(a)==1,"one precise unsupported-route mutation")
        changed=dict(bodies);changed[function]=changed[function].replace(a,b,1)
        rejected=None
        try:
            if name=="family_mask_changed":dispatch(m,changed)
            else:terminal(m,changed)
        except (ValueError,m.Undecided,KeyError) as exc:rejected=repr(exc)
        need(rejected is not None,"direct semantic mutation rejected")
        rows.append(dict(name=name,rejected=rejected,outer_parent_pins_bypassed=True))
    return rows

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--producer",type=Path,required=True);p.add_argument("--relations",type=Path,required=True)
    p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    source=load(a.producer,"factory_dispatch_parent");m=load(a.relations,"factory_dispatch_vm")
    parent=a.parent.read_bytes();need(pin(parent)==source.PARENT,"complete fixed parent")
    bodies=source.functions(parent)
    need(not re.search(rb'const\(\) \{"value":60029\}',parent),"no60029 literal allocation anywhere in entire parent")
    before={str(q):q.read_bytes() for q in [a.producer,a.relations,a.parent,Path(__file__).resolve()]}
    proof=whole_checks(m,bodies);controls=negatives(m,bodies)
    need(all(Path(q).read_bytes()==raw for q,raw in before.items()),"all source bytes unchanged")
    report=dict(status="PASS_COMPLETE_PARENT60029_UNALLOCATED_SOURCE_DOMAIN",
        parent=pin(parent),proof=proof,semantic_rejections=controls,semantic_rejection_count=len(controls),
        original_functions=len(bodies),all_original_bodies_scanned_for_literal=True,
        other_source_versions_or_unreviewed_external_protocols_not_claimed=True,
        native_or_Torch_executed=False)
    (a.output/"report.json").write_bytes(encode(report))
    print(json.dumps(dict(status=report["status"],family_bytes=256,
         refusal_partitions=proof["terminal"]["cases"],semantic_rejections=len(controls),
         native_or_Torch_executed=False),sort_keys=True),flush=True)

if __name__=="__main__":main()
