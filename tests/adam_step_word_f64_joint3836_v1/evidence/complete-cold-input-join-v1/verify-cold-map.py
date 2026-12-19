"""Independently check every explicit cold-archive join record and all preserved current bytes."""
import base64,hashlib,json,stat,zlib
from pathlib import Path
ROOT=Path("/run/heptatorch-optimizer-joint3836-workbench-v1/f64step-joint")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(o):return(json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main():
 out=ROOT/"cold-join-actual";report=json.loads((out/"report.json").read_bytes())
 cs=sorted((out/"map-chunks").glob("*.base64"));compressed=b"";offset=0
 for f in cs:
  need(int(f.stem)==offset,"contiguous complete map chunk");t=f.read_bytes();need(t.endswith(b"\n")and b"\n"not in t[:-1],"strict chunk encoding");b=base64.b64decode(t[:-1],validate=True);compressed+=b;offset+=len(b)
 need(pin(compressed)==report["explicit_map_gzip"],"entire frozen map gzip");d=zlib.decompressobj(16+zlib.MAX_WBITS);raw=d.decompress(compressed)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==report["explicit_map"],"complete map CRC EOF whole SHA")
 mapping=json.loads(raw);Jraw=(ROOT/"math-restored-v1/restored/original/strict-v1/pure/admission-before.json").read_bytes();J=json.loads(Jraw)
 Sraw=(ROOT/"shared-cold/complete-index.json").read_bytes();S=json.loads(Sraw);Srows={r["path"]:r for r in S["files"]};need(len(Srows)==3387 and pin(Sraw)==mapping["shared_index"]==report["shared_index"],"whole shared fixed index")
 need(pin(Jraw)==mapping["actual_admission"]and mapping["shared_ref"]=="da34c2d5947c7a6f324b4199e180d60d058283ae","actual current complete admission")
 D=json.loads((ROOT/"shared-cold/map-draft.json").read_bytes());need(mapping["rules"]==D["rules"]and mapping["exact"]==D["exact"],"entire declared mapping rules")
 archived=out/"originals-restored-v1/restored";idx=json.loads((out/"current-originals-index.json").read_bytes());exceptions={r["path"]:r for r in idx["files"]};need(len(exceptions)==28,"all current preserved originals")
 counts={"shared_bytes_mode_equal":0,"preserved_current_difference":0,"preserved_consumer_original":0};seen=set();used=set()
 for row in mapping["rows"]:
  name=row["current_path"];need(name in J["inputs"]and name not in seen,"exact complete input population");seen.add(name);want=J["inputs"][name];need(row["current"]==want and row["physical_identities_inherited"]is False,"entire actual identity unchanged")
  targets=[r["shared_member_root"]+name[len(r["current_root"]):]for r in mapping["rules"]if name.startswith(r["current_root"])]
  if name in mapping["exact"]:targets.append(mapping["exact"][name])
  need(len(targets)<=1,"single declared mapping");target=targets[0]if targets else None;need(row["shared_member"]==target,"exact logical archive member")
  sr=Srows[target]if target else None;need(row["shared_original"]==sr,"entire original shared record preserved")
  same=bool(sr is not None and all(sr[k]==want[k]for k in("bytes","sha256","mode")));kind="shared_bytes_mode_equal"if same else "preserved_current_difference"if sr is not None else "preserved_consumer_original"
  need(row["whole_bytes_and_mode_equal"]is same and row["classification"]==kind,"exact join classification");counts[kind]+=1
  if not same:
   member=row["preserved_member"];need(member in exceptions and member not in used,"unique preserved current original");used.add(member);er=exceptions[member];need(er["original_path"]==name and er["physical"]==want["physical"]and all(er[k]==want[k]for k in("bytes","sha256","mode")),"whole current record")
   p=archived/member;b=p.read_bytes();need(pin(b)=={k:want[k]for k in("bytes","sha256")}and stat.S_IMODE(p.stat().st_mode)==want["mode"],"all actual restored current bytes and modes")
 need(seen==set(J["inputs"])and len(seen)==654 and used==set(exceptions)and counts==mapping["counts"]==report["counts"]=={"shared_bytes_mode_equal":626,"preserved_current_difference":27,"preserved_consumer_original":1},"entire exact join")
 need(report["all_original_input_identities_unchanged"]and not report["physical_identities_inherited"]and not report["native_executed"]and not report["Torch_executed"]and report["audit"]=={"process_attempts":0,"Torch_import_attempts":0},"actual pure custody report")
 (out/"complete-explicit-map.json").write_bytes(raw);(out/"complete-explicit-map.json.gz").write_bytes(compressed)
 result={"schema":"heptatorch.joint3836.independent-complete-cold-map-review.v1","status":"PASS_ALL654_EXPLICIT_RECORDS_AND_ALL28_CURRENT_ORIGINALS","counts":counts,"map":pin(raw),"map_gzip":pin(compressed),"original_admission":pin(Jraw),"shared_index":pin(Sraw),"shared_members_byte_compared_on_original_H":626,"shared_members_reexecuted_locally":False,"all_original_integer_physical_fields_preserved":True,"all28_actual_current_bytes_and_modes_verified":True,"native_executed":False,"Torch_executed":False,"physical_identities_inherited":False}
 (out/"independent-map-review.json").write_bytes(enc(result));print(json.dumps(result,sort_keys=True))
if __name__=="__main__":main()
