#!/usr/bin/env python3
"""Full inverse and fixed45 path-filter verification; does not run workflows."""
import argparse, copy, hashlib, json, pathlib, re
import yaml
PARENT="6a2a951f3475aad00dce032b02a6b7e35ccd45af"
PACKAGE="tests/successor2044_owned_sgd_v1"
EX="!"+PACKAGE+"/**"
FILES={".github/workflows/native-extensions.yml":2,
".github/workflows/combined2044-native.yml":1,
".github/workflows/transpose2026-native.yml":1}
OLD=["!tools/current_runtime/typed_autograd217_version_layout_v1/**",
"!tools/current_runtime/transpose_copy168_bool2044_v1/**",
"!tests/transpose_copy168_bool2044_v1/**",
"!tools/current_runtime/typed_view_chain218_v1/**",
"!tests/successor2044_inherited_v1/**","!tests/successor2044_original35_v1/**",
"!tests/successor2044_cat4_v1/**","!tests/successor2044_owned_sgd_reference_v1/**"]
def need(x,s):
 if not x: raise AssertionError(s)
def pin(x):
 if isinstance(x,str): x=x.encode()
 return dict(bytes=len(x),sha256=hashlib.sha256(x).hexdigest(),
 git_blob_sha1=hashlib.sha1(b"blob "+str(len(x)).encode()+b"\0"+x).hexdigest())
def body(r,label):
 need(set(r)=={"bytes","sha256","git_blob_sha1","text"},label+" fields")
 need(pin(r["text"])=={k:r[k] for k in pin(b"")},label+" identity")
 return r["text"]
def glob(p):
 need(not any(c in p for c in "?![]{}"),"unsupported filter "+p)
 s=""; i=0
 while i<len(p):
  if p.startswith("**/",i): s+="(?:.*/)?"; i+=3
  elif p.startswith("**",i): s+=".*"; i+=2
  elif p[i]=="*": s+="[^/]*"; i+=1
  else: s+=re.escape(p[i]); i+=1
 return re.compile("^"+s+"$")
def select(path,patterns):
 chosen=False; trace=[]
 for p in patterns:
  negative=p.startswith("!")
  if glob(p[1:] if negative else p).fullmatch(path):
   chosen=not negative; trace.append(p)
 return chosen,trace
def check(raw):
 r=json.loads(raw)
 need(r["parent_head"]==PARENT and r["native_package"]==PACKAGE,"fixed parent/package")
 need(set(r["files"])==set(FILES),"exact three workflows")
 c=json.loads(body(r["native_source_contract"],"native contract"))
 deps=sorted(c["repository_inputs"])
 need(deps==sorted(r["native_repository_dependencies"]) and len(deps)==54,"complete54")
 need(not any(p.startswith(".github/") for p in deps),"no old workflow input")
 need(len(c["runtime_files"])==41 and c["Version_exceptions_allowed"]==0,"runtime41 and strict Version")
 m=r["native_source_manifest"]; paths=sorted(m)
 need(len(paths)==45 and sum(p.startswith(PACKAGE+"/") for p in paths)==43,"native45/package43")
 need(set(paths)-{p for p in paths if p.startswith(PACKAGE+"/")}==
      {r["native_helper"],r["native_workflow"]},"only own helper/workflow outside package")
 for rel,expected in c["runtime_files"].items():
  need(m[PACKAGE+"/"+rel]==expected,"runtime pin "+rel)
 need(m[PACKAGE+"/source-contract.json"]==pin(r["native_source_contract"]["text"]),"contract pin")
 need(r["explicit_dependency_result"]==dict(repository_inputs=54,old_workflows_bound=[],
 runtime41plusContract=42,CI_source_count=99,only_actual_workflow_binding=r["native_workflow"]),"dependency summary")
 rows=[]
 for path,count in FILES.items():
  f=r["files"][path]; before=body(f["before"],path+" before"); after=body(f["after"],path+" after")
  old="      - '!tests/successor2044_owned_sgd_reference_v1/**'\n"
  new=old+"      - '!tests/successor2044_owned_sgd_v1/**'\n"
  need(f["edit"]==dict(before=old,after=new,count=count),"exact edit")
  need(before.count(old)==count and before.count(new)==0 and after.count(new)==count,"edit counts")
  need(before.replace(old,new)==after and after.replace(new,old)==before,"full inverse")
  need(before.count("\njobs:\n")==after.count("\njobs:\n")==1,"jobs delimiter")
  jb=before[before.index("\njobs:\n"):]; ja=after[after.index("\njobs:\n"):]
  need(jb==ja and pin(jb)==f["job_body"],"complete jobs byte identity")
  need(PACKAGE not in jb,"no explicit new package in old jobs")
  yb=yaml.load(before,Loader=yaml.BaseLoader); ya=yaml.load(after,Loader=yaml.BaseLoader)
  normalized=copy.deepcopy(ya); events=[]
  for event in ("push","pull_request"):
   if event not in yb["on"]:
    need(event not in ya["on"],"event unchanged"); continue
   bp=yb["on"][event]["paths"]; ap=ya["on"][event]["paths"]
   need(EX not in bp and ap==bp+[EX] and bp[-8:]==OLD,"ninth-only ordered filters")
   normalized["on"][event]["paths"].remove(EX)
   fixed=[]
   for candidate in paths:
    prior,pt=select(candidate,bp); current,ct=select(candidate,ap)
    need(not current,"new45 filter "+candidate)
    fixed.append(dict(path=candidate,before_selected=prior,after_selected=current,
                      before_matching_filters=pt,after_matching_filters=ct))
   need(select(path,bp)[0] and select(path,ap)[0],"own workflow remains selected")
   events.append(dict(event=event,old_filter_count=len(bp),new_filter_count=len(ap),
   fixed45_paths=fixed,before_selected=sum(x["before_selected"] for x in fixed),
   after_selected=0,workflow_self_change_remains_selected=True))
  need(normalized==yb and ya["jobs"]==yb["jobs"],"full YAML inverse/jobs unchanged")
  rows.append(dict(path=path,before=pin(before),after=pin(after),complete_jobs=pin(jb),
                   edits=count,whole_inverse=True,events=events))
 return dict(schema="heptatorch.owned-sgd.native21-legacy-ninth-exclusion-verification.v1",
 status="PASS",input=pin(raw),parent_head=PARENT,workflows=rows,total_literal_edits=4,
 source45_count=45,repository54_count=54,native99_old_workflow_inputs=[],
 native99_own_workflow=r["native_workflow"],full_jobs_and_all_other_yaml_unchanged=True,
 explicit_footprint_scope="Frozen45 source paths and full54 contract inputs; not undocumented transitive I/O.",
 path_filter_scope="Bounded ordered literal/*/** model over frozen45 paths; no CI execution.",
 publication_note="Editing the three workflow files still matches their unchanged self paths and may trigger those jobs on publication.",
 no_CI_H_native_Torch_or_reference_executed=True,
 original283_public_state_Version_differences="OPEN_UNCHANGED",
 owned_state_Version_exceptions_allowed=0)
def main():
 p=argparse.ArgumentParser(); p.add_argument("--review",required=True); p.add_argument("--output",required=True)
 a=p.parse_args(); raw=pathlib.Path(a.review).read_bytes(); result=check(raw)
 with open(a.output,"x",encoding="utf-8") as f: json.dump(result,f,sort_keys=True,indent=2); f.write("\n")
 print(json.dumps(dict(status="PASS",workflows=3,edits=4,result=pin(pathlib.Path(a.output).read_bytes())),sort_keys=True))
if __name__=="__main__": main()

