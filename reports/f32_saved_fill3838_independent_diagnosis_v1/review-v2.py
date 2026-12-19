#!/usr/bin/env python3
"""Read-only diagnosis of the observed F32 Saved-input fill status 7.
No compiler, native process, Torch, J admission, or producer is executed.
"""
from pathlib import Path
import argparse, base64, collections, gzip, hashlib, json, re, struct
SOURCE = (12576479, "59845fcaf77e9e1577d073106f699ef53fd3014a963938d713d8aed438c40dec")
ROOTS = (
    "u1524_rankn_fill_lookup",
    "u1524_rankn_fill_admit", "u1542_rankn_adview_admit",
    "u1524_rankn_fill_address", "version_can_bump",
    "bump_version", "typed_store", "finish_command",
)
def pin(b):
    return {"bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}
def encode(x):
    return (json.dumps(x, sort_keys=True, indent=2, ensure_ascii=False)+"\n").encode()
def write(p,b):
    with p.open("xb") as f: f.write(b)
    p.chmod(0o644)
    assert p.read_bytes() == b
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--source",required=True)
    ap.add_argument("--originals",required=True)
    ap.add_argument("--output",required=True)
    a=ap.parse_args()
    raw=Path(a.source).read_bytes()
    assert (len(raw),hashlib.sha256(raw).hexdigest()) == SOURCE
    text=raw.decode("utf-8")
    matches=list(re.finditer(r"^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n",text,re.M|re.S))
    bodies={m.group(1):m.group(0) for m in matches}
    assert len(bodies)==len(matches)==3838
    calls={n:re.findall(r'"function":"([^"]+)"',s) for n,s in bodies.items()}
    def closure(root):
        parents={root:None}; queue=collections.deque([root])
        while queue:
            n=queue.popleft()
            assert n in bodies, n
            for c in calls[n]:
                if c not in parents: parents[c]=n; queue.append(c)
        return parents
    all_members=set(); analyses={}
    for root in ROOTS:
        parents=closure(root); all_members.update(parents)
        sinks=[]
        for n in sorted(parents):
            body=bodies[n]
            consts={}
            for m in re.finditer(r'^  (\w+):u64 = const\(\) \{"value":(\d+)\}',body,re.M):
                assert m.group(1) not in consts or consts[m.group(1)]==int(m.group(2)),n
                consts[m.group(1)]=int(m.group(2))
            for args in re.findall(r'call\(([^)]*)\) \{"function":"terror"\}',body):
                word=args.split(",")[-1].strip()
                assert word in consts, (n,word)
                value=consts[word]
                path=[]; cursor=n
                while cursor is not None:
                    path.append(cursor);cursor=parents[cursor]
                sinks.append({"function":n,"terror_code":value,"path":path[::-1]})
        analyses[root]={
            "closed_function_count":len(parents),
            "closed_functions":[{"name":n,**pin(bodies[n].encode())} for n in sorted(parents)],
            "all_terror_sinks":sinks,
            "status7_sinks":[s for s in sinks if s["terror_code"]==7],
        }
    assert {x["function"] for x in analyses["u1524_rankn_fill_lookup"]["status7_sinks"]}=={"u1524_rankn_fill_lookup"}
    assert {x["function"] for x in analyses["u1524_rankn_fill_admit"]["status7_sinks"]}=={
        "u1524_rankn_fill_admit","f64elementaryfill3132_previous_u1524_rankn_fill_admit"}
    for name in ("u1542_rankn_adview_admit","u1524_rankn_fill_address","version_can_bump","bump_version","typed_store","finish_command"):
        assert analyses[name]["status7_sinks"]==[],name
    originals=Path(a.originals)
    result_raw=(originals/"case-072-result.json").read_bytes()
    frames_raw=(originals/"case-072-frames.json").read_bytes()
    transport_raw=(originals/"case-072-transport.json").read_bytes()
    result=json.loads(result_raw);frames=json.loads(frames_raw);transport=json.loads(transport_raw)
    assert result["index"]==72 and result["status"]=="NATIVE_PUBLIC_REFUSAL"
    assert result["error"]["stage"]=="mutate_saved_input"
    assert result["error"]["record"]==frames[15]
    assert frames[15]["decoded_refusal"]=={"status":7,"rows":[]}
    assert transport==result["transport"] and transport["exit_code"]==0
    req=base64.b64decode((originals/"case-072-requests.frames.bin.b64").read_bytes(),validate=False)
    resp=base64.b64decode((originals/"case-072-responses.frames.bin.b64").read_bytes(),validate=False)
    assert pin(req)==transport["requests"] and pin(resp)==transport["responses"]
    ro=so=0; request16=response16=None
    for i,row in enumerate(frames,1):
        request=req[ro:ro+row["request"]["bytes"]]; response=resp[so:so+row["response"]["bytes"]]
        assert pin(request)==row["request"] and pin(response)==row["response"]
        if i==16:request16,response16=request,response
        ro+=len(request);so+=len(response)
    assert (ro,so)==(len(req),len(resp))
    assert len(request16)==112 and len(response16)==48
    words=struct.unpack("<14Q",request16)
    record=words[-8:]
    f64_125=struct.unpack("<Q",struct.pack("<d",1.25))[0]
    assert record[:3]==(204,1,2)
    assert record[4:]==(4,f64_125,1,0)
    assert record[3] in {x["handle"] for x in result["cleanup"]}
    f32_125=struct.unpack("<I",struct.pack("<f",1.25))[0]
    assert f32_125==0x3fa00000 and f64_125 < 5183643170566569984
    assert f32_125<=0xffffffff
    unchanged={}
    for name in ("scalar-fill-source.json","fill-source.json"):
        old_raw=(originals/name).read_bytes();old=json.loads(old_raw);checked=[]
        assert isinstance(old,dict)
        for n,body in old.items():
            if n=="u1524_rankn_fill_admit":continue
            assert isinstance(body,str) and n in bodies,(name,n)
            assert bodies[n]==body,(name,n)
            checked.append({"name":n,**pin(body.encode())})
        unchanged[name]={"source":pin(old_raw),"checked_bodies":checked}
    report={
        "schema":"joint3838-f32-saved-status7-independent-source-review-v1",
        "status":"PASS_READ_ONLY_DIAGNOSIS_ONLY",
        "source":pin(raw),"whole_function_count":3838,
        "original_case":{name:pin((originals/name).read_bytes()) for name in (
            "case-072-result.json","case-072-frames.json","case-072-transport.json")},
        "all_original_20_frame_segments_verified":True,
        "actual_failure":{"case":72,"frame":16,"request":pin(request16),"response":pin(response16),
            "request_record_words":list(record),"observed_status":7,"observed_rows":[]},
        "scalar_format_reasoning":{"kind":4,"input_f64_word":f64_125,"target_dtype":0,
            "numel":1,"expected_f32_word":f32_125,"no_grad":1,"reserved":0,
            "scope":"Exact decoded input and source branch/value check; no HIA execution claimed."},
        "call_closures":analyses,"unchanged_original_bodies":unchanged,
        "findings":[
            "All direct terror calls in these complete transitive closures have an explicit constant status.",
            "The address/version/store/finish closures contain no terror status 7 sink.",
            "Lookup status 7 is confined to its top-level ranknf64prefix_contains rejection.",
            "Admission status 7 is confined to top-level contains or the F32 leaf/binding/metadata branches.",
            "All three contains loops return zero directly for a kind40==0 starting leaf.",
            "The old post-admission metadata-reentry hypothesis is not supported by the actual source.",
        ],
        "limits":[
            "Static call-closure analysis is not an execution trace of the rejected native frame.",
            "Private descriptor fields were not read from the native process.",
            "No fix, native numerical pass, original35 pass, or whole-project completion is claimed.",
        ],
        "producer_executed":False,"native_executed":False,"Torch_executed":False,
    }
    out=Path(a.output);out.mkdir(parents=True,exist_ok=False)
    all_members.update(("scalar_float_fill_command", "scalar_float_fill_convert", "scalar_float_fill_narrow"))
    archive_raw=encode({n:bodies[n] for n in sorted(all_members)})
    archive=gzip.compress(archive_raw,compresslevel=9,mtime=0)
    assert gzip.decompress(archive)==archive_raw
    write(out/"complete-closure-bodies.json.gz.b64",base64.b64encode(archive)+b"\n")
    write(out/"complete-closure-bodies-index.json",encode({
        "gzip":pin(archive),"decoded":pin(archive_raw),"functions":len(all_members),
        "original_whole_source":pin(raw)}))
    write(out/"report.json",encode(report))
    print(json.dumps({"status":report["status"],"report":pin((out/"report.json").read_bytes()),
        "complete_closure_functions":len(all_members),"gzip":pin(archive)},sort_keys=True))
if __name__=="__main__":main()

