"""Validate the complete frozen six-index source history after relocation.
Only physical locators may vary. Every source/client payload and all non-locator
metadata remain bound to the original fixed indexes; no native claim is made.
"""
import hashlib,json,pathlib
GROUPS=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
TOP={"bytes":38749,"sha256":"0fd887340b4783b9b41c4f40eaf902f7184900f8ff682b592e8878e085253770"}
EXPECTED_LEVELS=6
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def parse(raw):
 def unique(rows):
  out={}
  for k,v in rows:need(k not in out,"duplicate source-history key");out[k]=v
  return out
 return json.loads(raw,object_pairs_hook=unique)
def absolute(value):
 p=pathlib.Path(value)
 need(isinstance(value,str)and p.is_absolute()and str(p)==value and ".."not in p.parts,"normalized absolute source-history locator")
 need(not any(q.is_symlink()for q in(p,*p.parents)),"source-history symbolic locator")
 return p
def within(path,root):
 p=absolute(path);need(p!=root and root in p.parents,"source-history locator outside declared history");return p
def relative(name):
 p=pathlib.PurePosixPath(name);need(isinstance(name,str)and str(p)==name and not p.is_absolute()and ".."not in p.parts and "\\"not in name,"normalized source-history member");return p
def verify(top_raw,top_path,expected_raws,history_root,read):
 root=absolute(str(history_root));need(root.is_dir()and root!=pathlib.Path("/")and len(root.parts)>=3,"explicit existing source-history root")
 need(len(expected_raws)==EXPECTED_LEVELS and pin(expected_raws[0])==TOP,"complete fixed six-level source history")
 need(len({pin(b)["sha256"]for b in expected_raws})==EXPECTED_LEVELS,"distinct fixed source-history indexes")
 expected=[parse(b)for b in expected_raws];actual_raw=top_raw;path=within(str(top_path),root)
 all_reads={};levels=[];locators=[];actual_hashes=set()
 def bound(p,e):
  p=within(str(p),root);raw=read(p,e);need(pin(raw)==ident(e),"complete source-history physical identity")
  row=dict(path=str(p),**pin(raw));need(str(p)not in all_reads or all_reads[str(p)]==row,"stable repeated source-history payload")
  all_reads[str(p)]=row;return raw
 need(bound(path,pin(top_raw))==top_raw,"complete supplied top index")
 for depth,(before,before_raw)in enumerate(zip(expected,expected_raws)):
  after=parse(actual_raw);need(set(after)==set(before),"complete source-history index fields")
  now=pin(actual_raw);need(now["sha256"]not in actual_hashes,"acyclic actual source history");actual_hashes.add(now["sha256"])
  excluded={g for g,_,_ in GROUPS}|{"parent_index","frozen_parent_index"}
  for key in before:
   if key not in excluded:need(after[key]==before[key],"unchanged source-history semantic field "+key)
  groups={};assembly_roots=set()
  for group,directory,count in GROUPS:
   need(isinstance(after[group],dict)and set(after[group])==set(before[group])and len(after[group])==count,"complete source-history110 members")
   physical_root=None;group_rows={}
   for name,e in before[group].items():
    relative(name);x=after[group][name]
    need(set(x)==set(e)=={"path","bytes","sha256"}and ident(x)==ident(e),"fixed complete source-history member metadata")
    p=within(x["path"],root);suffix=pathlib.Path(directory)/pathlib.Path(name)
    need(p.parts[-len(suffix.parts):]==suffix.parts,"exact relocated source-history member suffix")
    parent=p
    for _ in suffix.parts:parent=parent.parent
    need(parent!=root and root in parent.parents,"explicit source-history assembly")
    if physical_root is None:physical_root=parent
    need(parent==physical_root,"one physical source-history group root")
    raw=bound(p,e);group_rows[name]=pin(raw)
    locators.append(dict(level=depth,field=group+"/"+name+"/path",before=e["path"],after=x["path"],**pin(raw)))
   need(physical_root is not None,"nonempty complete source-history group")
   assembly_roots.add(str(physical_root));group_dir=physical_root/directory
   need({p.relative_to(group_dir).as_posix()for p in group_dir.rglob("*")if p.is_file()}==set(before[group]),"exact physical source-history group membership")
   groups[group]=group_rows
  need(len(assembly_roots)==1,"one complete source-history assembly")
  frozen=None
  if "frozen_parent_index"in before:
   a,b=before["frozen_parent_index"],after["frozen_parent_index"]
   need(before["schema"]=="r47.leaf.capacity.static-source-index.v1"and set(a)==set(b)=={"path","bytes","sha256"}and ident(a)==ident(b),"exact frozen predecessor identity")
   need(depth+1<len(expected_raws)and ident(a)==pin(expected_raws[depth+1]),"frozen predecessor is the complete next fixed index")
   absolute(b["path"]);frozen=dict(before=a,after=b,identity_unchanged=True,locator_only=True,bytes_bound_to_fixed_next_index=True)
  level=dict(level=depth,expected=pin(before_raw),actual=dict(path=str(path),**now),schema=before["schema"],groups=groups,frozen_parent_projection=frozen,all_semantic_fields_unchanged=True)
  levels.append(level)
  if depth+1==EXPECTED_LEVELS:
   need("parent_index"not in before and"parent_index"not in after,"exact terminal source-history index")
  else:
   need("parent_index"in before and"parent_index"in after,"complete source-history predecessor edge")
   a,b=before["parent_index"],after["parent_index"]
   need(set(a)==set(b)=={"path","bytes","sha256"}and ident(a)==pin(expected_raws[depth+1]),"fixed complete expected predecessor edge")
   need(type(b["bytes"])is int and 0<b["bytes"]<=65536 and isinstance(b["sha256"],str)and len(b["sha256"])==64 and all(c in"0123456789abcdef"for c in b["sha256"]),"bounded actual predecessor identity")
   next_path=within(b["path"],root);next_raw=bound(next_path,b)
   level["parent_edge"]=dict(expected=a,actual=b,complete_actual_predecessor_read=True)
   path,actual_raw=next_path,next_raw
 need(len(levels)==EXPECTED_LEVELS and len(locators)==EXPECTED_LEVELS*110,"all six indexes and660 file identities")
 for p,e in all_reads.items():need(pin(read(pathlib.Path(p),e))==ident(e),"whole source history unchanged after traversal")
 return dict(schema="r47.ci18.complete-parent-chain-projection.v1",status="PASS_COMPLETE_SIX_INDEX_CONTENT_AND_PROVENANCE_RELOCATION",original_top_index=TOP,supplied_top_index=dict(path=str(top_path),**pin(top_raw)),history_root=str(root),complete_index_count=6,complete_file_occurrences=660,levels=levels,physical_locator_projection=locators,all_actual_inputs=[all_reads[p]for p in sorted(all_reads)],only_recorded_locators_and_recomputed_parent_index_identities_differ=True,all_source_client_bytes_and_semantic_fields_identical=True,all_inputs_unchanged=True,compiler_executed=False,native_executed=False,historical_native_qualification_transferred=False)
