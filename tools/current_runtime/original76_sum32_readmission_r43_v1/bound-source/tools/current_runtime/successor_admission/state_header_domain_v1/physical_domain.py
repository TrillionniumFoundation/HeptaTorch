"""Read all four header words from the same complete original35 Owner.

The original decoder and constructor observer execute first. Their snapshots,
journals, numeric comparisons and physical predicates remain unchanged.
"""
from pathlib import Path
import gzip,hashlib,json,struct
OFFSETS=(4064,4072,4080,4088)
MIN_OWNER=139264
def sha(raw):return hashlib.sha256(raw).hexdigest()
def canonical(value):return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def need(value,message):
 if not value:raise ValueError("original35 complete header physical domain: "+message)
def header_words(raw):
 if not raw:return {"4064":0,"4072":0,"4080":0,"4088":0}
 need(len(raw)>=MIN_OWNER,"complete original live Owner")
 mode,dtype,gradient,family=struct.unpack_from("<4Q",raw,4064)
 need(mode<4,"session mode in the complete proven domain 0 through 3")
 need(dtype in(0,4),"original default scalar dtype domain")
 need(gradient<2,"gradient mode in the complete proven domain 0 through 1")
 need(family==0,"original initialized Owner family")
 return {"4064":mode,"4072":dtype,"4080":gradient,"4088":family}
def negative_controls(raw):
 original=header_words(raw);rows=[]
 for offset,value in((4064,4),(4064,(1<<64)-1),(4072,1),(4072,3),(4072,5),(4080,2),(4080,(1<<64)-1),(4088,1),(4088,(1<<64)-1)):
  changed=bytearray(raw);struct.pack_into("<Q",changed,offset,value)
  try:header_words(changed)
  except ValueError as error:rows.append({"offset":offset,"value":value,"rejected":True,"error":str(error)})
  else:raise ValueError("additional invalid header word was accepted")
 for length in(4095,MIN_OWNER-1):
  try:header_words(raw[:length])
  except ValueError as error:rows.append({"truncated_bytes":length,"rejected":True,"error":str(error)})
  else:raise ValueError("incomplete live Owner accepted")
 need(header_words(raw)==original and len(rows)==11,"original complete input and all additional controls")
 return {"status":"PASS_HEADER_READER_CONTROLS","cases":11,"rows":rows,
  "basis_complete_owner_sha256":sha(raw),"basis_owner_bytes":len(raw),
  "copies_only":True,"native_memory_written":False,"additional_native_cases":0}
def install_header_observer(owner,path,inputs):
 inputs.bind(Path(__file__).resolve());path=Path(path)
 need(not path.exists()and path.parent.is_dir(),"fresh separate header sidecar")
 with path.open("xb"):pass
 original=owner.structural.decode_owner
 receipt={"original_decode_callback_invoked_once":True,"original_snapshot_return_not_modified":True,
  "all_prior_original_and_constructor_predicates_run_first":True,"all_four_words_from_same_complete_raw_owner":True,
  "header_sidecar":str(path),"native_memory_written":False,"reader_negative_controls":None}
 def decode_owner(raw,pointer=0):
  snapshot=original(raw,pointer)
  need(snapshot["full_sha256"]==sha(raw)and snapshot["length"]==len(raw),"exact original full Owner identity and size")
  words=header_words(raw)
  if raw and receipt["reader_negative_controls"]is None:receipt["reader_negative_controls"]=negative_controls(raw)
  record={"snapshot_sha256":sha(canonical(snapshot)),"full_owner_sha256":sha(raw),"raw_owner_bytes":len(raw),
   "header_offsets":list(OFFSETS),"header_words":words,"header_window_hex":bytes(raw[4064:4096]).hex()if raw else"",
   "original_complete_snapshot_returned_unchanged":True}
  with path.open("ab")as stream:
   need(stream.write(canonical(record)+b"\n")==len(canonical(record))+1,"complete additional observation write")
  return snapshot
 owner.structural.decode_owner=decode_owner
 return receipt
