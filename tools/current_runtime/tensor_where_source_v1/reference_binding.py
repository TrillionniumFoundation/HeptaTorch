#!/usr/bin/env python3
"""Pure, fixed48 retained-evidence binding. Does not execute Torch, HIA or a subprocess."""
from pathlib import Path
import hashlib,json,stat,types
HERE=Path(__file__).resolve().parent
CONFIG=json.loads(r'''{"schema":"heptatorch.where162.fixed48-binding-config.v1","job_id":"1a26e90ee43-10ced-1296b","original_request_canonical_sha256":"71654810109ca8e338b854ffa960a35d584de20742250fd65b2ee6cda40db54b","local":{"reference/record_checker.py":{"bytes":25166,"sha256":"e54bb5baef4aa7733e36de24819388378606233b63dbbdf4b616c7ab6f14f959","git_blob_sha1":"1dc3e574a51b18694265036d76ae0c459cbbbb6e"},"reference/record_analysis.json":{"bytes":527170,"sha256":"0bb1b940edc4d5704757b968564eb9b0d4d8c2e5eb1da8dc81e3c67878566a61","git_blob_sha1":"b8edc7fb452008f146025d9a1b11e6a1d46f0c57"},"reference/original-H-authority.json":{"bytes":130324,"sha256":"bb65043056c06328c076958de7d76b2686740bea90c07defd181a4c06ad2d70e","git_blob_sha1":"777e6bb85258bceedb1c56d8d9e35b3c3e830380"},"reference/original-intent.json":{"bytes":6904,"sha256":"e3ac3ab7767ecad454f5884b1f23e9263094446bac348ef889178369d8e3b1fb","git_blob_sha1":"a95009ea70dd48ea89b33487cf0b80ee5924aa24"},"reference/frozen-recipes.py":{"bytes":6442,"sha256":"ea6563e7601f33dc648b4eeda953b61848ac2e79f84337e114d7ad43651324f1","git_blob_sha1":"ae0036988e7bc4e667ee853ee5959eea8d11f128"},"reference/original-observer.py":{"bytes":17830,"sha256":"923d8f56d7a1c08daf1234c871a66b5db430a5241a578f4fa8de989e1b56a2fa","git_blob_sha1":"75db4f6724fc4dbb903d47f7cff409c125bd93da"},"reference/original-inputs.json":{"bytes":92211,"sha256":"6f703741a6360965a9ea1f886db3c0c1025279b93f05a5dac26c1283b0e4a726","git_blob_sha1":"8bd13fcb11d122b573d0abdf8804caa3d14e76f5"},"reference/original-observer-derivation.json":{"bytes":90186,"sha256":"90c21cba396428e920947594a907d516110abc58f220c4dc5190a999adc58dc3","git_blob_sha1":"1a7e8858646a36fb11df8ab9b4fefedf3d599769"}},"external":{"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/scope-where162-fixed48-reference-v1.py":{"bytes":17830,"sha256":"923d8f56d7a1c08daf1234c871a66b5db430a5241a578f4fa8de989e1b56a2fa","mode":384},"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/scope-where162-fixed48-reference-inputs-v1.json":{"bytes":92211,"sha256":"6f703741a6360965a9ea1f886db3c0c1025279b93f05a5dac26c1283b0e4a726","mode":384},"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/scope-where162-fixed48-reference-v1-derivation.json":{"bytes":90186,"sha256":"90c21cba396428e920947594a907d516110abc58f220c4dc5190a999adc58dc3","mode":384},"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/scope-where162-fixed48-cases-v1.py":{"bytes":6442,"sha256":"ea6563e7601f33dc648b4eeda953b61848ac2e79f84337e114d7ad43651324f1","mode":384},"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/scope-where162-fixed48-reference-intent-v1.json":{"bytes":6904,"sha256":"e3ac3ab7767ecad454f5884b1f23e9263094446bac348ef889178369d8e3b1fb","mode":384},"/home/qq/heptatorch-work/20261210-96be4b2d/where162-fixed48-reference-v1/observations.jsonl":{"bytes":918723,"sha256":"948a2c6f7b190b8431ee4a2edee86589360caf9d4cfe9cc16dc45feb61d76ea4","mode":384},"/home/qq/heptatorch-work/20261210-96be4b2d/where162-fixed48-reference-v1/report.json":{"bytes":51484,"sha256":"5788f47f018f447401704f6d7ff216bc5cb200c6b359e958f3a097f40890f445","mode":384}},"original_C_paths":{"observer":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/scope-where162-fixed48-reference-v1.py","inputs":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/scope-where162-fixed48-reference-inputs-v1.json","derivation":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/scope-where162-fixed48-reference-v1-derivation.json","recipes":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/scope-where162-fixed48-cases-v1.py","intent":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/scope-where162-fixed48-reference-intent-v1.json"},"observations_path":"/home/qq/heptatorch-work/20261210-96be4b2d/where162-fixed48-reference-v1/observations.jsonl","report_path":"/home/qq/heptatorch-work/20261210-96be4b2d/where162-fixed48-reference-v1/report.json","expected_counts":{"alias_then_output":23,"cases":48,"constructor_rejections":1,"empty_outputs":3,"fresh_output_relationships":135,"initial_version_zero":45,"input_version_witnesses":135,"operator_rejections":2,"output_then_alias":22,"outside_promotion_characterizations":2,"outside_promotion_elements":12,"raw_bool_cases":9,"raw_bool_noncanonical_output_bytes":456,"same_dtype_elements":920,"same_dtype_opaque_cases":43,"snapshot_fields":26979,"snapshots":1587,"success":45},"expected_refusals":32}''')
def need(value,why):
 if not value:raise ValueError(why)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def _read(path,pin=None):
 path=Path(path);a=path.lstat()
 need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"reference regular single-link file")
 raw=path.read_bytes();b=path.lstat()
 identity=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode)
 need(identity(a)==identity(b)and len(raw)==a.st_size,"reference whole stable file")
 need(pin is None or sha(raw)==pin,"reference exact file SHA")
 return raw
