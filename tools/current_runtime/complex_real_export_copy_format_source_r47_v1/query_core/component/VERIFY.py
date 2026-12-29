"""Read every recorded model/input byte and verify the two exact product increments."""
import base64,hashlib,json,pathlib,zlib
from APPLY import apply as client_apply
from HIA_APPLY import function_pair
from FROZEN_HIA_VM import parse
P=pathlib.Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(row):return {k:row[k] for k in ("bytes","sha256")}
def unpack(path,transport,compressed,decoded):
 raw=path.read_bytes();assert pin(raw)==ident(transport)
 assert raw.endswith(b"\n") and b"\n" not in raw[:-1] and b"\r" not in raw
 packed=base64.b64decode(raw[:-1],validate=True)
 if compressed is not None:assert pin(packed)==ident(compressed)
 z=zlib.decompressobj();whole=z.decompress(packed)+z.flush()
 assert z.eof and not z.unused_data and not z.unconsumed_tail and pin(whole)==ident(decoded)
 return json.loads(whole),len(whole)
def selected(record,count):
 assert not record["native_executed"]
 if count==148:
  assert record["schema"]=="r47.original3043.selected-whole-records.v1" and record["original_record_value_utf8_preserved"] and record["selection_only"] and not record["reference_executed"]
 elif count==160:
  assert record["schema"]=="r47.diagnostics160.exact-original-records.v1" and record["original_record_values_unchanged"] and not record["Torch_executed"]
 else:raise AssertionError("unknown original population")
 assert len(record["rows"])==len(record["selected_ids"])==count and len(set(record["selected_ids"]))==count
 rows={}
 for row in record["rows"]:
  cid=row["case_id"];assert cid not in rows
  for role in ("plan","reference","observed","differences"):
   assert pin(row[role]["whole_utf8"].encode())==ident(row[role])
  values={r:json.loads(row[r]["whole_utf8"]) for r in ("plan","reference","observed","differences")}
  assert values["plan"]["id"]==values["reference"]["case_id"]==values["observed"]["case_id"]==cid
  assert values["differences"]["case"]==values["plan"] and values["differences"]["expected"]==values["reference"] and values["differences"]["actual"]==values["observed"]
  rows[cid]=row
 assert sorted(rows)==record["selected_ids"];return rows
