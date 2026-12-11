#!/usr/bin/env python3
"""Compose frozen HIA bodies into an independent draft; check complete inverses and global SSA."""
import ast,hashlib,importlib.util,json,re,stat,sys,time,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
CONFIG=B/"continuation-inputs/common1217-composition-inputs-v1.json"
CONFIG_SHA="014629e3103dcc65b568d23d05dacd1415a030f3784b9a65fe21524c7f6f51b5"
OUT=B/"common1217-composition-draft-v1"
ENVELOPE=b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
WATCHED={}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,message):
 if not ok:raise ValueError("Common1217 composition: "+message)
def read(path,pin=None):
 path=Path(path);a=path.lstat()
 need(path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"canonical full input "+str(path))
 raw=path.read_bytes();z=path.lstat();key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(key(a)==key(z) and len(raw)==a.st_size and (pin is None or sha(raw)==pin),"stable complete input "+str(path))
 need(path not in WATCHED or WATCHED[path]==raw,"same complete repeated input");WATCHED[path]=raw;return raw
def save(path,value):
 with path.open("x") as f:json.dump(value,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def once(raw,before,after):
 need(before and before!=after and raw.count(before)==1,"one complete exact source replacement")
 return raw.replace(before,after,1)
def rename(raw,before,after):return once(raw,("fn "+before+"(").encode(),("fn "+after+"(").encode())
def module(path,pin,name):
 raw=read(path,pin);spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def body_map(raw):
 starts=list(re.finditer(rb"(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)[(]",raw))
 need(starts and raw[:starts[0].start()]==ENVELOPE,"complete original envelope")
 rows={}
 for i,m in enumerate(starts):
  name=m[1].decode();body=raw[m.start():starts[i+1].start() if i+1<len(starts) else len(raw)]
  need(name not in rows and body.endswith(b"end\n"),"unique complete function "+name);rows[name]=body
 need(ENVELOPE+b"".join(rows.values())==raw,"all source bytes represented");return rows
def component(row,parent):
 raw=read(row["source"],row["sha256"]);old=body_map(parent);actual=body_map(raw)
 need(set(old)<=set(actual) and len(actual)==row["functions"],"complete independent component population")
 added=set(actual)-set(old);changed={n for n in old if actual[n]!=old[n]}
 need(changed==set(row["changed"]) and len(added)==row["added_count"],"exact independent component change domain")
 aliases={}
 for name in sorted(changed):
  matches=[alias for alias in sorted(added) if rename(old[name],name,alias)==actual[alias]]
  need(len(matches)<=1,"unique complete original dispatcher alias")
  if matches:aliases[name]=matches[0]
 need(len(aliases)==row["alias_count"] and len(set(aliases.values()))==len(aliases),"entire declared original alias population")
 prefix=ENVELOPE+b"".join(actual[aliases.get(name,name)] for name in old)
 need(raw.startswith(prefix),"complete component original ordering before its native suffix")
 suffix=raw[len(prefix):]
 suffix_names=list(body_map(ENVELOPE+suffix)) if suffix else []
 need(len(suffix_names)==len(added) and set(suffix_names)==(changed&aliases.keys())|(added-set(aliases.values())),"every complete native suffix definition")
 rebuilt=parent;pairs=[]
 for name in old:
  if name not in changed:continue
  after=actual[aliases.get(name,name)];rebuilt=once(rebuilt,old[name],after);pairs.append((old[name],after))
 rebuilt+=suffix
 need(rebuilt==raw,"whole independent original component reconstruction")
 inverse=raw[:-len(suffix)] if suffix else raw
 for before,after in reversed(pairs):inverse=once(inverse,after,before)
 need(inverse==parent,"whole independent component parent byte inverse")
 return dict(row=row,raw=raw,old=old,actual=actual,changed=changed,added=added,aliases=aliases,suffix=suffix,suffix_names=suffix_names)
def rsqrt_hooks(row):
 raw=read(row["project"],row["project_sha256"]);tree=ast.parse(raw)
 nodes=[x for x in tree.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="HOOKS" for t in x.targets)]
 need(len(nodes)==1,"one frozen Rsqrt complete hook declaration")
 hooks=ast.literal_eval(nodes[0].value)
 need(len(hooks)==3 and {x[0] for x in hooks}=={"record_body","gradient_direct","scalar_previous_incoming_mark_preserve_targets"},"all three original hook roles")
 return {name:(before,after) for name,before,after in hooks}
