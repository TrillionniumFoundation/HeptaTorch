"""Verify the complete current client result against the prior original population."""
import ast,copy,hashlib,json
ROLES=("canonical_client14","client14")
CHANGED=frozenset(("heptatorch/_rankn.py","heptatorch/_tensor.py","heptatorch/nn.py","heptatorch/optim.py"))
SOURCE_RELATION={"bytes":1211496,"sha256":"4353dea2f611cd4e5982fb15e7d51219913bc8945fd1b368167e4783d02fe2d9"}
PRIOR_RESULT={"bytes":14845600,"sha256":"99edce9a95781a382e4bd72fac2c22015212d4c8e6ecb67a81d821d47241698a"}
PRIOR_SPEC={"bytes":35645,"sha256":"5f459dbc23cde1045325f57db4af9ed4780c673d85b466f1ac1d0d0df642ee9e"}
CURRENT_SPEC={"bytes":35720,"sha256":"6a715b6e711187e0c6d930494be909c527713d375643323ccad6a62080093c6c"}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def span(raw,helper):
 t=ast.parse(raw)
 nodes=[n for n in t.body if isinstance(n,ast.FunctionDef)and n.name=="_physical_backward_metadata"]if helper else[n for c in t.body if isinstance(c,ast.ClassDef)and c.name=="Tensor"for n in c.body if isinstance(n,ast.FunctionDef)and n.name=="backward"]
 need(len(nodes)==1,"unique complete client method")
 n=nodes[0];return b"".join(raw.splitlines(keepends=True)[n.lineno-1:n.end_lineno])
def support_fragment(text,role,groups):
 marker='\n      "role": "'+role+'",\n      "support_inputs": '
 need(text.count(marker)==1,"one complete structural support marker")
 start=text.index(marker)+len(marker)
 value,end=json.JSONDecoder().raw_decode(text,start)
 need(type(value)is dict and set(value)==set(groups[role])and len(value)==14,"all14 complete support records")
 for name,body in groups[role].items():
  need(type(body)is bytes and value[name]==pin(body),"support record equals complete actual member "+role+"/"+name)
 fragment=text[start:end]
 canonical=json.dumps(value,sort_keys=True,indent=2,allow_nan=False).replace("\n","\n      ")
 need(fragment==canonical,"exact original canonical support encoding")
 return dict(start=start,end=end,whole_utf8=fragment,identity=pin(fragment.encode()),members=value)
