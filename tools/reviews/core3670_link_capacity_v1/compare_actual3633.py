import hashlib, importlib.util, json, pathlib, re
r=pathlib.Path("/tmp/heptatorch-core3670-link-capacity-review-v1")
p=pathlib.Path("/run/heptatorch-adagrad3633-evidence-recovery-v1/replay-observed-v1/captured/tmp/HeptaTorch-adagrad3633-H-v2/native-sampled-v3/build/native-first")
s=importlib.util.spec_from_file_location("exact_metadata_reader",r/"read_metadata.py")
m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
report_raw,report_pin=m.read(p/"build.json")
b=json.loads(report_raw)
assert b["source_sha256"]=="de0f20d8118312b241c916ee3c9a6a91502ec57916398749217b8bdd6c413577"
assert b["native_sha256"]=="07c9d2edc32331c14549c4ec4c5c02b44c71a826d46455b19319148bc50c6c3a"
assert b["link_exit"]==0 and len(b["units"])==32
rows=[]
for unit in b["units"]:
    raw,pin=m.read(p/(unit["name"]+".o"),(unit["object_bytes"],unit["object_sha256"]))
    row=m.parse_object(raw,unit["name"])
    src,src_pin=m.read(p/(unit["name"]+".hepta"))
    assert src_pin["sha256"]==unit["source_sha256"]
    imports=set(re.findall(rb"^fn (\w+)\([^\n]* external\(\)$",src,re.M))
    calls=re.findall(rb' = call\([^\n]*\) \{"function":"(\w+)"\}',src)
    source_count=sum(x in imports for x in calls)
    row.update(object_pin=pin,source_pin=src_pin,external_source_calls=source_count)
    assert source_count==row["allocated_relocation_rows"],unit["name"]
    rows.append(row)
for row in rows:
    unit=row["unit"];raw,pin=m.read(p/(unit+".o"),(row["object_pin"]["bytes"],row["object_pin"]["sha256"]))
    assert pin==row["object_pin"]
out=dict(schema="heptatorch.core3670.original3633-object-capacity-comparison.v1",
    status="PASS_ALL32_ORIGINAL_OBJECT_METADATA_AND_SOURCE_COUNTS",
    candidate="3633 only; no 3670 object qualification",
    source_sha256=b["source_sha256"],native_sha256=b["native_sha256"],
    report_pin=report_pin,object_tables=rows,
    relocation_rows=sum(x["allocated_relocation_rows"] for x in rows),
    source_external_calls=sum(x["external_source_calls"] for x in rows),
    section_rows=sum(x["section_count"] for x in rows),symbol_rows=sum(x["symbol_rows"] for x in rows),
    all32_object_source_call_counts_match=True,all_objects_unchanged=True,
    compiler_executed=False,linker_executed=False,machine_code_decoded=False,
    native_executed=False)
(r/"actual3633-object-comparison.json").write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
print(json.dumps({k:v for k,v in out.items() if k!="object_tables"}))
