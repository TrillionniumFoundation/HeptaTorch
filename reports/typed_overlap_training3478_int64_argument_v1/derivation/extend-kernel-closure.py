"""Retain all193 actual admission callees and check their whole overlap ancestry."""
import argparse,ast,base64,gzip,hashlib,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASE={"bytes":11522765,"sha256":"a7d96720b8d61387df347ca8c3508c64512d99fe0d51430f5ed802adddf595a1"}
OVERLAP={"bytes":9805106,"sha256":"6cf67cb616a79cfd4d9909ec81f1f623a451654a676c117e9b0da93364fcdb24"}
ADDED="interleaf2876_gcd interleaf2876_geometry interleaf2876_inverse interleaf2876_previous_geometry leaflayout2849_available leafmap2912_domain leafmap2912_geometry leafmap2912_previous_geometry leafov1_domain leafov1_old_leaflayout2849_geometry leafpure2925_difference leafpure2925_radices leafpure2925_unique pentaleaf2904_geometry pentaleaf2904_previous_geometry pentaleaf2904_unique quadleaf2895_geometry quadleaf2895_pair_collision quadleaf2895_previous_geometry quadleaf2895_unique trileaf2885_geometry trileaf2885_previous_geometry trileaf2885_unique".split()
CHANGED=["leaflayout2849_dense","leaflayout2849_geometry"]
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def functions(raw):
    head=b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n";assert raw.startswith(head)
    values={};at=len(head)
    for match in re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n",raw,re.M|re.S):
        name=match[1].decode();assert name not in values and match.start()==at
        values[name]=match[0];at=match.end()
    assert at==len(raw) and head+b"".join(values.values())==raw
    return values
def callees(raw):return set(x.decode() for x in re.findall(rb'\{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}',raw))
def closure(values,root):
    seen=set();pending=[root]
    while pending:
        name=pending.pop()
        if name in seen:continue
        seen.add(name);pending.extend(callees(values[name])-seen)
    return seen
