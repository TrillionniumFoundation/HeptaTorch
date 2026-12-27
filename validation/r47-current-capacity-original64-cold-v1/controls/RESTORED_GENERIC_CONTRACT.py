"""Re-execute the frozen generic and complex source predicates on restored bytes only."""
import hashlib,json,sys,types
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def module(read,e,p,name):
 b=read(e);need(pin(b)==p,"fixed original complete predicate module")
 m=types.ModuleType(name);m.__file__=e["path"];sys.modules[name]=m
 exec(compile(b,m.__file__,"exec"),m.__dict__);return m
def verify(read,q,I,groups,builder):
 need(q["schema"]=="r47.post-generic.restored-original-contract.v1","explicit restored contract")
 need(pin(read(q["original_generic_index"]))=={"bytes":39952,"sha256":"935d43b658dfb78ca8c16d54c66ad5eba5bbe069a1f562a914885eedfb3b2174"},"exact frozen generic index")
 need(I==json.loads(read(q["original_generic_index"])),"restored generic full index identity")
 B=module(read,q["original_source_binding"],{"bytes":16532,"sha256":"f07f28c670cae22db1a88fd34047e218e08007c9c95d6f093cfc4420e0199c42"},"_unmodified_original_six_stage_source_binding")
 raw=read(q["original_source_request"])
 need(pin(raw)=={"bytes":21888,"sha256":"07fef99b75b01a54227eb428ccfeee02731631df59ad214ee92de0b7ed183d5e"},"exact frozen original source request")
 original_request=json.loads(raw);maps=q["original_tool_read_rebindings"]
 need(set(maps)=={"compiler","linker"},"only two explicit original tool relocations")
 by_path={}
 for name,row in maps.items():
  need(row["from"]==original_request[name]and ident(row["from"])==ident(row["to"]),"same complete original tool identity")
  need(row["from"]["path"]!=row["to"]["path"]and row["from"]["path"]not in by_path,"one explicit different physical location")
  data=read(row["to"]);need(pin(data)==ident(row["from"]),"whole relocated original tool bytes")
  by_path[row["from"]["path"]]=(row["from"],data)
 def rebound(e):
  if e["path"]in by_path:
   original_entry,data=by_path[e["path"]]
   need(e==original_entry and pin(data)==ident(e),"only exact original requested tool identity");return data
  return read(e)
 original=B.source(rebound,original_request)
 need(original["index"]==I and original["groups"]==groups,"all restored generic82 and28 equal original checked bytes")
 m=builder;after=groups["source82"];A=I;runtime=after["tools/current_runtime/source/runtime.hepta"]
 product_raw=read(q["product_spec"])
 need(pin(product_raw)=={"bytes":500403,"sha256":"e1dc5fa8a5557b891d7d35c6bd8821102d0504dce7d044669860c4d11f5315fb"},"frozen complex17 product spec")
 product=json.loads(product_raw);definitions=m.parse_source(runtime)["definitions"]
 gm=module(read,q["generic_chain"]["module"],{"bytes":11273,"sha256":"e14d9c20d2e4526846c3cce13f45a61566a17608e3d50dc91732ef5081261a2a"},"_unmodified_original_generic_inverse")
 complex_parent_definitions,generic_fact=gm.verify(read,q["generic_chain"],A,after,m)
 for name,row in product["whole_replacements"].items():need(definitions[name]==row["whole_after"].encode(),"complete complex function "+name)
 for name,row in product["new_helpers"].items():need(definitions[name]==row["text"].encode(),"complete complex helper "+name)
 for name,edits in product["shared_call_edits"].items():
  body=definitions[name].decode()
  for change in edits:need(body.count(change["after"])==1 and change["before"]not in body,"exact shared predicate call "+name)
 for name,row in product["required_functions"].items():need(definitions[name]==row["body"].encode(),"required format function "+name)
 for name,row in product["required_parent_body_pins"].items():need(pin(definitions[name])==ident(row["pin"]),"required parent union "+name)
 moved=product["move_existing_function"];need(definitions[moved["name"]]==moved["whole_original_utf8"].encode(),"unchanged relocated pure predicate")
 fill=product["fill_increment"]
 need(sum(complex_parent_definitions[fill["target_function"]]==row["whole_after"].encode()for row in fill["variants"])==1,"frozen6+13 fill parent; final generic requires explicit whole inverse")
 frontend={"client14":{"bytes":188927,"sha256":"00b69d5e0d4f3d57537eff75857c7075bb783aa2de9906b3f33f8baa494f5618"},"canonical_client14":{"bytes":136789,"sha256":"f658ddd0cad06fc924f87d41f4ac8591a3abc9d150308c081c5e0d0620ae0e2c"}}
 for key,p in frontend.items():need(pin(groups[key]["heptatorch/_tensor.py"])==p,"complete unchanged original "+key+" frontend")
 return dict(schema="r47.post-generic.restored-original-contract-fact.v1",status="PASS_RESTORED_ORIGINAL_SOURCE_PREDICATES_ONLY",original_six_actual_source_stages=original["fact"],original_generic_inverse=generic_fact,complex_product_spec=q["product_spec"],all_frozen_complex_predicates_preserved=True,all82_and28_restored_bytes_checked=True,explicit_original_tool_read_rebindings=maps,original_request_bytes_unchanged=True,original_cold_or_native_result_inherited=False,new_cold=None,new_native=None,new318=None)