def combined_hook(name,current,hooks):
 before,after=hooks[name]
 if name=="record_body":
  expected=b"  v402:u64 = select(expm1_save_output,v377,v365)\n"
  need(current.count(expected)==1,"actual complete Expm output-Saved predecessor")
  replacement=once(after,b"bool.or(save_output,rsqrt_output_selected)",b"bool.or(expm1_save_output,rsqrt_output_selected)")
 elif name=="gradient_direct":
  expected=b"  direct_edge:bool = bool.or(v11,expm1_direct_previous)\n"
  need(current.count(expected)==1,"actual complete Expm direct-edge predecessor")
  replacement=once(after,b"bool.or(rrelu_or_previous,rsqrt_direct_selected)",b"bool.or(expm1_direct_previous,rsqrt_direct_selected)")
 else:
  need(name=="scalar_previous_incoming_mark_preserve_targets","only the explicit preserve-marker overlap")
  expected=b"  v63:bool = bool.or(expm1_preserve_previous,expm1_preserve_selected)\n"
  need(current.count(expected)==1,"actual complete Expm preserve predecessor")
  replacement=once(after,b"bool.or(rrelu_preserve_previous,rrelu_preserve_selected)",b"bool.or(expm1_preserve_previous,expm1_preserve_selected)")
 need(current.count(before)==0,"the original single-component hook cannot be reused on the combined predecessor")
 result=once(current,expected,replacement)
 need(once(result,replacement,expected)==current,"complete shared-hook byte inverse")
 return result,dict(function=name,before=expected.decode(),after=replacement.decode(),frozen_original_before=before.decode(),frozen_original_after=after.decode(),
  exact_predecessor_membership_preserved=True,no_flexible_marker_fallback=True)
