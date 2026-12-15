#!/usr/bin/env python3
"""Source-only and retained-data integration check; never run native, a compiler or Torch."""
import argparse,ast,difflib,hashlib,importlib.util,json,os,re,subprocess,sys
from pathlib import Path
import yaml

OLD_TEST="tests/rankn_slice_backward60004_corrected2364_reference_v1"
NEW_TEST="tests/rankn_diagonal_backward60005_successor_v2_reference_v1"
OLD_CI="tools/ci/slice_backward60004_corrected2364_reference_v1"
NEW_CI="tools/ci/diagonal_backward60005_successor_v2_reference_v1"
OLD_STEM="slice-backward60004-corrected2364-reference"
NEW_STEM="diagonal-backward60005-successor-v2-reference"

def need(ok,message):
    if not ok:raise AssertionError(message)
def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())
def encoded(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def namespace(text):
    for before,after in ((OLD_TEST,NEW_TEST),(OLD_CI,NEW_CI),(OLD_STEM,NEW_STEM),
                         ("slice60004","diagonal60005"),("slice-backward60004","diagonal-backward60005"),
                         ("Slice backward60004 corrected2364","Diagonal backward60005 successor2379")):
        text=text.replace(before,after)
    return text
def function(text,name):
    node=next(n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef) and n.name==name)
    return "".join(text.splitlines(keepends=True)[node.lineno-1:node.end_lineno])

