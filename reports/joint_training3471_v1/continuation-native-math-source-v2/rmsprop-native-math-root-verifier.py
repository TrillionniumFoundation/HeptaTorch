from pathlib import Path
import json,hashlib,struct
root=Path("/run/heptatorch-root-native-review-v2")
a=json.loads((root/"math-report.json").read_bytes());r=json.loads((root/"reference.json").read_bytes())
assert a["status"]=="PASS_NATIVE_FINITE_RMSPROP_MATH_ONLY" and a["differences"]==[]
assert len(a["rows"])==len(r["rows"])==a["cases"]==26
count=cycles=none=0
fields=("index","gradient_is_none","step_dtype","parameter","gradient","state")
for got,want in zip(a["rows"],r["rows"]):
    assert got["name"]==want["spec"]["name"]
    assert len(got["cycles"])==len(want["cycles"])
    for g,w in zip(got["cycles"],want["cycles"]):
        for f in fields:assert g[f]==w[f],(got["name"],g["index"],f)
        cycles+=1;none+=g["gradient_is_none"]
        count+=len(g["parameter"])+len(g["gradient"] or [])+sum(len(x) for x in g["state"].values())
assert (cycles,count,none)==(124,1931,41)
assert a["native_frames"]==151 and a["native_terminal"]["exit_code"]==0
assert a["native_terminal"]["stdout_EOF"] and a["native_terminal"]["stderr_EOF"]
assert all(a[k] is False for k in ("whole_3487_runtime_qualified","public_RMSprop_API_qualified","full_PyTorch_rewrite_complete"))
f32=lambda x:struct.unpack("<I",struct.pack("<f",x))[0]
f64=lambda x:struct.unpack("<Q",struct.pack("<d",x))[0]
assert a["native_controls"]==[f32(-0.5),f32(1-.99),f32(16777216.),f64(16777217.),f32(16777216.),f64(16777216.)]
p=json.loads((root/"paired-report.json").read_bytes())
assert p["complete_products_identical"] and p["one_byte_identical_paired_image_executed"]
assert p["source"]==a["source"] and p["native"]==a["native"]
out={"schema":"heptatorch.rmsprop.native-math.independent-full-report-review.v1","status":"PASS_ALL_REPORTED_NATIVE_WORDS_EQUAL_COMPLETE_FROZEN_REFERENCE","cases":26,"snapshots":cycles,"exact_words":count,"grad_none_snapshots":none,"native_frames":151,"all_64_bit_integers_parsed_losslessly":True,"raw_reports":{x:{"bytes":len((root/x).read_bytes()),"sha256":hashlib.sha256((root/x).read_bytes()).hexdigest()} for x in ("math-report.json","reference.json","paired-report.json")},"public_RMSprop_API_qualified":False,"whole_3487_runtime_qualified":False,"full_PyTorch_rewrite_complete":False}
(root/"root-math-review.json").write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
print(json.dumps(out,sort_keys=True))
