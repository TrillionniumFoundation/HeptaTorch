"""Data-only independent full source reconstruction and alias census measurement."""
import hashlib,json,types
from pathlib import Path
ROOT=Path(__file__).resolve().parent
FAMILY=ROOT.parent
PARENT=dict(bytes=11127081,sha256="a38b5f15071959f8b092a04730012ce0266d1ab084c535908c036c7749305569")
SOURCE=dict(bytes=11133259,sha256="4dd9f91236c10f7fc6418cc479f9ac0bf5a1aa02a02e9efad74e853892d8f8dc")
BASIS=dict(bytes=19346,sha256="ec4f5a1b59c34a58680480d3f76486b2928211d5ce037238b72a97c09b708ea7")
INVERSE=dict(bytes=81998,sha256="cdd9123ccec72a58ba6d6ca572cd411607132e9acaf24f7e0e118fb89da175f7")
HEADER=b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
CHANGED={"binary","f64binaryad_node_valid","f64binaryad_saved_check","f64binaryad_backward"}
ADDED="f64subad_negate_seed"
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path,expected):
    before=path.stat();raw=path.read_bytes();after=path.stat()
    need(before==after and pin(raw)==expected,"whole stable input "+str(path));return raw
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def measure(basis,bodies):
    parsed={name:basis.parse(body) for name,body in bodies.items()}
    buffer_ops={s["op"] for p in parsed.values() for s in p["sites"] if s["op"].startswith("buffer.")}
    need(buffer_ops=={"buffer.len","buffer.load","buffer.store","buffer.fill_range","buffer.copy_range","buffer.move_within"},"closed buffer operations")
    origins={name:basis.buffer_origins(p) for name,p in parsed.items()}
    contexts={"ua2019_entry":{2}};external={};todo=["ua2019_entry"]
    while todo:
        caller=todo.pop()
        for s in parsed[caller]["sites"]:
            if s["op"]!="call":continue
            callee=s["attr"]["function"]
            states={i for i,arg in enumerate(s["args"]) if origins[caller].get(arg,set())&contexts[caller]}
            if callee not in parsed:external.setdefault(callee,set()).update(states)
            elif callee not in contexts:contexts[callee]=set(states);todo.append(callee)
            elif not states.issubset(contexts[callee]):contexts[callee].update(states);todo.append(callee)
    need(all(not v for v in external.values()),"no external state alias")
    writes=[];family=[];opaque=[]
    for name,state_params in sorted(contexts.items()):
        for s in parsed[name]["sites"]:
            args,op=s["args"],s["op"]
            if op in basis.WRITE_OPS:
                dest=origins[name].get(args[0]);need(dest is not None,"complete destination origin")
                if dest&state_params:
                    address=args[2] if op=="buffer.copy_range" else args[1]
                    writes.append(dict(function=name,block=s["block"],operation=op,address_operand=address,line=s["line"],source_pin=pin(bodies[name].encode())))
            if op=="call" and s["attr"]["function"]=="putw":
                if not origins[name].get(args[0],set())&state_params:continue
                values=basis.exact_constants(parsed[name],args[1])
                if values is None:opaque.append(dict(function=name,block=s["block"],helper="putw",address_operand=args[1]))
                elif any(start<4096 and start+8>4088 for start in values):family.append(dict(function=name,block=s["block"],exact_offsets=sorted(values),line=s["line"]))
    for s in parsed["entry"]["sites"]:
        if s["op"]=="call" and s["attr"]["function"]=="putw":
            values=basis.exact_constants(parsed["entry"],s["args"][1])
            if values and any(start<4096 and start+8>4088 for start in values):family.append(dict(function="entry",block=s["block"],exact_offsets=sorted(values),line=s["line"]))
    result=dict(complete_function_count=len(bodies),reachable_function_count=len(contexts),complete_buffer_intrinsics=sorted(buffer_ops),primitive_state_write_count=len(writes),state_alias_function_count=sum(bool(v) for v in contexts.values()),state_parameter_indices={k:sorted(v) for k,v in sorted(contexts.items())},external_state_parameter_indices={k:sorted(v) for k,v in sorted(external.items())},primitive_state_write_sites=writes,literal_family_write_sites=family,pending_nonconstant_putw_addresses=opaque)
    operations={}
    for p in parsed.values():
        for s in p["sites"]:operations[s["op"]]=operations.get(s["op"],0)+1
    return result,operations

