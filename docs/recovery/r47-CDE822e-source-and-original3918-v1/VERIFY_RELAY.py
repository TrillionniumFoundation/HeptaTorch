"""Verify this recovery relay without claiming unavailable native artifacts."""
import hashlib,json,pathlib,sys
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 root=pathlib.Path(__file__).absolute().parent
 index=json.loads((root/"FILES.json").read_bytes())
 assert {p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(index["files"])|{"FILES.json"}
 for name,e in index["files"].items():
  p=root/name;assert not p.is_symlink();b=p.read_bytes();assert pin(b)=={k:e[k]for k in("bytes","sha256")}
  assert hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==e["git_blob"]
 api_index=json.loads((root/"ACTUAL31_API_INDEX.json").read_bytes());raw=b"".join((root/p["member"]).read_bytes()for p in api_index["parts"])
 assert pin(raw)=={k:api_index[k]for k in("bytes","sha256")}
 records=json.loads(raw);statuses=json.loads((root/"ACTUAL31_LAST_STATUSES.json").read_bytes());assert set(records)==set(statuses)and len(records)==31
 for name,record in records.items():
  status=json.loads(record["status_json_utf8"]);assert status==statuses[name]
  assert status["exit_code"]==0 and status["output_complete"]and status["output_durable"]and status["terminal_publication_confirmed"]and not status["timed_out"]and not status["cancelled"]
  streams={"stdout":b"","stderr":b""};last=None
  for raw_page in record["read_json_utf8"]:
   page=json.loads(raw_page);assert page["job_id"]==status["job_id"]
   for key in streams:
    x=page[key];b=bytes.fromhex(x["bytes_hex"]);assert x["text"].encode()==b and x["offset"]==len(streams[key])and x["next_offset"]==len(streams[key])+len(b);streams[key]+=b
   last=page
  assert last is not None and all(last[k]["eof"]for k in streams)and streams["stderr"]==b""
  assert all(status["log_bytes"][k]==dict(seen=len(streams[k]),stored=len(streams[k]))for k in streams)
 source=json.loads((root/"SOURCE82_ENDPOINTS_AND_INVERSE.json").read_bytes());assert len(source["source_before82"])==len(source["source_after82"])==82
 assert {k for k in source["source_before82"]if source["source_before82"][k]!=source["source_after82"][k]}==set(source["changed_source_files"])
 for side in("canonical","matching"):assert source[side+"_before14"]==source[side+"_after14"]and len(source[side+"_before14"])==14
 pending=json.loads((root/"PENDING_AND_MISSING.json").read_bytes());assert pending["whole3918_qualification"]is None and pending["collector"]["terminal_readback"]=="pending_H_tunnel_unavailable"
 assert pending["original3043"]["whole_owner_wire_readback_complete"]is False and pending["original3043"]["missing_raw_artifacts"]==24
 print(json.dumps(dict(status="PASS_RECOVERY_RELAY_BYTES_AND_RECORDED31_API_ONLY",actual31_api_complete=True,source82_endpoint_pins=True,whole3918_qualification=None,raw3043_missing=24,native_executed=False,compiler_executed=False),sort_keys=True))
if __name__=="__main__":main()
