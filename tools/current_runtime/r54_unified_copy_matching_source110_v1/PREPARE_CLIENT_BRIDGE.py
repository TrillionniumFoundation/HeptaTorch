"""Prepare exact commuting client edits and all 110 unified local source bytes.
This preparation starts no H, native, compiler, SOURCE or model process.
"""
import ast,hashlib,json,os
from pathlib import Path
ROOT=Path("/tmp/heptatorch-d5c0a953b5f8-unified-source-bridge")
OLD=Path("/workspace/scratch/d5c0a953b5f8/sgd-original3043-performance-audit-v1")
NUMERIC=Path("/tmp/heptatorch-numeric-copy-phase64-v1/candidate")
OUT=ROOT/"client-bridge-v1"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def put(name,b):
    p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True)
    if p.exists():assert p.is_file()and not p.is_symlink()and p.read_bytes()==b,str(p)
    else:
        with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
    assert p.read_bytes()==b
    return dict(path=str(p),**pin(b))
def inverse(before,steps):
    s=before.decode();records=[]
    for i,e in enumerate(steps,1):
        assert s.count(e["before"])==1
        old=pin(s.encode());s=s.replace(e["before"],e["after"],1)
        records.append(dict(ordinal=i,before=e["before"],after=e["after"],input=old,output=pin(s.encode())))
    final=s.encode()
    for e in reversed(records):
        assert pin(s.encode())==e["output"]and s.count(e["after"])==1
        s=s.replace(e["after"],e["before"],1)
        assert pin(s.encode())==e["input"]
    assert s.encode()==before
    return final,dict(schema="r54.inspection.whole-tensor-inverse.v2",original=pin(before),candidate=pin(final),
        original_utf8=before.decode(),candidate_utf8=final.decode(),ordered_whole_source_steps=records,full_reverse_replayed_equal=True)