def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    for key in ("first-package","overlap-source","output"):parser.add_argument("--"+key,type=Path,required=True)
    args=parser.parse_args();pack=json.loads((args.first_package/"package.json").read_bytes())
    files={name:(args.first_package/name).read_bytes() for name in pack["files"]}
    assert all(pin(raw)==pack["files"][name] for name,raw in files.items())
    original=files["compose.py"];source=gzip.decompress(base64.b64decode(files["base-aggregate.hepta.gz.b64"].strip(),validate=True));assert pin(source)==BASE
    overlap=args.overlap_source.read_bytes();assert pin(overlap)==OVERLAP
    base,origin=functions(source),functions(overlap);assert len(base)==3478 and len(origin)==2962
    previous_raw=files["kernel-review.json"];assert pin(previous_raw)=={"bytes":82862,"sha256":"034fd07e61a10ceb96554ddd267e8d7f66a3c5d46efcb2f854f415b54ead5c29"}
    previous=json.loads(previous_raw);names=closure(base,"int64mm_v1_admit");prior={r["name"]:r for r in previous["rows"]}
    assert len(names)==193 and len(prior)==previous["count"]==170 and not(set(prior)-names)
    assert sorted(names-set(prior))==ADDED
    assert sorted(n for n in names&set(prior) if pin(base[n])!=prior[n]["pin"])==CHANGED
    assert all(base[name]==origin[name] for name in ADDED+CHANGED)
    assert pin(base["int64mm_v1_tensor"])==previous["kernel"]
    review={"schema":"heptatorch.typed-overlap3478.complete193-int64-admission-closure.v1","count":193,"kernel":pin(base["int64mm_v1_tensor"]),"rows":[{"name":n,"pin":pin(base[n]),"callees":sorted(callees(base[n]))} for n in sorted(names)],"base_source":BASE,"original170_review":pin(previous_raw),"additional_existing_overlap_callees":ADDED,"changed_existing_geometry_helpers":CHANGED,"whole_overlap_origin":OVERLAP,"all25_changed_or_added_original_bodies_match_whole2962_source":True,"all168_other_original_admission_bodies_unchanged":True,"native_executed":False,"Torch_executed":False}
    current=original;new_edits=[]
    def replace(old,new,count=1):
        nonlocal current
        old,new=old.encode(),new.encode();assert current.count(old)==count,(old[:90],current.count(old),count)
        for _ in range(count):
            at=current.index(old);current=current[:at]+new+current[at+len(old):]
            new_edits.append({"offset":at,"old":old.decode(),"new":new.decode()})
    replace("170","193",current.count(b"170"))
    old_archive="    archive = (HERE / \"base-aggregate.hepta.gz.b64\").read_bytes()\n    compressed = base64.b64decode(archive.strip(), validate=True)\n"
    replace(old_archive,"    compressed = b''.join((HERE / name).read_bytes() for name in package['base_gzip_parts'])\n")
    ancestry=(HERE/"closure-admission.py").read_text().replace("ORIGINAL_REVIEW",repr(pin(previous_raw))).replace("ADDED_NAMES",repr(ADDED)).replace("CHANGED_NAMES",repr(CHANGED)).replace("OVERLAP_PIN",repr(OVERLAP))
    replace("    actual_closure = closure(current, [\"int64mm_v1_admit\"])\n",ancestry+"    actual_closure = closure(current, [\"int64mm_v1_admit\"])\n")
    compile(current,"compose.py","exec",dont_inherit=True,optimize=0)
    producer_proof=json.loads(files["producer-inverse.json"]);all_edits=producer_proof["edits"]+new_edits
    restored=current
    for edit in reversed(all_edits):
        at=edit["offset"];old=edit["old"].encode();new=edit["new"].encode()
        assert restored[at:at+len(new)]==new;restored=restored[:at]+old+restored[at+len(new):]
    assert restored==files["basis-compose.py"]
    def helper_bodies(raw):
        text=raw.decode();return {n.name:ast.get_source_segment(text,n) for n in ast.walk(ast.parse(text)) if isinstance(n,ast.FunctionDef)}
    assert helper_bodies(current)==helper_bodies(files["basis-compose.py"])
    producer_proof.update(derived_compose=pin(current),edits=all_edits,complete_actual_admission_closure=193,original_admission_closure=170,all25_overlap_origin_bodies_checked_against_whole2962_source=True)
    files["compose.py"]=current;files["producer-inverse.json"]=encoded(producer_proof)
    files["original-kernel-review.json"]=previous_raw;files["kernel-review.json"]=encoded(review)
    del files["base-aggregate.hepta.gz.b64"]
    parts={}
    for label,raw in (("base",source),("overlap",overlap)):
        compressed=gzip.compress(raw,compresslevel=9,mtime=0);assert gzip.decompress(compressed)==raw
        names=[]
        for index,at in enumerate(range(0,len(compressed),1<<20)):
            name=label+"-source.hepta.gz.part-%03d"%index;names.append(name);files[name]=compressed[at:at+(1<<20)]
        parts[label+"_gzip_parts"]=names;parts[label+"_gzip"]=pin(compressed)
    package={"schema":"heptatorch.typed-overlap3478-int64-argument-inputs.v2",**parts,"files":{name:pin(raw) for name,raw in files.items()}}
    args.output.mkdir(parents=True,exist_ok=False)
    for name,raw in {**files,"package.json":encoded(package)}.items():
        with (args.output/name).open("xb") as stream:stream.write(raw)
        (args.output/name).chmod(0o644);assert (args.output/name).read_bytes()==raw
    assert args.overlap_source.read_bytes()==overlap
    print(json.dumps({"producer":pin(current),"complete_admission_closure":193,"prior_closure":170,"added":ADDED,"changed":CHANGED,"all25_origins_verified":True,"all_original_helper_bodies_unchanged":True,"whole_producer_inverse_exact":True,"source_changed_only_by_original_one_body_repair":True,"native_executed":False},sort_keys=True))
if __name__=="__main__":main()
