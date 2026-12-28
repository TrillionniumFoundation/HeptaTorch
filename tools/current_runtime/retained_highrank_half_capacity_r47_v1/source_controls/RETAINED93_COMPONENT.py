"""Replay the frozen93 controls and bind their complete bodies to the combined source."""
import copy
NAMES=("retained_enable","normalization_cast_assign_r46_v1","normalization_cast_add_into_r46_v1")
PARENT={"bytes":38745,"sha256":"41fabec959d6eb9a622b35895c9927d1c51a04d32f29ca171c6b5a9e8bb17ee0"}
def prepare(U,M,runtime,units,fixed,T,V,Model):
 need,pin,ident,enc,parse=U.need,U.pin,U.ident,U.enc,U.parse
 S=parse(fixed["retained93/PATCH_SPEC.json"]);E=parse(fixed["retained93/SOURCE_EVIDENCE.json"])
 old=M.parse_source(runtime);owners={"tools/current_runtime/source/"+e["path"]:(e,b,u)for e,b,u in units}
 metadata=parse(fixed["retained93/PARENT_MODULE_METADATA.json"]);source_proof=parse(fixed["retained93/EXPECTED_SOURCE_PROOF.json"])
 need(ident(metadata["parent_source_index"])==PARENT and set(metadata["units"])==set(owners),"all64 original93 metadata")
 for owner,row in metadata["units"].items():need(pin(owners[owner][1])==ident(row["pin"]),"complete original93 unit metadata identity")
 need(pin(runtime)==ident(source_proof["runtime_before"]),"original93 complete aggregate preimage")
 need(ident(S["parent_source_index"])==ident(E["parent_source_index"])==PARENT,"retained93 exact41fa provenance")
 need(tuple(r["name"]for r in S["functions"])==NAMES,"exact93 function population")
 v=V.verify(S,E);m=Model.verify(S,E,fixed["retained93/FROZEN_INTERPRETER.py"])
 need(enc(v)==fixed["retained93/EXPECTED_INDEPENDENT_PROOF.json"]and enc(m)==fixed["retained93/EXPECTED_BOUNDED_MODEL.json"],"all original93 model and structural results reproduced")
 for n,e in E["donors"].items():
  need(old["definitions"][n]==e["whole"].encode()and pin(old["definitions"][n])==e["pin"],"retained93 complete actual original donor "+n)
  if "owner"in e:need(owners[e["owner"]][2]["definitions"][n]==old["definitions"][n],"retained93 exact donor ownership")
 for owner,e in E["owners"].items():
  actual=owners[owner][1]
  need(actual==e["whole_before"].encode()and pin(actual)==e["before"],"retained93 complete original owner")
  after=T.forward_owner(owner,actual.decode(),S).encode()
  need(pin(after)==S["owners"][owner]["after"]and T.inverse_owner(owner,after.decode(),S).encode()==actual,"unchanged original93 owner forward/inverse")
 rows=[]
 for r in S["functions"]:
  n=r["name"];a=r["whole_before"].encode();b=r["whole_after"].encode()
  need(old["definitions"][n]==a and owners[r["owner"]][2]["definitions"][n]==a,"retained93 actual complete function preimage")
  need(T.forward_function(n,a.decode(),S).encode()==b and T.inverse_function(n,b.decode(),S).encode()==a,"retained93 exact whole function inverse")
  rows.append(dict(name=n,owner=r["owner"],origin="retained93",before=dict(whole_utf8=a.decode(),**pin(a)),after=dict(whole_utf8=b.decode(),**pin(b)),edits=[dict(before_utf8=e["before"],after_utf8=e["after"])for e in r["exact_edits"]]))
 original93=runtime
 for row in rows:
  a=row["before"]["whole_utf8"].encode();b=row["after"]["whole_utf8"].encode()
  need(original93.count(a)==1,"unique whole original93 aggregate function");original93=original93.replace(a,b,1)
 need(pin(original93)==source_proof["runtime_after"],"recorded original93 aggregate endpoint reproduced")
 restored=original93
 for row in reversed(rows):
  a=row["after"]["whole_utf8"].encode();b=row["before"]["whole_utf8"].encode()
  need(restored.count(a)==1,"unique whole original93 aggregate inverse");restored=restored.replace(a,b,1)
 need(restored==runtime,"original93 complete aggregate inverse")
 need(len(S["owner_exact_edits"])==1,"one explicit retained93 ABI addition")
 e=S["owner_exact_edits"][0];name="complex_ad_add_into_r46_v1"
 h=M.HEADER.match(old["definitions"][name]);declaration=h[0][:h.start(5)]+b"external()\n"
 need(e["after"].encode()==declaration+e["before"].encode(),"original complete anchored93 import")
 imports={e["owner"]:dict(add=[dict(name=name,before_utf8=e["before"],after_utf8=e["after"])],remove=[],replace=[])}
 return rows,imports,dict(specification=S,evidence=E,independent=v,model=m)
def bind_final(U,M,final_runtime,all_rows,fixed,V,Model,context):
 need,pin,enc=U.need,U.pin,U.enc
 S,E=context["specification"],context["evidence"];parsed=M.parse_source(final_runtime)
 signatures={}
 for name,body in parsed["definitions"].items():
  n,sig=V.signature(body.decode().splitlines()[0]);need(n==name,"actual complete function header");signatures[n]=sig
 functions={}
 for r in S["functions"]:
  n=r["name"];actual=parsed["definitions"][n]
  need(actual==r["whole_after"].encode()and pin(actual)==r["after"],"retained93 actual final full body")
  functions[n]=V.check_function(actual.decode(),signatures)
 rows={r["name"]:r for r in all_rows};donors={};projected=copy.deepcopy(E)
 for n,e in E["donors"].items():
  actual=parsed["definitions"][n];original=e["whole"].encode()
  if actual==original:origin="unchanged_original41fa"
  else:
   need(n in rows and rows[n]["before"]["whole_utf8"].encode()==original and rows[n]["after"]["whole_utf8"].encode()==actual,"donor change has exact complete component relation")
   origin=rows[n]["origin"]
  projected["donors"][n]["whole"]=actual.decode();projected["donors"][n]["pin"]=pin(actual)
  donors[n]=dict(before=pin(original),after=pin(actual),origin=origin,whole_final_utf8=actual.decode(),execution_scope="The fixed model executes only its explicit recursive donor bodies; other calls retain the documented primitive contracts.")
 # Owners in the evidence remain the frozen original owner evidence. Only the
 # explicitly listed donor body projection is passed to the unchanged model.
 # The complete final64 owner ABI/DAG gate is independent of this bounded model.
 model=Model.verify(S,projected,fixed["retained93/FROZEN_INTERPRETER.py"])
 need(enc(model)==fixed["retained93/EXPECTED_BOUNDED_MODEL.json"],"actual final donor projection retains all original bounded93 results")
 return dict(status="PASS_RETAINED93_MODELS_AND_COMPLETE_FINAL_BODY_BINDINGS_ONLY",whole_runtime=pin(final_runtime),functions=functions,donors=donors,donor_projection=projected,original_independent_proof=context["independent"],final_bounded_model=model,complete_original_model_code_unchanged=True,full_actual_owner_model=False,native_qualification=None)