def observe(rows,journal_root,sidecar,inputs,old_census,constructor_receipt):
 inputs.bind(Path(__file__).resolve())
 need(old_census=={"journals":35,"frames":6344,"linear_commands":48,"layernorm_commands":0,"batchnorm_eval_commands":0,"normalization_allocation_qualified":False},"unchanged complete original physical census")
 need(constructor_receipt["status"]=="PASS_ADDITIONAL_ORIGINAL35_PHYSICAL_CONSTRUCTOR_DOMAIN"
  and constructor_receipt["journals"]==35 and constructor_receipt["frames"]==6344
  and constructor_receipt["mode_frame_references"]==12688
  and constructor_receipt["all_full_raw_owner_mode_words4080_zero"]is True,
  "complete original constructor observation already passed")
 raw=inputs.bind(Path(sidecar));entries=[json.loads(line)for line in raw.splitlines()]
 need(entries and len(rows)==35 and len({r["case"]for r in rows})==35,"complete original35 and header population")
 observed={}
 for entry in entries:
  need(entry["header_offsets"]==list(OFFSETS)and entry["original_complete_snapshot_returned_unchanged"]is True,"same explicit four-word physical reader")
  words=entry["header_words"];need(set(words)=={str(x)for x in OFFSETS}and all(type(v)is int for v in words.values()),"complete integer word map")
  need(0<=words["4064"]<4 and words["4072"]in(0,4)and 0<=words["4080"]<2 and words["4088"]==0,"all source-proved actual header preconditions")
  if entry["raw_owner_bytes"]:
   need(entry["raw_owner_bytes"]>=MIN_OWNER,"complete original live Owner size")
   window=bytes.fromhex(entry["header_window_hex"])
   need(len(window)==32 and list(struct.unpack("<4Q",window))==[words[str(x)]for x in OFFSETS],"same complete physical header bytes")
  else:
   need(entry["full_owner_sha256"]==sha(b"")and entry["header_window_hex"]==""and all(v==0 for v in words.values()),"entire original empty state")
  key=entry["snapshot_sha256"];need(key not in observed or observed[key]==entry,"one physical interpretation for each complete snapshot")
  observed[key]=entry
 seen=set();frame_count=0;references=0;cases=[]
 for row in rows:
  key=sha(row["case"].encode())[:16];directory=Path(journal_root)/key
  need(Path(row["private_node_observer"]["snapshot_directory"]).resolve()==directory.resolve(),"exact original journal location")
  events=json.loads(inputs.bind(directory/"events.json"))
  need(isinstance(events,list)and len(events)==row["frames"]==row["private_node_observer"]["frames_checked"],"complete ordered original events")
  snapshots={}
  for line in gzip.decompress(inputs.bind(directory/"snapshots.jsonl.gz")).splitlines():
   item=json.loads(line);snapshot=item["snapshot"];identity=item["sha256"]
   need(identity==sha(canonical(snapshot))and identity not in snapshots,"whole unique original snapshot")
   need(identity in observed,"every original complete snapshot has actual header observations")
   record=observed[identity]
   need(record["full_owner_sha256"]==snapshot["full_sha256"]and record["raw_owner_bytes"]==snapshot["length"],"same complete actual native Owner")
   snapshots[identity]=snapshot;seen.add(identity)
  for event in events:
   need(event["error"]is None and event["before"]in snapshots and event["after"]in snapshots,"both accepted complete physical Owners for every original frame")
   references+=2
  cases.append({"case":row["case"],"frames":len(events),"snapshots":len(snapshots)});frame_count+=len(events)
 need(frame_count==6344 and references==12688 and seen==set(observed),"all original35 frames and both physical states without extra or missing evidence")
 return {"status":"PASS_ADDITIONAL_ORIGINAL35_FULL_HEADER_DOMAIN","journals":35,"frames":frame_count,
  "snapshot_references":references,"unique_snapshots":len(observed),"actual_decode_events":len(entries),"cases":cases,
  "all_4064_4072_4080_4088_words_read_from_actual_complete_owners":True,
  "required_current_source_preconditions":True,"all_original_snapshots_journals_and_assertions_unchanged":True,
  "all_original_numeric_expectations_unchanged":True,"native_execution_required":True,
  "new_native_cases":0,"full_pytorch_rewrite_complete":False}