def main(root=None):
 root=P(root) if root else P(__file__).parent
 spec=json.loads((root/"PATCH_SPEC.json").read_bytes());hs=json.loads((root/"HIA_PATCH_SPEC.json").read_bytes())
 hr=json.loads((root/"actual/HIA_REPORT.json").read_bytes());cr=json.loads((root/"actual/CLIENT_REPORT.json").read_bytes())
 assert hr["status"]=="PASS_BOUNDED_GRADIENT_QUERY_DOMAIN_AND_OLD_ROUTES" and cr["status"]=="PASS_BOUNDED_CLIENT_DIAGNOSTICS_MODEL"
 old,new=function_pair(hs);oe,ob=parse(old.decode());ne,nb=parse(new.decode())
 assert oe==ne and ob.keys()==nb.keys() and [k for k in ob if ob[k]!=nb[k]]==["select"]
 h,hn=unpack(root/"actual/HIA_COMPLETE_MODEL.json.zlib.b64",hr["transport"],hr["compressed"],hr["model"])
 assert len(h["states"])==4640 and len(h["mutations"])==3 and h["external_callees_are_bounded_contracts"] and not h["Owner_execution_claimed"]
 admitted=stable=invalid=0
 for st,a,b,positive in h["states"]:
  d,r,g,q,bd,e,n,m=st;expected=n==11 and d in (9,10,11,12) and 4<r<=64 and not(g|q|bd|e)
  assert positive==expected
  if d not in (9,10,11,12) or n==0:assert a==b;stable+=1
  elif positive:assert b["value"]==0 and a["value"] in (401,402,403,404) and all(x[0] in ("rankn_previous_public_node","dptr","getw") for x in b["calls"]);admitted+=1
  else:assert a["value"]==b["value"] and [x for x in a["calls"] if x[0] not in ("dptr","getw")]==[x for x in b["calls"] if x[0] not in ("dptr","getw")];invalid+=1
 assert(admitted,stable,invalid)==(60,3520,1060)
 assert all(x["rejected"] and x["mutant"]!=x["required"] for x in h["mutations"])
 c,cn=unpack(root/"actual/CLIENT_MODEL_COMPLETE.json.zlib.b64",cr["transport"],cr["compressed"],cr["complete_model"])
 assert c["model_only"] and not c["native_executed"] and not c["Torch_executed"]
 checks={}
 for client in c["clients"]:
  role=client["role"];before=(root/"original"/role/"_tensor.py").read_bytes();after=(root/"candidate"/role/"_tensor.py").read_bytes()
  assert client_apply(before,role,spec)==after
  assert len(client["fixed"])==480 and client["counts"]["changed_error_fields_since_b85abd37"]==216
  assert all(x["candidate"]==x["expected"] for x in client["fixed"])
  assert len(client["unchanged_paths"])==88 and len(client["negative_requires_leaf"])==24 and len(client["additional_status5_negatives"])==24
  assert len(client["malformed_metadata"])==7 and len(client["mutations"])==6 and all(x["rejected"] and x["result"]!=x["required"] for x in client["mutations"])
  for bad_role,bad_source in ((role,after),(role,before+b"\n"),("unknown",before)):
   try:client_apply(bad_source,bad_role,spec)
   except ValueError:pass
   else:raise AssertionError("invalid application accepted")
  checks[role]=dict(original_cases=160,backward_calls=480,new_error_fields_since_b85=216,whole_module_inverse=True,apply_negative_controls=3)
 assert set(checks)=={"canonical_client14","client14"}
 r148=json.loads((root/"inputs/integer148/REPORT.json").read_bytes())
 original148,n148=unpack(root/"inputs/integer148/SELECTED_ORIGINAL_RECORDS.json.zlib.b64",r148["transport"],r148["compressed"],r148["records"])
 rows148=selected(original148,148)
 r160=json.loads((root/"inputs/diagnostics160/REPORT.json").read_bytes())
 original160,n160=unpack(root/"inputs/diagnostics160/SELECTED_ORIGINAL_RECORDS.json.zlib.b64",r160["SELECTED_ORIGINAL_RECORDS.json"]["transport"],r160["SELECTED_ORIGINAL_RECORDS.json"]["compressed"],r160["records"])
 rows160=selected(original160,160)
 common=set(rows148)&set(rows160);assert len(common)==132
 assert all(rows148[i]==rows160[i] for i in common)
 fr=json.loads((root/"inputs/integer148/FIELD_REPORT.json").read_bytes())
 fields,nf=unpack(root/"inputs/integer148/COMPLETE_FIELDS.json.zlib.b64",fr["transport"],None,fr["complete_fields"])
 diag,nd=unpack(root/"inputs/diagnostics160/ORIGINAL_1428_FIELDS.json.zlib.b64",r160["ORIGINAL_1428_FIELDS.json"]["transport"],r160["ORIGINAL_1428_FIELDS.json"]["compressed"],r160["fields"])
 assert fr["count"]==148 and fr["field_count"]==1980 and fr["all_error_diagnostics_only"] is False
 assert len(diag["cases"])==160 and diag["field_count"]==1428
 result=dict(status="PASS_COMPLETE_INTEGER148_AND_DIAGNOSTICS160_COMPONENT_RECORDS",clients=checks,hypothetical_getter_states=4640,full_model_bytes=hn+cn,full_original_input_bytes=n148+n160+nf+nd,source_gate_pending=True,Owner_execution_pending=True,compiler_executed=False,native_executed=False,Torch_executed=False)
 print(json.dumps(result,sort_keys=True));return result
if __name__=="__main__":main()
