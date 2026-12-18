import hashlib, importlib.util, json, pathlib, re
root = pathlib.Path("/tmp/heptatorch-core3670-link-capacity-review-v1")
pkg = pathlib.Path("/run/heptatorch-combined-core3670-v3/package/frozen-builder/tools/current_runtime/integrated_is_set_to1317_v1")
part_path = pkg / "partition_portable.py"
spec = importlib.util.spec_from_file_location("fixed_partition_capacity_review", part_path)
part = importlib.util.module_from_spec(spec); spec.loader.exec_module(part)
rng = (pkg/"rng03.hepta").read_bytes(); owners=(pkg/"owners.hepta").read_bytes()
rows=[]
for label,path,prefix in [
    ("3670",pathlib.Path("/run/heptatorch-combined-core3670-v3/source-v1/aggregate.hepta"),"combinedcore3670"),
    ("3607",pathlib.Path("/tmp/heptatorch-public-metadata3606-v1/source-v1/aggregate.hepta"),"typedmetadata3607")]:
    actual=json.loads((root/(label+"-build.json")).read_bytes())
    raw=path.read_bytes(); assert hashlib.sha256(raw).hexdigest()==actual["source_sha256"]
    units=part.partition(raw,rng,owners,prefix)
    assert len(units)==len(actual["units"])
    result=[]
    for (name,source),old in zip(units,actual["units"]):
        assert name==old["name"] and hashlib.sha256(source).hexdigest()==old["source_sha256"]
        parsed=part.build.parse_source(source,unit=True)
        imports=set(parsed["imports"])
        calls=re.findall(rb' = call\([^\n]*\) \{"function":"(\w+)"\}',source)
        external=[x.decode() for x in calls if x.decode() in imports]
        result.append(dict(name=name,bytes=len(source),sha256=hashlib.sha256(source).hexdigest(),
            definitions=len(parsed["definitions"]),imports=len(imports),external_call_sites=len(external)))
    rows.append(dict(candidate=label,source_sha256=hashlib.sha256(raw).hexdigest(),units=result,
        exact_32_or_31_executed_source_pins=True,
        declared_external_call_sites=sum(x["external_call_sites"] for x in result)))
proof=dict(schema="heptatorch.core3670.source-partition-capacity.v1",
    note="External source call-site count; actual object relocation table census remains separate.",
    compiler_executed=False,linker_executed=False,machine_code_decoded=False,candidates=rows)
(root/"source-partition-capacity.json").write_text(json.dumps(proof,indent=2,sort_keys=True)+"\n")
print(json.dumps([dict(candidate=x["candidate"],units=len(x["units"]),external_call_sites=x["declared_external_call_sites"]) for x in rows]))