def module(raw,path,name):
 result=types.ModuleType(name);result.__file__=str(path)
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),result.__dict__)
 return result
def verify_captured(local,external,run_record_controls=False):
 need(set(local)==set(CONFIG["local"])and set(external)==set(CONFIG["external"]),"reference complete captured file denominator")
 for name,row in CONFIG["local"].items():
  raw=local[name];need(type(raw)is bytes and len(raw)==row["bytes"]and sha(raw)==row["sha256"],"reference local complete bytes "+name)
 for name,row in CONFIG["external"].items():
  raw=external[name];need(type(raw)is bytes and len(raw)==row["bytes"]and sha(raw)==row["sha256"],"reference external complete bytes "+name)
 paths=CONFIG["original_C_paths"]
 for name,key in(("reference/original-observer.py","observer"),("reference/original-inputs.json","inputs"),("reference/original-observer-derivation.json","derivation"),("reference/frozen-recipes.py","recipes"),("reference/original-intent.json","intent")):
  need(local[name]==external[paths[key]],"all five original physical C files equal exact retained texts")
 authority=json.loads(local["reference/original-H-authority.json"])
 need(set(authority)=={"schema","job_id","request","launch_raw","terminal_raw","output_pages_raw"}and authority["schema"]=="heptatorch.original-H-authority.v1","original six-field H authority")
 job=CONFIG["job_id"];need(authority["job_id"]==job,"fixed original job id")
 intent=json.loads(local["reference/original-intent.json"])
 request=authority["request"];need(request==intent["request"],"complete actual request equals approved original intent")
 request_bytes=json.dumps(request,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode()
 need(sha(request_bytes)==CONFIG["original_request_canonical_sha256"]==intent["request_canonical_sha256"],"full original request canonical identity")
 launch=json.loads(authority["launch_raw"]);terminal=json.loads(authority["terminal_raw"])
 need(launch["reused"]is False and launch["job"]["id"]==job and launch["job"]["launch_state"]=="launched"and launch["launch"]["ok"]is True,"original first positive launch")
 for name in("args","cwd","executable","host","idempotency_key"):
  need(launch["job"][name]==request[name],"original launch field "+name)
 need(launch["job"]["env_keys"]==sorted(request["env"]),"all original environment names")
 need(terminal["job_id"]==job and terminal["state"]=="succeeded"and terminal["exit_code"]==0 and terminal["timed_out"]is False and terminal["cancelled"]is False and terminal["automatic_retry"]is False,"original terminal succeeded0")
 need(terminal["output_complete"]is True and terminal["output_durable"]is True and terminal["terminal_publication_confirmed"]is True,"original full durable terminal")
 streams={"stdout":bytearray(),"stderr":bytearray()};pages=authority["output_pages_raw"]
 need(type(pages)is list and len(pages)==3,"all original three H pages")
 totals={"stdout":38282,"stderr":0}
 for ordinal,page_raw in enumerate(pages):
  need(type(page_raw)is str,"original H page text retained")
  page=json.loads(page_raw);need(page["job_id"]==job,"every H page original job")
  for name in streams:
   part=page[name];raw=bytes.fromhex(part["bytes_hex"])
   need(raw.decode("utf-8")==part["text"]and raw.hex()==part["bytes_hex"],"original H hex/text exact")
   need(part["size"]==totals[name]and part["offset"]==len(streams[name])and part["next_offset"]==part["offset"]+len(raw),"consecutive original H whole-size pages")
   streams[name].extend(raw)
   need(part["eof"]is(len(streams[name])==totals[name]),"original H EOF exact")
   if ordinal==len(pages)-1:need(part["eof"]is True,"original final both EOF")
 for name,raw in streams.items():
  need(len(raw)==totals[name]and terminal["log_bytes"][name]=={"seen":len(raw),"stored":len(raw)},"original seen/stored whole bytes")
  need(terminal["log_errors"][name]is None and terminal["log_synced"][name]is True and terminal["log_truncated"][name]is False,"original untruncated synced stream")
 need(streams["stderr"]==b"","original zero stderr")
 report=json.loads(external[CONFIG["report_path"]]);lines=bytes(streams["stdout"]).decode().splitlines()
 need(len(lines)==6 and json.loads(lines[-1])==report,"all final report fields equal original physical report")
 need(report["counts"]=={"observed":48,"success":45,"rejected":3,"by_operation":{"where.self":{"success":45,"rejected":3}},"by_stage":{"construction:condition":1,"operator":47}},"whole original finite48 counts")
 need(report["source_custody_counts_unchanged"]==[11,12567]and report["custody"]["installed_before_members"]==12567 and report["custody"]["installed_after_members"]==12567,"original full installed custody counts")
 checks=report["custody"]["original_eleven_checks"];need(len(checks)==11 and all(value is True for value in checks.values()),"all eleven actual original source checks")
 need(report["native_executed"]is False and report["candidate_executed"]is False and report["candidate_semantics_not_frozen"]is True and report["full_qualification_matrix"]is False and report["full_upstream_contract_qualified"]is False,"original observation-only report scope preserved")
 raw=external[CONFIG["observations_path"]];need(raw.endswith(b"\n"),"all original observations final LF")
 rows=[json.loads(line)for line in raw.splitlines()]
 recipes=module(local["reference/frozen-recipes.py"],HERE/"reference/frozen-recipes.py","where162_fixed48_readonly_recipes")
 fixed=recipes.rows();original_inputs=json.loads(local["reference/original-inputs.json"])
 need(original_inputs["cases"]==fixed and [row["spec"]for row in rows]==fixed,"all original recipes and observations in original order")
 need(report["observations"]=={"bytes":len(raw),"sha256":sha(raw)}and report["scope"]==original_inputs["scope"],"complete physical observation pins and original scope")
 summaries=[]
 for row in rows:
  spec=row["spec"];out=row.get("output")
  summaries.append(dict(index=spec["index"],label=spec["label"],domain=spec["domain"],status=row["status"],stage=row["stage"],error_type=row.get("error_type"),message=row.get("message"),output_initial_version=None if out is None else out["version"],output_shape=None if out is None else out["shape"],output_strides=None if out is None else out["strides"],output_physical_hex=None if out is None else out["physical_hex"],output_logical_hex=None if out is None else out["logical_hex"],output_relationship=row.get("output_relationship"),inputs_unchanged_by_operation=row.get("inputs_unchanged_by_operation")))
 need(report["observed_summaries"]==summaries,"all48 original report summaries equal complete observations")
 canonical=recipes.canonical_rows()
 need(len(canonical)==report["canonical_cases"]["bytes"]and sha(canonical)==report["canonical_cases"]["sha256"],"original canonical recipe bytes")
 checker=module(local["reference/record_checker.py"],HERE/"reference/record_checker.py","where162_fixed48_pure_record_checker")
 actual=checker.validate_rows(rows,fixed,True);recorded=json.loads(local["reference/record_analysis.json"])
 need(actual["counts"]==CONFIG["expected_counts"]==recorded["counts"]and actual["cases"]==recorded["cases"],"all1587 snapshots and all selected bytes/strides/Version/release records equal independently retained result")
 need(recorded["checker"]["sha256"]==CONFIG["local"]["reference/record_checker.py"]["sha256"]and recorded["observations"]["sha256"]==CONFIG["external"][CONFIG["observations_path"]]["sha256"],"whole checker and observation identities")
 negative_count=0
 if run_record_controls:
  negatives=checker.controls(rows,fixed)
  need(negatives==recorded["negative_record_controls"]and len(negatives)==CONFIG["expected_refusals"],"all32 exact record controls, not HIA semantic kills")
  negative_count=len(negatives)
 return dict(schema="heptatorch.where162.complete-fixed48-binding.v1",job_id=job,cases=48,successes=45,rejected=3,bounded_same_dtype_successes=43,outside_promotion_successes=2,operator_broadcast_refusals=2,constructor_huge_empty_refusals=1,initial_output_Version=0,raw_Bool_cases=9,noncanonical_output_bytes=456,same_dtype_selected_words=920,outside_promotion_words=12,complete_snapshots=1587,snapshot_fields=26979,fresh_output_relationships=135,input_empty_alias_Version_witnesses=135,output_then_alias_releases=22,alias_then_output_releases=23,observations_bytes=len(raw),observations_sha256=sha(raw),original_authority_sha256=sha(local["reference/original-H-authority.json"]),physical_report_sha256=sha(external[CONFIG["report_path"]]),complete_actual_streams=True,original_installed_custody=[11,12567],record_controls_reexecuted=negative_count,HIA_semantic_mutant_kills=0,channels_last_small48_recipe=False,full_matrix_qualified=False,full_upstream_contract_qualified=False,reference_reexecuted=False,native_qualification_transferred=False)
def verify(bind=None,file_bytes=None,run_record_controls=False):
 read=_read if bind is None else bind
 local={}
 for name,row in CONFIG["local"].items():
  raw=read(HERE/name,row["sha256"])if file_bytes is None else file_bytes[name]
  need(type(raw)is bytes and len(raw)==row["bytes"]and sha(raw)==row["sha256"],"local complete fixed reference input")
  local[name]=raw
 external={}
 for path,row in CONFIG["external"].items():
  raw=read(Path(path),row["sha256"])
  need(len(raw)==row["bytes"]and stat.S_IMODE(Path(path).lstat().st_mode)==row["mode"],"original physical reference bytes and mode")
  external[path]=raw
 return verify_captured(local,external,run_record_controls)
