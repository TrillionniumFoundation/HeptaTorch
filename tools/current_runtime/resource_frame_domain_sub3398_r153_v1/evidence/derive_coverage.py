"""Retarget fixed conditional coverage only after a complete measured source delta."""
import hashlib,json,gzip,base64,py_compile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
REPO=ROOT.parent/"repository"
OLD=REPO/"tools/current_runtime/resource_frame_domain_r151_v1"
NEW=REPO/"tools/current_runtime/resource_frame_domain_sub3398_r153_v1"
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encode(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def publish(name,raw):
    p=NEW/name
    with p.open("xb") as f:f.write(raw)
    need(p.read_bytes()==raw,"complete generated file readback")
    return pin(raw)
def derive(old,edits):
    result=old
    rows=[]
    for before,after in edits:
        need(before!=after and result.count(before)==1,"unique exact substitution "+before[:80])
        result=result.replace(before,after,1);rows.append(dict(before=before,after=after,count=1))
    restored=result
    for row in reversed(rows):
        need(restored.count(row["after"])==1,"unique inverse substitution")
        restored=restored.replace(row["after"],row["before"],1)
    need(restored==old,"every original module byte restored")
    compile(result,"derived-coverage.py","exec")
    return result,dict(original=pin(old.encode()),effective=pin(result.encode()),original_text=old,
                       edits=rows,complete_inverse=True,all_other_bytes_identical=True)

def main():
    mr=(ROOT/"measured-v1/complete-source-alias-delta.json").read_bytes()
    need(pin(mr)==dict(bytes=1922867,sha256="ee0f730b68d7e58fecc4f2753795b6f58ec62196655e543af1c6640c3fd3dacf"),"complete measured source delta")
    m=json.loads(mr)
    need(m["old_measurement_equals_entire_original_census"] and m["all_old_contexts_identical"] and
         m["context_changes"]=={"f64subad_negate_seed":{"before":None,"after":[0]}} and
         all(m[x] for x in ["primitive_state_write_inventory_identical","literal_family_writes_identical",
                            "pending_nonconstant_putw_inventory_identical","instruction_operation_domain_unchanged",
                            "whole_parent_inverse_exact","all_external_state_indices_identical"]),"all measured narrow delta predicates")
    inv=m["new_inventory"]
    need((inv["complete_function_count"],inv["reachable_function_count"],inv["state_alias_function_count"])==(3398,3185,2818),"measured exact new census")
    old_basis=(OLD/"family_source_static_basis.py").read_text()
    need(pin(old_basis.encode())==dict(bytes=19346,sha256="ec4f5a1b59c34a58680480d3f76486b2928211d5ce037238b72a97c09b708ea7"),"whole original static checker")
    source_old='SOURCE = dict(bytes=11127081, sha256="a38b5f15071959f8b092a04730012ce0266d1ab084c535908c036c7749305569")'
    source_new='SOURCE = dict(bytes=11133259, sha256="4dd9f91236c10f7fc6418cc479f9ac0bf5a1aa02a02e9efad74e853892d8f8dc")'
    basis,basis_inverse=derive(old_basis,[("actual a38 Owner family field.","actual sub3398 Owner family field."),(source_old,source_new),
       ('need(len(bodies) == 3397, "all 3397 functions")','need(len(bodies) == 3398, "all 3398 functions")'),
       ('need(len(contexts) == 3184 and sum(bool(v) for v in contexts.values()) == 2817,','need(len(contexts) == 3185 and sum(bool(v) for v in contexts.values()) == 2818,')])
    bpin=pin(basis.encode())
    old_cover=(OLD/"family_source.py").read_text()
    need(pin(old_cover.encode())==dict(bytes=12956,sha256="d96ba2125ae56e585b6da28b8b323a2a579151daf8415728771ec7c8456521dd"),"whole original conditional coverage")
    coverage,coverage_inverse=derive(old_cover,[
       ('BASIS = dict(bytes=19346, sha256="ec4f5a1b59c34a58680480d3f76486b2928211d5ce037238b72a97c09b708ea7")',
        'BASIS = dict(bytes='+str(bpin["bytes"])+', sha256="'+bpin["sha256"]+'")'),
       ('ABI = dict(bytes=7659, sha256="327b4c210b9f7e8e90c9b1f268a9dac9d9190dafab95d3463da445f00de3bfe9")',
        'ABI = dict(bytes=7685, sha256="af9b94e5e525379ce89008d5e9f66113031b32eb4b6da90ec6aefb260a1c74ec")'),
       (source_old,source_new),
       ('tools/current_runtime/resource_frame_domain_r151_v1/family_source_static_basis.py','tools/current_runtime/resource_frame_domain_sub3398_r153_v1/family_source_static_basis.py'),
       ('tools/current_runtime/family_entry_abi_r152_v1/abi_binding.py','tools/current_runtime/family_entry_abi_sub3398_r153_v1/abi_binding.py'),
       ('"complete_actual_a38_abi"','"complete_actual_sub3398_abi"'),
       ('"PASS_COMPLETE_ACTUAL_A38_ENTRY_ABI"','"PASS_COMPLETE_ACTUAL_SUB3398_ENTRY_ABI"'),
       ('"heptatorch.resource-family-trace-source-coverage.r152.v1"','"heptatorch.resource-family-trace-source-coverage.sub3398.r153.v1"')])
    NEW.mkdir(exist_ok=False)
    outputs={}
    outputs["family_source_static_basis.py"]=publish("family_source_static_basis.py",basis.encode())
    outputs["family_source.py"]=publish("family_source.py",coverage.encode())
    for name,value in [("whole-static-basis-inverse.json",basis_inverse),("whole-coverage-inverse.json",coverage_inverse)]:
        outputs[name]=publish(name,encode(dict(schema="heptatorch.sub3398-conditional-family-source-module-inverse.r153.v1",measurement=pin(mr),**value)))
    capsule=gzip.compress(mr,mtime=0,compresslevel=9)
    outputs["complete-source-alias-delta.json.gz.b64"]=publish("complete-source-alias-delta.json.gz.b64",base64.b64encode(capsule)+b"\n")
    outputs["source-alias-measurement.json"]=publish("source-alias-measurement.json",encode(dict(schema="heptatorch.sub3398-complete-source-alias-measurement-transport.r153.v1",json=pin(mr),gzip=pin(capsule),base64=outputs["complete-source-alias-delta.json.gz.b64"],new_function_count=3398,new_reachable_count=3185,new_alias_count=2818,only_alias_delta=m["context_changes"],primitive_write_inventory_same=True,global_static_proof_complete=False,runtime_trace_required=True,native_or_Torch_executed=False)))
    print(json.dumps(dict(status="PASS_COMPLETE_COVERAGE_MODULE_INVERSES",outputs=outputs)))

if __name__=="__main__":main()