def apply_layer(current,c,hooks):
 original=current;old=body_map(current);need(not set(old)&c["added"],"independent added namespaces do not collide")
 pairs=[];overlaps=[]
 for name in c["old"]:
  if name not in c["changed"]:continue
  before=old[name];alias=c["aliases"].get(name)
  if c["row"]["name"]=="rsqrt":
   if alias:after=rename(before,name,alias)
   else:after,overlap=combined_hook(name,before,hooks);overlaps.append(overlap)
  else:
   need(before==c["old"][name],"complete nonoverlapping predecessor function is unchanged: "+name)
   after=c["actual"][alias or name]
  current=once(current,before,after);pairs.append(dict(function=name,candidate_name=alias or name,before=before.decode(),after=after.decode(),
   before_sha256=sha(before),after_sha256=sha(after)))
 current+=c["suffix"];actual=body_map(current)
 need(set(actual)==set(old)|c["added"] and len(actual)==len(old)+len(c["added"]),"all and only the component definitions were added")
 need({n for n in old if actual[n]!=old[n]}==c["changed"],"only the complete declared public functions change")
 inverse=current[:-len(c["suffix"])] if c["suffix"] else current
 for row in reversed(pairs):inverse=once(inverse,row["after"].encode(),row["before"].encode())
 need(inverse==original,"entire combined layer byte inverse")
 return current,dict(name=c["row"]["name"],before_source_sha256=sha(original),after_source_sha256=sha(current),
  independent_source_sha256=c["row"]["sha256"],functions=len(actual),changed=sorted(c["changed"]),added=sorted(c["added"]),
  aliases=c["aliases"],native_suffix_sha256=sha(c["suffix"]),native_suffix_bytes=len(c["suffix"]),
  native_suffix_functions=c["suffix_names"],native_suffix=c["suffix"].decode(),replacements=pairs,explicit_overlaps=overlaps,
  whole_parent_byte_inverse=True,native_qualification_transferred=False)
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12),"isolated unoptimized source-only composition")
 cfg=json.loads(read(CONFIG,CONFIG_SHA));need(cfg["new_functions"]==1217 and not cfg["compiler_or_native_allowed"] and not cfg["qualification_transfer_allowed"],"unqualified source draft scope")
 OUT.mkdir(exist_ok=False);started=time.monotonic();stage="complete-component-reconstruction"
 try:
  parent=read(cfg["parent"]["path"],cfg["parent"]["sha256"]);read(cfg["parent"]["contract"],cfg["parent"]["contract_sha256"])
  base=module(Path(cfg["parent"]["project"]),cfg["parent"]["project_sha256"],"common1217_frozen_final1177")
  need(len(body_map(parent))==1177,"complete fixed baseline")
  sources={"baseline":parent};components=[];added=set()
  for row in cfg["layers"]:
   c=component(row,sources[row["parent"]]);need(not added&c["added"],"all six new namespaces disjoint")
   added|=c["added"];sources[row["name"]]=c["raw"];components.append(c)
  need(len(added)==40,"complete additive function population")
  hooks=rsqrt_hooks(next(row for row in cfg["layers"] if row["name"]=="rsqrt"))
  current=parent;steps=[]
  for c in components:
   stage="compose-"+c["row"]["name"];current,step=apply_layer(current,c,hooks);steps.append(step)
   print(json.dumps(dict(stage=stage,functions=step["functions"],source_sha256=step["after_source_sha256"])),flush=True)
  rows=body_map(current);old=body_map(parent);changed={n for n in old if rows[n]!=old[n]}
  need(len(rows)==1217 and set(rows)==set(old)|added and changed==set().union(*(c["changed"] for c in components)),
   "complete final source population and exact changed original domain")
  inverse=current
  for step in reversed(steps):
   suffix=step["native_suffix"].encode()
   if suffix:need(inverse.endswith(suffix),"exact complete suffix during inverse");inverse=inverse[:-len(suffix)]
   for row in reversed(step["replacements"]):inverse=once(inverse,row["after"].encode(),row["before"].encode())
   need(sha(inverse)==step["before_source_sha256"],"every complete intermediate inverse")
  need(inverse==parent,"whole final1217 to actual1177 source inverse")
  calls=lambda raw:set(x.decode() for x in re.findall(rb'"function":"([^"]+)"',raw))
  need(calls(current)-rows.keys()==calls(parent)-old.keys(),"unchanged complete external support ABI")
  need(all(calls(rows[n])<=rows.keys() for n in added|changed),"every new or changed call resolves in HIA")
  stage="complete-original-parser-and-global-SSA"
  builder=base.builder();parsed=builder.parse_source(current);need(parsed["functions"]==1217 and builder.LIMITS["parameters"]==16,"unchanged complete original parser limits")
  watched={};sigs=base.signatures(parsed["definitions"],watched);census=[base.alpha().audit(body,sigs,True) for body in parsed["definitions"].values()]
  for path,raw in watched.items():need(read(path)==raw,"whole original support interface input")
  for path,raw in list(WATCHED.items()):need(read(path)==raw,"all whole composition inputs unchanged")
  (OUT/"aggregate.hepta").write_bytes(current);save(OUT/"complete-layer-inverses.json",steps);save(OUT/"global-ssa-census.json",census)
  inventory={str(path):dict(bytes=len(raw),sha256=sha(raw)) for path,raw in sorted(WATCHED.items())};save(OUT/"complete-inputs.json",inventory)
  report=dict(status="PASS_COMMON1217_DRAFT_COMPLETE_INVERSES_AND_GLOBAL_SSA_ONLY",source_sha256=sha(current),source_bytes=len(current),
   parent_source_sha256=sha(parent),functions=1217,blocks=parsed["blocks"],changed_original_functions=sorted(changed),changed_original_count=len(changed),
   unchanged_original_count=1177-len(changed),added_functions=sorted(added),added_count=len(added),layers=len(steps),complete_inputs=len(inventory),
   explicit_shared_hook_merges=next(x for x in steps if x["name"]=="rsqrt")["explicit_overlaps"],
   all_independent_components_reconstructed_byte_for_byte=True,all_combined_layers_have_complete_byte_inverses=True,
   native_kernel_suffixes_unchanged=True,original_parser_and_global_SSA_passed=True,original_parameter_limit=16,
   full800_production_source_qualification_performed=False,source_model_suites_executed=False,
   compiler_executed=False,native_executed=False,Torch_executed=False,native_qualification_transferred=False,
   formal_component_source_gates_remain_separate=True,full_pytorch_rewrite_complete=False,seconds=time.monotonic()-started)
  save(OUT/"report.json",report);print(json.dumps({k:report[k] for k in ("status","source_sha256","functions","blocks","changed_original_count","unchanged_original_count","added_count")}),flush=True)
 except BaseException:
  save(OUT/"failure.json",dict(status="FAIL_COMMON_SOURCE_DRAFT_ONLY",stage=stage,traceback=traceback.format_exc(),
   original_inputs_modified=False,compiler_or_native_executed=False));raise
if __name__=="__main__":main()
