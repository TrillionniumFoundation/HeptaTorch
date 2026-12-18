#!/usr/bin/env python3
"""Derive and AST-check an unexecuted multiplication80 completed-data reader."""
import argparse,ast,hashlib,json
from pathlib import Path

def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def need(ok,message):
 if not ok:raise ValueError(message)
def encode(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def functions(source):
 tree=ast.parse(source);return {n.name:ast.get_source_segment(source,n) for n in tree.body if isinstance(n,ast.FunctionDef)}
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--root",type=Path,required=True);p.add_argument("--output",type=Path,required=True);p.add_argument("--input-pin",type=Path);a=p.parse_args()
 root=a.root;old=(root/"basis/readback.py").read_bytes()
 need(pin(old)==dict(bytes=35017,sha256="0b67fe53c18efc25691e93cc450508b85f845bc8b7f037c98a15924e72e37bf8"),"entire original80 reader")
 prefix=(root/"draft-inputs/prefix.txt").read_bytes();helper=(root/"draft-inputs/transport-helper.txt").read_bytes()
 need(pin(prefix)==dict(bytes=13620,sha256="2db737ff4acc66747f9e9264bcaf7b25a8e6c2c337280b56189dfe7dceea5d67"),"whole prepared prefix")
 need(pin(helper)==dict(bytes=1383,sha256="bbfb23d8124134a025d3895527b9614f6f6f578c30949c57120d6921f46f969e"),"whole pure transport helper")
 input_pin=None
 if a.input_pin:
  input_pin=json.loads(a.input_pin.read_bytes());need(set(input_pin)=={"bytes","sha256"} and type(input_pin["bytes"]) is int and input_pin["bytes"]>0 and len(input_pin["sha256"])==64 and all(c in "0123456789abcdef" for c in input_pin["sha256"]),"one complete externally frozen configuration identity")
 text=old.decode();edits=[]
 def change(before,after,count=None,reason=""):
  nonlocal text
  actual=text.count(before);count=actual if count is None else count
  need(before and after and actual==count and count>0 and after not in text,"strict complete source replacement")
  edits.append(dict(before=before,after=after,count=count,reason=reason));text=text.replace(before,after)
 change('"""Pure, lossless reconstruction and independent reading of the completed reference80."""','"""Pure, lossless reading of completed multiplication80 data; never execute the subject."""',1,"explicit completed-data scope")
 assignment="INPUT_PIN="+repr(input_pin)+"\n"
 change('AUDIT={',assignment+'AUDIT={',1,"draft remains unexecutable until separately frozen configuration is bound")
 change("def main():\n",helper.decode()+"def main():\n",1,"strict whole8+2 bounded transport reader")
 start=text.index(' parser=argparse.ArgumentParser(allow_abbrev=False);')
 end=text.index(' source=artifacts/"source";source_index=parse(files["source/source-index.json"])',start)
 change(text[start:end],prefix.decode(),1,"new full60 actual archive layout, complete manifest/identity/nlink source, all transport CRC/EOF and exact archive bytes")
 change('dict(bytes=663582,sha256="fbee2a82862ccf73d70ac069736635476c87f002bdf5302950e372224a007e7c"),"actual59-file native capsule used only as pure-source basis"', 'dict(bytes=1051017,sha256="a065a29a4b429fbd6b3c483b3c39754f52c15c5824342528e0be3b5aaf0f0207"),"actual77-file multiplication native capsule used only as pure-source basis"',1,"complete current native source packet; no module import")
 change('singlediv80-report.json','singlemul80-report.json',reason="actual worker result path")
 change('PASS_COMPLETE_FIXED_TORCH80_F64_DIVISION_AND_FULL_CUSTODY','PASS_COMPLETE_FIXED_TORCH80_F64_MULTIPLICATION_AND_FULL_CUSTODY',1,"actual complete coordinator status")
 change('OBSERVED_ALL80_ACTUAL_FIXED_TORCH_F64_DIVISION','OBSERVED_ALL80_ACTUAL_FIXED_TORCH_F64_MULTIPLICATION',1,"actual complete worker status")
 change('receipt["pid"]==2938267','receipt["pid"]==3809519',1,"actual6289 worker PID; all original PID/argv/cwd/EOF guards retained")
 change('outer["actual_singlediv80_report"]','outer["actual_singlemul80_report"]',1,"actual output field")
 before=' original_terminal=terminal(raws["durable/owner155_div80_reference_original_status.json"],raws["durable/owner155_div80_reference_original_streams.json"],"1a289af51c1-774e-5a86")\n copy_terminal=terminal(raws["durable/owner155_div80_reference_archive_v2_status.json"],raws["durable/owner155_div80_reference_archive_v2_streams.json"],"1a289bdb6aa-774e-5af0")'
 after=' original_terminal=terminal(raws["original-reference-terminal.json"],raws["original-reference-streams.json"],"1a28a95f308-774e-6289")\n need(copy_terminal["job_id"]=="1a28abfa991-774e-642d","same complete original successful data copier")'
 change(before,after,1,"actual reference and archive durable terminal identities")
 change('single_gzip(numeric_gzip[:-1],4475640)','single_gzip(numeric_gzip[:-1],4495119)',1,"original truncation control exact new complete bound")
 change('single_gzip(numeric_gzip+b"x",4475640)','single_gzip(numeric_gzip+b"x",4495119)',1,"original trailing-data rejection exact new bound")
 before=' rows=case_module.cases();counts=pure_scope["validate_rows"](rows,numerical["rows"])'
 after=before+'\n need(counts["events"]==240 and counts["backwards"]==204 and counts["errors"]==16 and counts["mutations"]==24,"entire actual multiplication lifecycle population")'
 change(before,after,1,"explicit full population; never replace actual values")
 before=' need(read(args.inputs)==input_raw and read(args.custody)==custody_input_raw,"whole immutable reconstruction inputs reread")'
 after=before+'\n for name,row in config["frozen_records"].items():need(read(row["path"])==raws[name],"all whole frozen records unchanged")\n for descriptor in config["transports"].values():\n  for row in descriptor["parts"]:want(read(row["path"]),row["pin"],"all complete transport responses unchanged")\n for row in custody_manifest["parts"]:want(read(Path(config["custody_parts_root"])/path_safe(row["path"])),{k:row[k] for k in ("bytes","sha256")},"all43 complete custody parts unchanged")\n need(read(config["custody_manifest"]["path"])==custody_manifest_raw,"whole original custody transport manifest unchanged")\n for name,raw in files.items():need(read(Path(config["complete_root"])/name)==raw,"all60 complete physical input files unchanged")\n need(read(config["numeric_path"])==numeric_raw and read(config["numeric_gzip_path"])==numeric_gzip and read(config["small_packet_path"])==small_raw and read(config["small_gzip_path"])==small_gzip,"all complete restored transport inputs unchanged")'
 change(before,after,1,"complete new immutable input reread")
 change('heptatorch.singlediv80.complete-reference-independent-lossless-readback.r155.v1','heptatorch.singlemul80.complete-reference-independent-lossless-readback.r157.v1',1,"separate actual multiplication evidence namespace")
 change('file_count=46,payload_bytes=30888964,all46_original_bytes_and_modes_reconstructed=True,all46_restored_files_reread=True','file_count=60,payload_bytes=31561800,all60_original_bytes_and_modes_reconstructed=True,all60_restored_files_reread=True',1,"actual complete archive population")
 change('original_archive=archive_report["archive"]','original_archive=archive_report["archive"]["gzip"]',1,"actual nested whole gzip identity")
 change('exact_manifest_json=typed_counts(manifest)','exact_manifest_json=typed_counts(original_manifest)',1,"entire unchanged original numeric identity tokens")
 change('new_reference_or_native_execution=False,new_private_installation_scan=False,native_qualification=False','original_directory_modes_captured=False,original_directory_modes_not_inferred=True,original_directory_names_fully_preserved=True,original_file_nlink_source="complete pinned successful copier state/read predicate",new_reference_or_native_execution=False,new_private_installation_scan=False,native_qualification=False',1,"honest original directory-mode and nlink evidence boundary")
 change('files=46,payload_bytes=30888964','files=60,payload_bytes=31561800',1,"actual final stdout census")
 current=text.encode();restored=text
 for e in reversed(edits):
  need(restored.count(e["after"])==e["count"],"whole inverse occurrence");restored=restored.replace(e["after"],e["before"])
 need(restored.encode()==old,"entire original reader byte identity restored")
 old_functions=functions(old.decode());new_functions=functions(text)
 helper_pins={}
 for name,body in old_functions.items():
  if name!="main":
   need(new_functions[name]==body,"every complete old pure helper unchanged "+name);helper_pins[name]=pin(body.encode())
 need(set(new_functions)==set(old_functions)|{"reconstruct_transport"},"only one added pure transport helper")
 compile(ast.parse(text),"unexecuted-derived-readback.py","exec")
 out=a.output;need(not out.exists(),"fresh separate draft");out.mkdir(parents=True)
 inverse=dict(schema="heptatorch.singlemul80.complete-reader-whole-inverse.r157.v1",original=pin(old),effective=pin(current),original_source=old.decode(),edits=edits,whole_forward_and_inverse_exact=True,original_helpers_unchanged=helper_pins,input_pin=input_pin,reader_executed=False)
 report=dict(schema="heptatorch.singlemul80.reader-draft-source-admission.r157.v1",status="PASS_COMPLETE_SOURCE_DERIVATION_ONLY",reader=pin(current),inverse=pin(encode(inverse)),whole_original_reader_restored=True,old_helper_count=len(helper_pins),old_helpers=helper_pins,source_AST_compiled_not_executed=True,reader_executed=False,native_or_Torch_or_observer_executed=False,complete_typed_join_performed=False,configuration_bound=input_pin is not None,execution_readiness="requires separately frozen input configuration and Owner execution" if input_pin is None else "source only; actual pure reader not run",population=dict(cases=80,events=240,backwards=204,errors=16,mutations=24,releases=12),original_directory_modes_captured=False,original_directory_modes_not_inferred=True)
 (out/"readback.py").write_bytes(current);(out/"whole-reader-inverse.json").write_bytes(encode(inverse));(out/"source-admission.json").write_bytes(encode(report))
 need((root/"basis/readback.py").read_bytes()==old and (root/"draft-inputs/prefix.txt").read_bytes()==prefix and (root/"draft-inputs/transport-helper.txt").read_bytes()==helper,"all source inputs unchanged")
 print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()

