import hashlib,json,os,stat,zlib
from pathlib import Path
R=Path("/tmp/HeptaTorch-current-clone3143-proof-recovery-v1");D=Path("/tmp/HeptaTorch-current-clone3143-library-readback-v1")
created=json.loads((R/"library-create.json").read_bytes())["results"];rows=[]
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
for c in created:
 old=R/c["file_name"];new=D/c["file_name"];a=new.lstat()
 assert stat.S_ISREG(a.st_mode) and not new.is_symlink() and a.st_nlink==1
 raw=new.read_bytes();assert raw==old.read_bytes() and len(raw)==c["file_size_bytes"]
 assert os.getxattr(new,"user.library-file-id").decode()==c["library_file_id"]
 for x in c["xattrs"]:assert os.getxattr(new,x["name"]).decode()==x["value"]
 z=zlib.decompressobj(31);full=z.decompress(raw)+z.flush();assert z.eof and not z.unused_data and not z.unconsumed_tail
 oldfull=old.with_suffix("").read_bytes();assert full==oldfull
 d=json.loads(full)
 if "Source_Admission" in c["file_name"]:
  assert d["status"]=="PASS_COMPLETE_SOURCE_INVERSE" and d["functions"]==3143 and d["all_complete_inputs_unchanged"]
  assert d["graft"]["complete_current_parent_inverse"] and d["full_original3131_admission"]["status"]=="PASS_COMPLETE_SOURCE_INVERSE"
  detail=dict(source=d["source"],changed=d["graft"]["changed"],added=d["graft"]["added"],protected_functions=len(d["graft"]["protected_current_bodies"]),full_current_original_readonly=len(d["complete_source_proof"]["all_original_readonly_closures"]),new_readonly=len(d["complete_source_proof"]["new_readonly_closures"]),strict_parser=d["complete_source_proof"]["strict_source_parser"],corruption_controls=d["corruption_controls"],physical_source_inputs=len(d["source_inputs"]),fixed_producer_inputs=len(d["inputs"]))
 else:detail=dict(whole_comparison_fields=sorted(d))
 rows.append(dict(file_name=c["file_name"],library_file_id=c["library_file_id"],file_id=c["file_id"],version=c["current_version_number"],compressed=pin(raw),complete_uncompressed=pin(full),fresh_path=str(new),original_path=str(old),all_bytes_equal=True,complete_CRC_EOF=True,library_identity_xattrs_verified=True,complete_json_parse=True,detail=detail))
report=dict(schema="heptatorch.current-clone3143.full-Library-proof-readback.v1",status="PASS_COMPLETE_INDEPENDENT_LIBRARY_READBACK",files=rows,actual_candidate_native_qualification=False)
(R/"independent-library-readback.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(report,sort_keys=True),flush=True)