def verify(fresh_raw,expected_current_raw,prior_raw,prior_groups,current_groups,prior_spec_raw,current_spec_raw,source_relation_raw):
 need(all(type(x)is bytes for x in(fresh_raw,expected_current_raw,prior_raw,prior_spec_raw,current_spec_raw,source_relation_raw)),"complete byte inputs")
 need(fresh_raw==expected_current_raw,"fresh current result equals complete actual diagnostic")
 need(pin(prior_raw)==PRIOR_RESULT,"whole historical original population result")
 need(pin(prior_spec_raw)==PRIOR_SPEC and pin(current_spec_raw)==CURRENT_SPEC,"both complete actual method specifications")
 need(pin(source_relation_raw)==SOURCE_RELATION,"whole current28 source relation")
 need(type(prior_groups)is dict and type(current_groups)is dict and set(prior_groups)==set(current_groups)==set(ROLES),"exact two complete client groups")
 relation=json.loads(source_relation_raw);old_spec=json.loads(prior_spec_raw);new_spec=json.loads(current_spec_raw)
 need(relation["schema"]=="r54.c8fd.complete-current28-client-source-byte-relation.v1"and relation["all28_complete_forward_inverse"]is True,"current complete source relation schema")
 changed={(r["group"],r["name"]):r for r in relation["changed"]}
 unchanged={(r["group"],r["name"]):r for r in relation["unchanged"]}
 need(len(changed)==8 and len(unchanged)==20 and not(set(changed)&set(unchanged)),"all8 changed and20 unchanged complete members")
 need(set(changed)=={(g,n)for g in ROLES for n in CHANGED},"exact eight declared current source changes")
 methods=[];member_rows=[]
 for role in ROLES:
  before_group=prior_groups[role];after_group=current_groups[role]
  need(type(before_group)is dict and type(after_group)is dict and len(before_group)==len(after_group)==14 and set(before_group)==set(after_group),"all14 prior and current support members")
  need({n for g,n in set(changed)|set(unchanged)if g==role}==set(before_group),"all complete relation members exactly enumerated")
  for name in sorted(before_group):
   before=before_group[name];after=after_group[name]
   need(type(before)is bytes and type(after)is bytes,"complete support bytes")
   if(role,name)in changed:
    row=changed[(role,name)];a=row["before"]["text"].encode();b=row["after"]["text"].encode()
    need(before==a and after==b and pin(a)==ident(row["before"])and pin(b)==ident(row["after"])and a!=b,"both complete changed source bodies")
   else:
    row=unchanged[(role,name)]
    need(before==after and pin(before)==row["identity"],"complete unchanged support body")
   member_rows.append(dict(role=role,name=name,before=pin(before),after=pin(after),changed=(role,name)in changed))
  for name,helper in(("backward",False),("physical_backward_metadata",True)):
   pair_old=old_spec["clients"][role][name];pair_new=new_spec["clients"][role][name]
   need(pair_old==pair_new,"complete original method before and after unchanged")
   for phase in("before","after"):need(pin(pair_new[phase]["whole_utf8"].encode())==ident(pair_new[phase]),"method full identity")
   need(span(before_group["heptatorch/_tensor.py"],helper)==span(after_group["heptatorch/_tensor.py"],helper)==pair_new["after"]["whole_utf8"].encode(),"actual complete model method is the unchanged method")
   methods.append(dict(role=role,name=name,before=pair_new["before"],after=pair_new["after"]))
  for variant,body,spec in(("prior",before_group["heptatorch/_tensor.py"],old_spec),("current",after_group["heptatorch/_tensor.py"],new_spec)):
   baseline=body
   for name in("backward","physical_backward_metadata"):
    pair=spec["clients"][role][name];a=pair["after"]["whole_utf8"].encode();b=pair["before"]["whole_utf8"].encode()
    need(baseline.count(a)==1,"one complete baseline method inverse")
    baseline=baseline.replace(a,b,1)
   part=spec["clients"][role]
   need(pin(baseline)==part["whole_parent_file_identity"]==ident(part["source_file"]),"complete original baseline file reconstructed")
   replay=baseline
   for name in("backward","physical_backward_metadata"):
    pair=part[name];a=pair["before"]["whole_utf8"].encode();b=pair["after"]["whole_utf8"].encode()
    need(replay.count(a)==1,"one complete baseline method replay");replay=replay.replace(a,b,1)
   need(replay==body,"complete physical file forward and inverse")
 current_text=fresh_raw.decode("utf-8");prior_text=prior_raw.decode("utf-8")
 pairs=[]
 for role in ROLES:
  old=support_fragment(prior_text,role,prior_groups);new=support_fragment(current_text,role,current_groups)
  pairs.append(dict(role=role,before=old,after=new))
 need(len(pairs)==2,"exact two support blocks")
 normalized=current_text
 for row in sorted(pairs,key=lambda r:r["after"]["start"],reverse=True):
  r=row["after"];need(normalized[r["start"]:r["end"]]==r["whole_utf8"],"whole current block preimage")
  normalized=normalized[:r["start"]]+row["before"]["whole_utf8"]+normalized[r["end"]:]
 normalized_raw=normalized.encode()
 need(normalized_raw==prior_raw,"every non-support byte and complete prior result identical")
 replay=prior_text
 for row in sorted(pairs,key=lambda r:r["before"]["start"],reverse=True):
  r=row["before"];need(replay[r["start"]:r["end"]]==r["whole_utf8"],"whole prior block preimage")
  replay=replay[:r["start"]]+row["after"]["whole_utf8"]+replay[r["end"]:]
 need(replay.encode()==fresh_raw,"complete current result forward and inverse")
 proof=dict(schema="r54.c8fd.complete-current-to-prior-client-result-relation.v1",
  current_result=pin(fresh_raw),prior_result=pin(prior_raw),full_source_relation=dict(pin(source_relation_raw),whole_utf8=source_relation_raw.decode()),
  complete_source_members=member_rows,complete_method_relations=methods,complete_support_block_inverse=pairs,
  prior_spec=pin(prior_spec_raw),current_spec=pin(current_spec_raw),all8_changed_complete_sources_bound=True,all20_unchanged_complete_sources_equal=True,
  every_other_original_model_byte_identical=True,non_support_bytes_compared=len(fresh_raw)-sum(r["after"]["identity"]["bytes"]for r in pairs),
  all_original_observations_errors_warnings_versions_leases_traces_mutations_preserved=True,
  all_original_warning_inspection_prefixes_preserved=True,whole_forward_inverse=True,full_SOURCE_admission=None)
 return normalized_raw,proof