def main():
    bp=FAMILY/"repository/tools/current_runtime/resource_frame_domain_r151_v1/family_source_static_basis.py"
    br=read(bp,BASIS);basis=types.ModuleType("unchanged_a38_basis");basis.__file__=str(bp)
    exec(compile(br,str(bp),"exec"),basis.__dict__)
    pp=FAMILY/"actual-byte-copy/runtime.hepta";pr=read(pp,PARENT)
    old,original_inventory=basis.census(pr)
    need(HEADER+"".join(old.values()).encode()==pr,"entire parent reconstruction")
    ir=read(ROOT/"inputs/whole-function-inverses.json",INVERSE);inverse=json.loads(ir)
    need(set(inverse)==CHANGED|{ADDED},"exact inverse population")
    new=dict(old)
    for name,item in inverse.items():
        original=old["wide_neg_tensor" if name==ADDED else name]
        need(item["original_text"]==original and pin(original.encode())==item["original"],"original complete body "+name)
        need(item["complete_inverse"] is True and item["added"] is (name==ADDED),"exact inverse shape")
        effective=original
        for edit in item["edits"]:
            need(edit["count"]==1 and effective.count(edit["before"])==1,"unique forward edit")
            effective=effective.replace(edit["before"],edit["after"],1)
        need(effective==item["effective_text"] and pin(effective.encode())==item["effective"],"effective whole body")
        reverse=effective
        for edit in reversed(item["edits"]):
            need(reverse.count(edit["after"])==1,"unique reverse edit")
            reverse=reverse.replace(edit["after"],edit["before"],1)
        need(reverse==original,"whole body inverse");new[name]=effective
    raw=HEADER+"".join(new.values()).encode();need(pin(raw)==SOURCE,"entire new source pin")
    need(basis.functions(raw)==new and len(new)==len(old)+1,"entire new function parse")
    restored=HEADER+"".join(inverse[n]["original_text"] if n in CHANGED else new[n] for n in old).encode()
    need(restored==pr,"every parent byte restored")
    changed=sorted(n for n in old if old[n]!=new[n])
    need(set(changed)==CHANGED and set(new)-set(old)=={ADDED},"four changes and one added helper")
    om,oo=measure(basis,old);need(om==original_inventory,"independent entire old inventory equals unchanged checker")
    nm,no=measure(basis,new);oc=om["state_parameter_indices"];nc=nm["state_parameter_indices"]
    delta={n:dict(before=oc.get(n),after=nc.get(n)) for n in sorted(set(oc)|set(nc)) if oc.get(n)!=nc.get(n)}
    report=dict(schema="heptatorch.sub3398-independent-source-alias-delta.r153.v1",status="PASS_COMPLETE_SOURCE_RECONSTRUCTION_AND_MEASURED_ALIAS_DELTA",parent=PARENT,source=SOURCE,unchanged_basis=BASIS,whole_function_inverse=INVERSE,parent_functions=len(old),functions=len(new),changed_functions=changed,added_functions=[ADDED],unchanged_parent_functions=len(old)-len(changed),whole_parent_inverse_exact=True,original_checker_executed_unchanged=True,old_measurement_equals_entire_original_census=True,old_inventory=om,new_inventory=nm,context_changes=delta,primitive_state_write_inventory_identical=om["primitive_state_write_sites"]==nm["primitive_state_write_sites"],literal_family_writes_identical=om["literal_family_write_sites"]==nm["literal_family_write_sites"],pending_nonconstant_putw_inventory_identical=om["pending_nonconstant_putw_addresses"]==nm["pending_nonconstant_putw_addresses"],all_old_contexts_identical=all(nc.get(n)==v for n,v in oc.items()),all_external_state_indices_identical=om["external_state_parameter_indices"]==nm["external_state_parameter_indices"],old_operation_census=oo,new_operation_census=no,instruction_operation_domain_unchanged=set(oo)==set(no),full_function_provenance=[dict(function=n,before=pin(old[n].encode()) if n in old else None,after=pin(body.encode()),changed=n not in old or old[n]!=body) for n,body in new.items()],static_global_indirect_address_proof_complete=False,native_or_Torch_executed=False,runtime_family_trace_required=True,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    out=ROOT/"measured-v1";out.mkdir(exist_ok=False)
    for name,data in (("aggregate.hepta",raw),("complete-source-alias-delta.json",encoded(report))):
        p=out/name
        with p.open("xb") as f:f.write(data)
        need(p.read_bytes()==data,"whole output readback")
    need(read(pp,PARENT)==pr and read(bp,BASIS)==br,"complete sources unchanged throughout")
    print(json.dumps(dict(status=report["status"],report=pin(encoded(report)),source=SOURCE,functions=len(new),reachable=nm["reachable_function_count"],aliases=nm["state_alias_function_count"],primitive_writes=nm["primitive_state_write_count"],context_changes=delta,operation_domain_unchanged=report["instruction_operation_domain_unchanged"],primitive_inventory_equal=report["primitive_state_write_inventory_identical"],family_writes_equal=report["literal_family_writes_identical"],pending_putw_equal=report["pending_nonconstant_putw_inventory_identical"])))

if __name__=="__main__":main()