def main():
    original_raw=(OLD/"WHOLE_TENSOR_INVERSE.v2.json").read_bytes()
    assert pin(original_raw)==dict(bytes=418678,sha256="fa62ed8acaa9730dc5a88d5a12a10e19f0522cf109c41a0039bf49656e50460f")
    original=json.loads(original_raw);base=original["original_utf8"].encode()
    assert pin(base)==dict(bytes=196346,sha256="48347eabb21713742b59a20d36c93fce0cb24964ad8465580c29e6765f3f3fa8")
    guards=[{k:e[k]for k in("before","after")}for e in original["ordered_whole_source_steps"]]
    assert len(guards)==4
    matching,unused=inverse(base,guards)
    assert pin(matching)==dict(bytes=199341,sha256="71dff499c6218fca7ae4c9e7afa3d1e4481c8249e270894fef8ab9791d30686d")
    assert matching==original["candidate_utf8"].encode()
    change=dict(before="60018, 1, 1, handle, target.value, native_format)",
        after="60018, 2 if metadata.requires_grad else 1, 1, handle, target.value, native_format)")
    numeric,unused=inverse(base,[change])
    assert numeric==(NUMERIC/"client14/heptatorch/_tensor.py").read_bytes()
    assert pin(numeric)==dict(bytes=196379,sha256="e49f6688c309bbf04f00f9aed479141c9f11a5e643b26e6479941f3bb5c75a7a")
    left,left_proof=inverse(base,guards+[change])
    right,right_proof=inverse(base,[change]+guards)
    rebased,rebased_proof=inverse(numeric,guards)
    from_matching,copy_proof=inverse(matching,[change])
    merged=(ROOT/"inputs/_tensor.unified199374.py").read_bytes()
    assert left==right==rebased==from_matching==merged
    assert pin(merged)==dict(bytes=199374,sha256="05a542ec221c8219c9419a61d054b95a9330f9b50aeb481d221cf88445f43cfd")
    index_raw=(ROOT/"inputs/NUMERIC_SOURCE_INDEX.actual.json").read_bytes()
    assert pin(index_raw)==dict(bytes=42021,sha256="7fc1f38b964238bdfdf67ee0037d7f1a57afa6825303fc7050dbbf1259924c9f")
    index=json.loads(index_raw);before_rows={};after_rows={};client_files=[]
    for group,folder,count in (("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14)):
        assert len(index[group])==count
        for name,row in sorted(index[group].items()):
            raw=(NUMERIC/folder/name).read_bytes()
            assert pin(raw)=={k:row[k]for k in("bytes","sha256")}
            rel=folder+"/"+name;before_rows[rel]=pin(raw)
            new=merged if rel=="client14/heptatorch/_tensor.py"else raw
            after_rows[rel]=pin(new);put("candidate/"+rel,new)
            if group=="client14":
                ast.parse(new,filename=name);put("fixture/matching_candidate_v2/"+name,new)
                client_files.append(dict(path=name,**pin(new)))
    observed={p.relative_to(NUMERIC).as_posix()for p in NUMERIC.rglob("*")if p.is_file()}
    assert observed==set(before_rows)and len(observed)==110
    assert not any(p.is_symlink()for p in NUMERIC.rglob("*"))
    changed=[n for n in sorted(observed)if before_rows[n]!=after_rows[n]]
    assert changed==["client14/heptatorch/_tensor.py"]
    assert sum(x["bytes"]for x in before_rows.values())==32991461
    assert sum(x["bytes"]for x in after_rows.values())==32994456
    same13=[]
    for row in client_files:
        if row["path"]!="heptatorch/_tensor.py":
            assert (OLD/"matching_candidate_v2"/row["path"]).read_bytes()==(OUT/"fixture/matching_candidate_v2"/row["path"]).read_bytes()
            same13.append(row)
    assert len(same13)==13
    tests=(OLD/"CHECK_GRAPH_INSPECTION_CLIENT.v2.final.py").read_bytes()
    assert pin(tests)==dict(bytes=20880,sha256="a0fdc0c052f88dfa5abb8d1bb413e676806a279956b9b5ead03e1a490ba0e2fe")
    effects=(OLD/"ORIGINAL_NO_EFFECTS.py").read_bytes()
    assert pin(effects)==dict(bytes=2346,sha256="54d6a17ddb6eb8eecb42214a22210879580892cd471206210059ac0ecd998ca9")
    put("fixture/CHECK_GRAPH_INSPECTION_CLIENT.v2.final.py",tests);put("fixture/ORIGINAL_NO_EFFECTS.py",effects)
    put("fixture/matching_tensor.py",numeric)
    put("fixture/MATCHING_CLIENT_CANDIDATE.v2.json",enc(dict(schema="r54.unified-client-original-tests.fixture.v1",candidate_files=client_files)))
    put("fixture/WHOLE_TENSOR_INVERSE.v2.json",enc(rebased_proof))
    proofs={}
    for name,value in (("BASE_TO_MATCHING_TO_COPY_WHOLE_INVERSE.json",left_proof),
            ("BASE_TO_COPY_TO_MATCHING_WHOLE_INVERSE.json",right_proof),
            ("NUMERIC_TO_UNIFIED_WHOLE_INVERSE.json",rebased_proof),
            ("MATCHING_TO_UNIFIED_COPY_WHOLE_INVERSE.json",copy_proof)):
        proofs[name]=put(name,enc(value))
    manifest=dict(schema="r54.unified-matching-copy-phase64.complete-client-and110-lineage.v1",
        status="PASS_COMPLETE_LOCAL_BYTES_AND_COMMUTING_SOURCE_INVERSES_ONLY",
        prior_numeric_source_index=pin(index_raw),numeric_client=pin(numeric),original_client=pin(base),
        matching_client=pin(matching),unified_client=pin(merged),
        root_unified_git_blob="cb0c36815945ff34a13670516a02559904b14315",
        all_four_matching_guard_edits_unchanged=True,copy_selector_edit=change,
        copy_selector_bytes_delta=33,matching_guard_bytes_delta=2995,
        paths_commute_whole_source_equal=True,whole_inverses=proofs,
        client14=client_files,unchanged13=same13,source110_before=before_rows,source110_after=after_rows,
        changed_members=changed,unchanged_numeric_members=109,
        numeric_HIA82_unchanged=True,numeric_canonical14_unchanged=True,
        physical_counts={k:index[k]for k in("functions","blocks","instructions","external_calls","unit_count")},
        original14_limits=index["limits"],native_HIA_qualification_transferred=False,
        full_SOURCE_admission=None,cold_qualification=None,original32_qualification=None,original3043_qualification=None,
        source_scope="This merged endpoint has numeric physical-source and canonical-client provenance. Matching v5 qualification is not assigned to this endpoint.")
    put("COMPLETE_CLIENT_COMMUTATION_AND110_MANIFEST.json",enc(manifest))
    print(json.dumps(dict(status=manifest["status"],client=pin(merged),unchanged_members=109,whole_inverses=proofs,candidate110_bytes=32994456),sort_keys=True))
if __name__=="__main__":main()

