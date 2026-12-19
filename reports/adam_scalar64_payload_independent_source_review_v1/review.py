#!/usr/bin/env python3
"""Independent read-only source and completed-report review; never runs a producer."""
import ast,hashlib,json,re,stat,sys
from pathlib import Path
def need(ok,msg):
    if not ok: raise ValueError(msg)
def pin(raw): return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def js(x): return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path):
    a=path.lstat();r=path.read_bytes();b=path.lstat()
    attrs=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and all(getattr(a,k)==getattr(b,k) for k in attrs),"whole stable file "+str(path))
    return r
def bodies(raw):
    return {m[1].decode():m[0] for m in re.finditer(rb"^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\n(?:(?!^fn ).)*?^end\n",raw,re.M|re.S)}
def main():
    root=Path("/run/heptatorch-root-scalar64-v1")
    src=root/"package/source";out=Path("/run/heptatorch-integration-scalar64-review-v1")
    need(not out.exists(),"new review output")
    names=["scalar_option.hepta","payload_new.hepta","group_payload.hepta","payload.hepta","payload_wire.hepta","assemble_payload.py","source-assembly.json","parent-functions.json","inputs.lock.json","freeze_payload_cases.py","qualify_payload.py"]
    source={n:read(src/n) for n in names}
    parents=json.loads(source["parent-functions.json"])
    original={}
    for row in parents["functions"]:
        name=row["name"];raw=read(src/"parent-functions"/(name+".hepta"))
        need(pin(raw)=={k:row[k] for k in ("bytes","sha256")},"whole parent function")
        original[name]=raw
    funcs=bodies(source["payload.hepta"]);new=bodies(source["payload_new.hepta"])
    option=bodies(source["scalar_option.hepta"]);group=bodies(source["group_payload.hepta"])
    need(set(new)=={"adam_scalar64_word","adam_scalar64_defaults","adam_scalar64_resolved_word"},"three new helpers")
    need(set(option)=={"adam_scalar64_option_valid"} and set(group)=={"adam_scalar64_group_payload"},"validation and group helper")
    unchanged={n:r for n,r in original.items() if not n.startswith("owned_adam_")}
    need(len(unchanged)==8 and all(funcs[n]==r for n,r in unchanged.items()),"all eight whole original callees unchanged")
    old=original["owned_adam_group_payload"]
    derived=old.replace(b"fn owned_adam_group_payload(",b"fn adam_scalar64_group_payload(",1).replace(b'"function":"owned_adam_word"',b'"function":"adam_scalar64_word"',1)
    need(derived==source["group_payload.hepta"],"group exactly two edits")
    restored=derived.replace(b"fn adam_scalar64_group_payload(",b"fn owned_adam_group_payload(",1).replace(b'"function":"adam_scalar64_word"',b'"function":"owned_adam_word"',1)
    need(restored==old,"complete original group inverse")
    header=b"hia-asm.v1 hepta.hia.program.v8 adam_scalar64_payload_v1\nexports(getr,putw,adam_scalar64_defaults,adam_scalar64_group_payload,adam_scalar64_resolved_word)\n"
    need(header+b"".join(unchanged[n] for n in sorted(unchanged))+source["scalar_option.hepta"]+source["payload_new.hepta"]+derived==source["payload.hepta"],"entire assembled source identical")
    need(len(funcs)==13 and set(funcs)==set(unchanged)|set(new)|set(option)|set(group),"all complete function names")
    for name in ("assemble_payload.py","freeze_payload_cases.py","qualify_payload.py"):ast.parse(source[name],filename=name)
    lock=json.loads(source["inputs.lock.json"])
    for name,want in lock["files"].items():need(pin(read(src/name))==want,"whole original input lock "+name)
    wire=source["payload_wire.hepta"].decode()
    need('fn step(sv0:readbuf,sv1:mutbuf,sv2:buffer,sv3:readbuf) -> (buffer,u32)' in wire,"actual entropy ABI four input roles")
    need(wire.index('"function":"adam_scalar64_defaults"')<wire.index('"function":"adam_scalar64_group_payload"')<wire.index('"function":"adam_scalar64_resolved_word"'),"validation before resolution")
    need('sv64:bool = compare.lt(sv62,sv63)' in wire and 'sv63:u64 = const() {"value":8}' in wire,"resolution only fields zero to seven")
    report_raw=read(root/"native-v3/report.json")
    need(pin(report_raw)==dict(bytes=299677,sha256="44c0ec3f63923db4f258386eab254413034f7d5a71224bf211dc99c17425935b"),"entire original native report")
    actual=json.loads(report_raw)
    need(actual["status"]=="PASS_NATIVE_ABI3_PAYLOAD_COMPONENT" and len(actual["cases"])==467 and actual["differences"]==0,"reported component result")
    need(all(c["exact_bytes_equal"] and c["actual_hex"]==c["expected_hex"] for c in actual["cases"]),"all 467 complete original frame comparisons")
    workload=read(src/"workload.json");cases=json.loads(workload)["cases"]
    need(len(cases)==467 and [c["name"] for c in cases]==[c["name"] for c in actual["cases"]],"same whole frozen corpus order")
    for expected,observed in zip(cases,actual["cases"],strict=True):
        wanted=b"HTOWNS01"+(96).to_bytes(8,"little")+bytes.fromhex(expected["expected_hex"])
        need(wanted.hex()==observed["expected_hex"],"original oracle bytes are the compared expected bytes")
    findings=[
      dict(area="numeric fields 0..4",conclusion="Magnitude/sign comparisons exactly accept nonnegative IEEE binary64 including signed zero; fields 1 and 2 require strictly less than one; fields 0,3,4 permit positive infinity. Every NaN has magnitude greater than infinity and is rejected. No f32 narrowing appears."),
      dict(area="fields 5,6,7",conclusion="Fields 5 and 6 accept only u64 zero or one. Field 7 requires zero. Other field numbers are rejected by the new helper; actual defaults/resolution loops visit only 0..7."),
      dict(area="payload geometry",conclusion="Entire original optimizer_payload enforces aligned offset, offset >= declared floor, offset <= input length, and requested bytes <= remaining length. Group checks count <=4096 and mask<=127 before 80+8*count computation."),
      dict(area="inheritance",conclusion="Every unset group slot must contain zero. Set bits select the corresponding full u64 override; unset bits select the full u64 default. Field 7 cannot be overridden. No floating arithmetic or conversion alters selected words."),
      dict(area="original group inverse",conclusion="The whole 3386-byte old group helper is recovered by exactly reversing the function name and validation callee. Original count, mask, length, unused-slot and first-error behavior remain."),
      dict(area="resolver precondition",conclusion="adam_scalar64_resolved_word relies on successful defaults and group validation and a field in 0..7. The current wire enforces these before the call. Future production callers must preserve these preconditions; this is not an independently validating public endpoint."),
      dict(area="scope",conclusion="This is standalone option validation/transport. Parameter token membership, persistent optimizer format, public optimizer routing, and power/update arithmetic are not implemented or qualified by these helpers.")
    ]
    result=dict(schema="heptatorch.scalar64-payload.independent-source-review.v1",status="PASS_COMPLETE_SOURCE_AND_EXISTING_REPORT_REVIEW",
      parent_manifest=pin(source["parent-functions.json"]),declared_parent=dict(bytes=parents["parent_bytes"],sha256=parents["parent_sha256"]),
      complete_current_parent_aggregate_read_by_this_review=False,whole_parent_captures={n:pin(r) for n,r in original.items()},
      complete_sources={n:pin(r) for n,r in source.items()},whole_unchanged_parent_callees=8,whole_assembled_functions=13,
      group_forward_inverse_equal=True,whole_original_record=pin(report_raw),whole_frozen_workload=pin(workload),
      original_report_case_count=467,original_report_accepted=actual["accepted"],original_report_rejected=actual["rejected"],
      all_original_expected_and_actual_frame_bytes_rechecked=True,findings=findings,blocking_source_defects_found=[],
      new_native_execution=False,new_oracle_execution=False,original_oracle_modified=False,
      production_optimizer_transport_qualified=False,persistent_optimizer_format_qualified=False,optimizer_power64_qualified=False)
    out.mkdir()
    (out/"review.json").write_bytes(js(result))
    (out/"complete-reviewed-source.json").write_bytes(js({n:r.decode() for n,r in source.items()}|{"parent-functions/"+n+".hepta":r.decode() for n,r in original.items()}))
    print(js(dict(status=result["status"],review=pin(js(result)),source_capture=pin(read(out/"complete-reviewed-source.json")),findings=findings)).decode(),end="")
if __name__=="__main__":main()