def main():
    p=argparse.ArgumentParser()
    for name in ("parent","core","final","restored","output"):p.add_argument("--"+name,required=True,type=Path)
    a=p.parse_args();parent=a.parent.resolve(strict=True);core=a.core.resolve(strict=True);final=a.final.resolve(strict=True)
    repo=final/"repository";out=a.output.absolute();need(out.parent.resolve(strict=True)==out.parent and not out.exists(),"new independent checker output")
    out.mkdir();raw_result=(final/"ci-source-result.json").read_bytes();generated=json.loads(raw_result)
    inputs={};asts=[];jsons=[]
    for rel,wanted in generated["files"].items():
        raw=(repo/rel).read_bytes();need(pin(raw)==wanted,"whole fixed final body "+rel);inputs[rel]=wanted
        if rel.endswith(".py"):ast.parse(raw,filename=rel);asts.append(rel)
        if rel.endswith(".json"):json.loads(raw);jsons.append(rel)
    actual={str(x.relative_to(repo)) for x in repo.rglob("*") if x.is_file()}
    need(actual==set(inputs),"exact final source census")
    inverse_results=[]
    for path in (core/"core-whole-inverses.json",final/"ci-whole-inverses.json"):
        value=json.loads(path.read_bytes());rows=value.get("modules",value)
        for rel,row in rows.items():
            before="".join(difflib.restore(row["whole_ndiff"],1));after="".join(difflib.restore(row["whole_ndiff"],2))
            need(before==row["before_text"] and after==row["after_text"],"complete two-way inverse")
            need(pin(before.encode())==row["before"] and pin(after.encode())==row["after"],"full inverse endpoint identity")
            need((parent/row["parent_path"]).read_text()==before,"actual full parent source")
            need((repo/rel).read_text()==after,"actual full final source")
            inverse_results.append(dict(path=rel,parent=row["before"],current=row["after"]))
    orig=(parent/OLD_TEST/"reference.py").read_text();current=(repo/NEW_TEST/"reference.py").read_text()
    need(function(orig,"snapshot")==function(current,"snapshot"),"entire original raw17 snapshot function")
    need((parent/OLD_TEST/"numeric.py").read_bytes()==(repo/NEW_TEST/"numeric.py").read_bytes(),"entire original numeric comparison")
    need((parent/OLD_TEST/"support.py").read_bytes()==(repo/NEW_TEST/"support.py").read_bytes(),"entire original stable input reader")
    cases=load(repo/NEW_TEST/"cases.py","source_only_diagonal_plan")
    public=load(repo/NEW_TEST/"public_arguments.py","source_only_diagonal_arguments")
    plan=cases.cases();coverage=public.coverage(plan)
    need(len(plan)==132 and cases.digest(plan)=="730982400d5e95a1b8dfd2f66d7ab9d27c263b67502428d73a93b0527191d029","exact original frozen finite plan")
    frames=owners=0
    for sample in plan:
        native=cases.refusals(sample);official=public.recipes(sample)
        need(len(native)==len(official),"all original public argument rows")
        for n,t in zip(native,official):
            need(n["name"]==t["name"] and n["status"]==t["native_status"] and
                 t["arguments"]=={k:n[k] for k in ("input_sizes","offset","dim1","dim2")},"full ordinary public call correspondence")
        counts=cases.counts(sample);frames+=2*counts["frames"];owners+=2*counts["owners"]
    need((frames,owners)==(4788,7464),"complete original native frame and Owner denominators")
    need(coverage["public_argument_observations"]==2148 and coverage["shared_error_observations"]==1884
         and coverage["rank65_domain_observations"]==264,"complete separate public-error/domain populations")
    comp=(repo/NEW_TEST/"compare_reference.py").read_text()
    need("Version_exceptions=0, byte_normalization=False, numeric_tolerance=0" in comp
         and "set(nv) == set(tv) == set(cases.FIELDS)" in comp and "nv[field] != tv[field]" in comp,
         "strict complete17/rawVersion/numeric comparison retained")
    oldyaml=yaml.safe_load((parent/".github/workflows"/(OLD_STEM+".yml")).read_text())
    flow=yaml.safe_load((repo/".github/workflows"/(NEW_STEM+".yml")).read_text())
    job=flow["jobs"]["public-reference"];steps=job["steps"];oldsteps={x.get("id"):x for x in oldyaml["jobs"]["public-reference"]["steps"]}
    need(len(steps)==17 and job["timeout-minutes"]==120 and job["env"]==oldyaml["jobs"]["public-reference"]["env"],
         "original bounded job and exact four environment constants")
    need(flow["permissions"]=={"contents":"read"} and flow["on"]["push"]["branches"]==["codex/hia-native-20261210-closure"],
         "only original read permissions and exact work branch trigger")
    shell_checks=[];embedded=[]
    for index,step in enumerate(steps):
        if "run" not in step:continue
        body=step["run"];script=re.sub(r"\$\{\{.*?\}\}","SOURCE_ONLY_SYNTAX_VALUE",body)
        completed=subprocess.run(["/bin/bash","-n"],input=script.encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=False)
        need(completed.returncode==0,{"shell":index,"stderr":completed.stderr.decode()})
        shell_checks.append(dict(index=index,id=step.get("id"),original_sha256=pin(body.encode())["sha256"],syntax_exit=completed.returncode,
                                 GitHub_expressions_replaced_only_for_unexecuted_syntax_check=True))
        for match in re.finditer(r"<<'PY'\n(.*?)\nPY(?:\n|$)",script,re.S):
            ast.parse(match.group(1));embedded.append(dict(step=index,bytes=len(match.group(1).encode())))
        if step.get("id") in ("install","private","recheck"):
            need(body==namespace(oldsteps[step["id"]]["run"]),"original complete installation/private/recheck body")
    verify=load(repo/NEW_CI/"verify.py","independent_diagonal_source_verifier")
    ci_sha=pin((repo/NEW_CI/"source-lock.json").read_bytes())["sha256"]
    contract,facts,bodies=verify.sources(repo,ci_sha)
    need(set(facts)==set(inputs) and all({k:facts[name][k] for k in ("bytes","sha256","git_blob_sha1")}==inputs[name] for name in facts),
         "original source binder executed on complete current files")
    ref_sha=pin((repo/NEW_TEST/"reference-source-lock.json").read_bytes())["sha256"]
    staging=out/"exact-reference-staging";command=[sys.executable,"-I","-S","-B",str(repo/NEW_TEST/"prepare_reference.py"),
       "--repository",str(repo),"--output",str(staging),"--source-lock-sha256",ref_sha]
    completed=subprocess.run(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=False)
    (out/"staging.stdout").write_bytes(completed.stdout);(out/"staging.stderr").write_bytes(completed.stderr)
    need(completed.returncode==0,{"stage_exit":completed.returncode,"stderr":completed.stderr.decode()})
    stage_report=json.loads((staging/"prepared-reference.json").read_bytes())
    need(len(stage_report["installed"])==len(stage_report["source_inputs"])==22
         and stage_report["native_executed"] is False and stage_report["Torch_executed"] is False,"real exact22 staging only")
    admission_path=out/"native-admission.json"
    command2=[sys.executable,"-I","-S","-B",str(repo/NEW_TEST/"admit_native.py"),"--repository",str(repo),
              "--production-root",str(a.restored.resolve(strict=True)),"--output",str(admission_path),
              "--reference-source-lock-sha256",ref_sha]
    completed2=subprocess.run(command2,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=False)
    (out/"admission.stdout").write_bytes(completed2.stdout);(out/"admission.stderr").write_bytes(completed2.stderr)
    need(completed2.returncode==0,{"admission_exit":completed2.returncode,"stderr":completed2.stderr.decode()})
    admitted=json.loads(admission_path.read_bytes())
    need(admitted["files"]==admitted["original_manifest_files"]==3880
         and admitted["counts"]==dict(recipes=132,lifecycles=264,frames=4788,owners=7464,snapshots=2112,fields=35904)
         and admitted["native_process_launched"] is False and admitted["compiler_executed"] is False
         and admitted["Torch_executed"] is False,"all retained original archive bodies admitted as data only")
    for name,raw in bodies.items():need((repo/name).read_bytes()==raw,"all actual source bytes unchanged")
    value=dict(schema="heptatorch.diagonal60005.direct-reference-source-and-retained-data-review.v1",
               status="PASS_COMPLETE_SOURCE_ONLY_AND_RETAINED_ORIGINALS",files=inputs,
               Python_AST=asts,JSON=jsons,whole_inverse_modules=inverse_results,
               shell_checks=shell_checks,embedded_python=embedded,exact_plan_sha256=cases.digest(plan),
               coverage=coverage,frame_count=frames,Owner_count=owners,strict_fields=35904,
               original_snapshot_function_unchanged=True,original_numeric_module_unchanged=True,
               original_install_private_recheck_namespace_only=True,
               complete_source_binding=pin(encoded(facts)),source_inputs=facts,
               staging_command=command,staging_exit=0,staging_report=pin((staging/"prepared-reference.json").read_bytes()),
               retained_admission_command=command2,retained_admission_exit=0,retained_admission=pin(admission_path.read_bytes()),
               restored_original_archives=pin((a.restored/"restore-report.json").read_bytes()),
               original_job_restarted=False,compiler_executed=False,native_executed=False,Torch_executed=False,
               actual_reference=None,actual_strict_comparison=None,Version_exceptions=0,byte_normalization=False)
    (out/"result.json").write_bytes(encoded(value))
    print(json.dumps({k:value[k] for k in ("status","coverage","frame_count","Owner_count","strict_fields","staging_exit","retained_admission_exit","native_executed","Torch_executed")},sort_keys=True))
if __name__=="__main__":main()
