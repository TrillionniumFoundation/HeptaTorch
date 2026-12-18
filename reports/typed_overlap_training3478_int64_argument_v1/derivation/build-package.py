"""Port the exact reviewed one-body Int64 repair to the whole3478 source."""
import argparse,ast,base64,gzip,hashlib,json,re
from pathlib import Path

HERE=Path(__file__).resolve().parent
BASE={"bytes":11522765,"sha256":"a7d96720b8d61387df347ca8c3508c64512d99fe0d51430f5ed802adddf595a1"}
ORIGINAL_COMPOSE={"bytes":13970,"sha256":"f6f96966548762d9f680b28bf8208a4351780e74edd0eefc8f7974a02487e4f9"}

def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--base",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    original_base=args.base.read_bytes();assert pin(original_base)==BASE
    basis=HERE/"basis";original_package=json.loads((basis/"package.json").read_bytes())
    before=(basis/"before.hepta").read_bytes();after=(basis/"argument.hepta").read_bytes()
    assert pin(before)==original_package["files"]["before.hepta"] and pin(after)==original_package["files"]["argument.hepta"]
    original_change=json.loads((basis/"derivation.json").read_bytes())
    assert pin((basis/"derivation.json").read_bytes())==original_package["files"]["derivation.json"]
    assert before.replace(original_change["from"].encode(),original_change["to"].encode(),1)==after
    assert original_base.count(before)==1
    updated=original_base.replace(before,after,1)
    assert updated.count(after)==1 and updated.replace(after,before,1)==original_base
    original=(basis/"original-compose.py").read_bytes();assert pin(original)==ORIGINAL_COMPOSE
    current=original;edits=[]
    def replace(old,new,count=1):
        nonlocal current
        old,new=old.encode(),new.encode();assert current.count(old)==count,(old[:100],current.count(old),count)
        for _ in range(count):
            at=current.index(old);current=current[:at]+new+current[at+len(old):]
            edits.append(dict(offset=at,old=old.decode(),new=new.decode()))
    replace("heptatorch.int64-lowrank-argument-source-admission.r150.v1","heptatorch.typed-overlap3478-int64-argument-source-admission.v1")
    for old,new in (("3397","3478"),("3396","3477")):
        replace(old,new,current.count(old.encode()))
    replace("complete qualified3478 parent bytes","complete fixed3478 parent source bytes")
    begin=current.index(b"    parent_admission = json.loads(")
    end=current.index(b"    S = module(",begin)
    original_parent_block=current[begin:end]
    replacement=("    need(pin(base) == "+repr(BASE)+",\n"
                 "         'the complete fixed3478 source is the new independent patch subject')\n")
    replace(original_parent_block.decode(),replacement)
    replace("PASS_INT64_LOWRANK_SOURCE_INVERSE_AND_ORIGINAL_STATIC_GATES","PASS_TYPED_OVERLAP3478_INT64_ARGUMENT_SOURCE_AND_ORIGINAL_STATIC_GATES",2)
    compile(current,"compose.py","exec",dont_inherit=True,optimize=0)
    inverse=current
    for edit in reversed(edits):
        at=edit["offset"];old=edit["old"].encode();new=edit["new"].encode()
        assert inverse[at:at+len(new)]==new;inverse=inverse[:at]+old+inverse[at+len(new):]
    assert inverse==original
    def functions(raw):
        text=raw.decode();return {n.name:ast.get_source_segment(text,n) for n in ast.walk(ast.parse(text)) if isinstance(n,ast.FunctionDef)}
    original_functions=functions(original);new_functions=functions(current)
    assert original_functions==new_functions
    args.output.mkdir(parents=True,exist_ok=False)
    compressed=gzip.compress(original_base,compresslevel=9,mtime=0)
    assert gzip.decompress(compressed)==original_base
    files={"compose.py":current,"base-aggregate.hepta.gz.b64":base64.b64encode(compressed)+b"\n"}
    for name in ("before.hepta","argument.hepta","kernel-review.json","basis-call-checker.py","basis-dense-parser.py","basis-source-checker.py","basis-ssa-slot-checker.py"):
        raw=(basis/name).read_bytes();assert pin(raw)==original_package["files"][name];files[name]=raw
    change=dict(original_change,schema="heptatorch.typed-overlap3478-int64-argument-change.v1",base=BASE,updated=pin(updated),functions=3478,unchanged_complete_function_bodies=3477,status="PREPARED_SOURCE_NOT_YET_EXECUTED")
    files["derivation.json"]=encoded(change)
    proof=dict(schema="heptatorch.typed-overlap3478-int64-producer-inverse.v1",original_compose=pin(original),derived_compose=pin(current),edits=edits,whole_producer_inverse_exact=True,all_original_helper_bodies_unchanged=sorted(original_functions),original_source_ref="4e76c55e508148d9025c14ea66b562e61bb66e31",fixed_base=BASE,patched_source=pin(updated),original_target_body=pin(before),exact_reused_repair_body=pin(after),historical3397_parent_status_replaced_by_new_fixed_whole3478_subject=True,historical_native_or_numeric_qualification_transferred=False,compiler_or_native_or_Torch_executed=False)
    files["producer-inverse.json"]=encoded(proof)
    files["basis-compose.py"]=original
    files["basis-package.json"]=(basis/"package.json").read_bytes()
    package=dict(schema="heptatorch.typed-overlap3478-int64-argument-inputs.v1",base_gzip=pin(compressed),files={name:pin(raw) for name,raw in files.items()})
    for name,raw in {**files,"package.json":encoded(package)}.items():
        target=args.output/name
        with target.open("xb") as stream:stream.write(raw)
        target.chmod(0o644);assert target.read_bytes()==raw
    assert args.base.read_bytes()==original_base and (basis/"original-compose.py").read_bytes()==original
    print(json.dumps({key:proof[key] for key in ("original_compose","derived_compose","fixed_base","patched_source","whole_producer_inverse_exact","all_original_helper_bodies_unchanged","compiler_or_native_or_Torch_executed")},sort_keys=True))

if __name__=="__main__":main()
