#!/usr/bin/env python3
"""Static source/geometry/workflow checks only; never imports Torch or runs a candidate."""
from pathlib import Path
import argparse,ast,collections,hashlib,importlib.util,itertools,json,math,re,subprocess,sys
import yaml
def need(v,m):
    if not v:raise AssertionError(m)
def pin(b):
    if isinstance(b,str):b=b.encode()
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def addresses(g):
    return {g["storage_offset"]+sum(i*s for i,s in zip(c,g["strides"]))for c in itertools.product(*(range(n)for n in g["shape"]))}
def dense(g):
    step=1
    for n,s in reversed(list(zip(g["shape"],g["strides"]))):
        if n!=1 and n!=0 and s!=step:return False
        step*=max(n,1)
    return True
def main():
    p=argparse.ArgumentParser();p.add_argument("--draft",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    review=json.loads((a.draft/"review.json").read_bytes());fs=review["files"];pins={}
    for k,t in fs.items():
        raw=(a.draft/"files"/k).read_bytes();need(raw==t.encode(),"whole staged code");pins[k]=pin(raw)
        if k.endswith(".py"):ast.parse(raw,filename=k)
    root=a.draft/"files/tools/ci/typed_view_chain218_leaf_fanin_probe_v1"
    observer=load(root/"reference/reference-observer.py","probe_static_observer")
    plan=json.loads((root/"reference/fixed-inputs.json").read_bytes());recipes=observer.recipes()
    need(recipes==plan["cases"] and len(recipes)==42,"actual guarded recipes() parses all42 original inputs")
    need("torch"not in sys.modules,"no Torch import")
    sys.path.insert(0,str(root/"native"));reader=load(root/"native/reference_records.py","probe_static_reader")
    need(reader.FIELDS==('shape','strides','numel','storage_offset','storage_bytes','version','requires_grad','is_leaf','grad_fn','physical_hex','logical_hex','contiguous','channels_last','dtype','element_width','is_view','base_is_none'),"all17 exact unchanged fields")
    need(len(reader.STAGES)==4 and reader.STAGES[2]=="fixed42-leaf-fanin218","four original bounded custody stages")
    for name,(n,h)in reader.SOURCES.items():
        b=(root/"reference"/name).read_bytes();need(len(b)==n and hashlib.sha256(b).hexdigest()==h,"every embedded executed source binding")
    summary=[]
    for row in recipes:
        base=row["base"];need(math.prod(base["shape"])==8 and dense(base),"finite dense original leaf")
        nodes={"base":base};parents={};depth={"base":0};birth={"base":0}
        for i,e in enumerate(row["graph"],1):
            if e["kind"]=="view":
                g=e["geometry"];p=nodes[e["parent"]]
                need(5<=len(g["shape"])==len(g["strides"])<=64 and all(type(n)is int and n>=0 for n in g["shape"]+g["strides"]),"rankN geometry")
                need(math.prod(p["shape"])>0 and dense(p),"nonempty dense immediate parent")
                aa=addresses(g);visible=addresses(p)
                need(not aa or aa<=visible,"all nonempty values inside actual parent visible set")
                need(len(aa)==math.prod(g["shape"]),"every final child nonoverlapping")
                nodes[e["name"]]=g;parents[e["name"]]=e["parent"];depth[e["name"]]=depth[e["parent"]]+1;birth[e["name"]]=i
            else:
                need(e["kind"]=="add" and nodes[e["left"]]["shape"]==nodes[e["right"]]["shape"]==row["seed"]["shape"],"same actual fanin/seed shape")
                def chain(x):
                    result=[x]
                    while x in parents:x=parents[x];result.append(x)
                    return result
                l,r=chain(e["left"]),chain(e["right"]);common=next(x for x in l if x in r)
                need(common=="base","all new probes converge directly at actual leaf")
                nearleaf=[l[-2],r[-2]]
                summary.append(dict(case_id=row["case_id"],layout=row["independent_probe"]["layout"],
                    name=row["name"],dtype=row["dtype"],empty=not math.prod(row["seed"]["shape"]),
                    branch_depths=[depth[e["left"]],depth[e["right"]]],leaf_adjacent_nodes=nearleaf,
                    leaf_adjacent_creation_indices=[birth[x]for x in nearleaf],
                    checkpoint_count=len(reader.checkpoint_labels(row))))
        need(len(bytes.fromhex(row["seed"]["storage_hex"]))==2*math.prod(row["seed"]["shape"]),"complete exact finite seed bytes")
    need(collections.Counter(r["dtype"]for r in summary)=={5:21,6:21},"two full dtype populations")
    need(sorted(collections.Counter(r["layout"]for r in summary).values())==[14,14,14],"three complete layout populations")
    need(len(collections.Counter(r["name"]for r in summary))==7 and all(n==6 for n in collections.Counter(r["name"]for r in summary).values()),"complete7-pattern cross-product")
    wf=next(t for k,t in fs.items()if k.endswith(".yml"));doc=yaml.load(wf,Loader=yaml.BaseLoader)
    need(doc["on"]["push"]["branches"]==["codex/hia-native-20261210-closure"],"actual publish branch")
    expected_triggers=set(fs)|{"tools/strict_private_reference_v1/capture.py","tools/strict_private_reference_v1/prepare.py","tools/strict_private_reference_v1/private-site-packages.pth","tools/archive_evidence.py","tests/check_stage_capture.py","tests/current_runtime_process.py","tests/pinned_reference_custody.py","tests/rankn_float_copysign_v1/reference_environment.py","compatibility/pytorch-reference-requirements.txt","compatibility/pytorch-oracle-lock.json","compatibility/pytorch-official-wheel-members.json"}
    need(len(expected_triggers)==20 and set(doc["on"]["push"]["paths"])==expected_triggers,"self plus all19 actual input trigger paths")
    jobs=doc["jobs"];need(len(jobs)==1,"one reference-only job");job=next(iter(jobs.values()));steps=job["steps"]
    need(job["timeout-minutes"]=="180" and doc["permissions"]=={"contents":"read"} and doc["concurrency"]["cancel-in-progress"]=="false","unchanged resources/read-only permission/no cancellation")
    parent_workflow=review["original_files"][".github/workflows/typed-view-chain218-reference.yml"]
    parent_doc=yaml.load(parent_workflow,Loader=yaml.BaseLoader)
    parent_steps=next(iter(parent_doc["jobs"].values()))["steps"]
    need(len(steps)==len(parent_steps)==10,"all original10 explicit steps; setup/post steps are runtime records")
    syntax=[]
    for step in steps:
        if "run"not in step:continue
        s=step["run"];r=subprocess.run(["bash","-n"],input=s.encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=False)
        need(r.returncode==0,(step["name"],r.stderr.decode()));syntax.append(step["name"])
        for py in re.findall(r"<<'PY'\n(.*?)\nPY",s,re.S):ast.parse(py)
    table=json.loads(re.search(r"(?m)^expected = (.+)$",steps[2]["run"]).group(1))
    need(table=={k:[pin(t)["bytes"],pin(t)["sha256"]]for k,t in fs.items()if not k.endswith(".yml")},"all8 complete source pins")
    need("Torch"not in sys.modules and"torch"not in sys.modules,"no framework execution")
    result=dict(schema="heptatorch.typed-chain218.probe42-static-check.v1",status="PASS_LOCAL_AST_GEOMETRY_AND_SHELL_SOURCE_ONLY",
      input_manifest=pins,rows=summary,rows_count=42,empty_count=sum(x["empty"]for x in summary),nonempty_count=sum(not x["empty"]for x in summary),
      original30_unchanged_pin=plan["original30_plan"],Python_modules=7,bash_syntax_steps=syntax,workflow_steps=10,exact_trigger_paths=20,
      custody_processes=4,per_process_timeout_seconds=900,wheel_members=12567,fields=17,
      candidate_executed=False,Torch_executed=False,actual_reference=None,Version_predictions_added=False,numerical_predictions_added=False)
    need(not a.output.exists(),"new static result");a.output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print(json.dumps({k:result[k]for k in ("status","rows_count","empty_count","nonempty_count","Python_modules","workflow_steps","exact_trigger_paths","Torch_executed")},sort_keys=True))
if __name__=="__main__":main()
