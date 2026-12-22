#!/usr/bin/env python3
"""Actual original writer and exact candidate block; controlled records, no Torch/native."""
import argparse
import ast
import copy
import hashlib
import json
from pathlib import Path
import traceback
import types
PINS=json.loads(r'''{"before":{"path":"tests/main3908_cumsum_autograd_f32_v1/public/private_reference.py","blob_sha":"ff5f4eb33a672b33b258a35b85bdfbe6e60b8b66","bytes":6860,"sha256":"de03220a969f9799c41465351dc82be5ef52253813f64266a8546a6b876d2f62"},"candidate":{"path":"continuation/private_reference_process_identity_v1/candidate-private_reference.py","blob_sha":"46e40806b424df18e63908580766f41e4d6826b0","bytes":7752,"sha256":"bcdec45f7b12902a49ed038989233039223eada40defb661060d3587a2f8aa6e"},"component":{"path":"continuation/private_reference_process_identity_v1/complete-candidate-forward-inverse.json","blob_sha":"3036e08f85d4ddab4916112da9b07511c6be1b7d","bytes":27280,"sha256":"6d6b6fc657cacc232c6d03f82c0b40e9260cbecb20d24b25386d1525fd365f15"},"physical_common":{"path":"tests/public_tensor_training_main3908_v1/common.py","blob_sha":"e0977580621dbc7eea905ad0e0aabde87f81ce84","bytes":5097,"sha256":"ccb6250952a74529adfa2b7683ccbd32d40509f4b017a2d14f36a5969f800ba0"},"adapters":[{"path":"tests/public_tensor_f64_sub_v1/common.py","blob_sha":"a2f580ce7d3aa6c8fa4739ecbbf331f3bea39a37","bytes":23631,"sha256":"08a94a676705323e0ccd901251064f92a14a384c6f02db520dc36322ec7fc69b"},{"path":"tests/public_tensor_f64_sub_one_sided_v1/common.py","blob_sha":"5c18fdd2fa585642ccce7757545cd98acbd1161d","bytes":18541,"sha256":"c9a7533b51bbb5e847a5226be2b53dd6327f24cf816c7276c93e031a75575262"},{"path":"tests/public_tensor_mse_binary_queue_v1/common.py","blob_sha":"6c777741d2e7ccc4f642fde33ed640b466a753f6","bytes":19732,"sha256":"3c9be5ae36dad58c5ced6b7da0f9a8c61e6615a77ab0a15b0de8066153b3e2d3"}]}''')
MESSAGE="complete process identity and only explicit environment updates"
RECORD="process-identity-before-validation.json"

def need(ok,message):
    if not ok:
        raise AssertionError(message)

def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest())

def complete(root,pin):
    path=(root/pin["path"]).absolute()
    need(path.resolve(strict=True)==path and path.is_file() and not path.is_symlink(),"canonical source")
    raw=path.read_bytes()
    need(identity(raw)=={k:pin[k] for k in ("bytes","sha256","blob_sha")},"whole fixed source "+pin["path"])
    need(path.read_bytes()==raw,"whole stable source")
    return path,raw

def function(tree,name):
    rows=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==name]
    need(len(rows)==1,"one actual function "+name)
    return rows[0]

def assignment(tree,name):
    rows=[n for n in tree.body if isinstance(n,ast.Assign) and len(n.targets)==1
          and isinstance(n.targets[0],ast.Name) and n.targets[0].id==name]
    need(len(rows)==1,"one actual fixed assignment")
    return ast.literal_eval(rows[0].value)

def predicate(tree):
    rows=[n for n in ast.walk(function(tree,"begin")) if isinstance(n,ast.Call)
          and isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name)
          and n.func.value.id=="C" and n.func.attr=="need" and len(n.args)==2
          and isinstance(n.args[1],ast.Constant) and n.args[1].value==MESSAGE]
    need(len(rows)==1,"one actual strict identity predicate")
    return ast.dump(rows[0],include_attributes=False)

def target(node,name):
    return isinstance(node,ast.Assign) and len(node.targets)==1 \
        and isinstance(node.targets[0],ast.Name) and node.targets[0].id==name

def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository",type=Path,default=Path(__file__).resolve().parents[2])
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    root=args.repository.absolute()
    need(root.resolve(strict=True)==root,"canonical repository")
    out=args.output.absolute()
    need(out.resolve()==out and not out.exists(),"fresh output")
    out.mkdir(parents=True)
    report=dict(schema="heptatorch.private-reference.identity-retention-regression.v1",
        status="FAIL",actual_CPython=True,actual_reference_process=False,actual_Torch=False,
        actual_native=False,production_installed=False,full_PyTorch_qualified=False,
        scope="exact candidate block, controlled complete records, real original physical writer",
        complete_inputs=[],complete_cases=[])
    base=None
    primary=None
    try:
        paths={}
        bodies={}
        for role in ("before","candidate","component","physical_common"):
            paths[role],bodies[role]=complete(root,PINS[role])
            report["complete_inputs"].append(PINS[role])
        base=types.ModuleType("original_complete_physical_custody")
        base.__file__=str(paths["physical_common"])
        exec(compile(bodies["physical_common"],str(paths["physical_common"]),"exec",
            dont_inherit=True,optimize=0),base.__dict__)
        before=bodies["before"].decode("utf-8")
        after=bodies["candidate"].decode("utf-8")
        original=ast.parse(before,filename=str(paths["before"]))
        candidate=ast.parse(after,filename=str(paths["candidate"]))
        compile(candidate,str(paths["candidate"]),"exec",dont_inherit=True,optimize=0)
        need(predicate(original)==predicate(candidate),"entire original predicate and label unchanged")
        updates=assignment(candidate,"ENVIRONMENT_UPDATES")
        need(updates==assignment(original,"ENVIRONMENT_UPDATES")
            =={"ATEN_CPU_CAPABILITY":"avx2","OMP_NUM_THREADS":"1",
               "MKL_NUM_THREADS":"1","OPENBLAS_NUM_THREADS":"1"},"only original exact environment updates")
        for name in ("finish","read"):
            need(ast.get_source_segment(before,function(original,name))
                ==ast.get_source_segment(after,function(candidate,name)),"whole original "+name)
        component=json.loads(bodies["component"])
        need(component["complete_before_utf8"]==before and component["complete_after_utf8"]==after
            and component["complete_inverse_utf8"]==before
            and len(component["complete_literal_edits"])==1,"complete one-edit component")
        edit=component["complete_literal_edits"][0]
        need(before.count(edit["before"])==after.count(edit["after"])==1
            and before.replace(edit["before"],edit["after"])==after
            and after.replace(edit["after"],edit["before"])==before,"whole literal forward and inverse")
        body=function(candidate,"begin").body
        starts=[i for i,n in enumerate(body) if target(n,"actual")]
        ends=[i for i,n in enumerate(body) if target(n,"wheel")]
        need(len(starts)==len(ends)==1 and starts[0]<ends[0],"exact actual block boundaries")
        scaffold=ast.parse("def invoke(C,custody,script,initial,receipt,folder):\n    pass\n")
        scaffold.body[0].body=copy.deepcopy(body[starts[0]:ends[0]])
        scope={"ENVIRONMENT_UPDATES":updates}
        exec(compile(ast.fix_missing_locations(scaffold),str(paths["candidate"]),"exec",
            dont_inherit=True,optimize=0),scope)
        invoke=scope["invoke"]
        writers=[]
        for pin in PINS["adapters"]:
            path,raw=complete(root,pin)
            report["complete_inputs"].append(pin)
            writers.append((path,ast.parse(raw,filename=str(path))))
        baseline=[ast.dump(function(writers[0][1],name),include_attributes=False)
                  for name in ("write","save")]
        for path,tree in writers:
            need([ast.dump(function(tree,name),include_attributes=False)
                for name in ("write","save")]==baseline,"same original bounded writer/save "+str(path))
        writer_scope={"B":base,"need":base.need,"encode":base.encode}
        writer_tree=ast.Module(body=[copy.deepcopy(function(writers[0][1],name))
            for name in ("write","save")],type_ignores=[])
        exec(compile(ast.fix_missing_locations(writer_tree),str(writers[0][0]),"exec",
            dont_inherit=True,optimize=0),writer_scope)
        adapter=types.SimpleNamespace(need=base.need,save=writer_scope["save"])
        initial=dict(schema="heptatorch.pinned-reference.actual-process.v1",
            name="fixed_reference",pid=101,ppid=100,
            argv=["/fixture/python3.12","-I","-B","/fixture/worker.py"],
            cwd="/fixture/repository",
            python=dict(path="/fixture/python3.12",bytes=123,sha256="a"*64,mode=493),
            script=dict(path="/fixture/worker.py",bytes=456,sha256="b"*64,mode=420),
            flags=dict(isolated=1,no_site=0,no_user_site=1,ignore_environment=1,
                dont_write_bytecode=1,optimize=0),
            python_runtime=dict(implementation="cpython",version=[3,12],full_version="controlled fixture"),
            platform=dict(sys_platform="linux",machine="x86_64"),
            environment={"PATH":"/bin:/usr/bin","LANG":"C.UTF-8","LC_ALL":"C.UTF-8"})
        expected=copy.deepcopy(initial)
        expected["environment"].update(updates)
        mutations=[
            ("schema",lambda x:x.update(schema="unexpected")),
            ("name",lambda x:x.update(name="unexpected")),
            ("pid",lambda x:x.update(pid=102)),
            ("ppid",lambda x:x.update(ppid=99)),
            ("argv",lambda x:x["argv"].append("--unexpected")),
            ("cwd",lambda x:x.update(cwd="/fixture/other")),
            ("python",lambda x:x["python"].update(sha256="c"*64)),
            ("script",lambda x:x["script"].update(sha256="d"*64)),
            ("flags",lambda x:x["flags"].update(optimize=1)),
            ("python_runtime",lambda x:x["python_runtime"].update(full_version="changed")),
            ("platform",lambda x:x["platform"].update(machine="unexpected")),
            ("extra_identity_field",lambda x:x.update(unexpected="forbidden")),
            ("missing_identity_field",lambda x:x.pop("platform")),
            ("extra_environment_key",lambda x:x["environment"].update(UNDECLARED="forbidden")),
            ("missing_environment_key",lambda x:x["environment"].pop("MKL_NUM_THREADS")),
            ("wrong_environment_value",lambda x:x["environment"].update(ATEN_CPU_CAPABILITY="default")),
        ]
        cases=[("exact_complete_identity",None,True)]
        cases += [(name,change,False) for name,change in mutations]
        cases += [("receipt_mismatch",None,False)]
        for number,(name,change,should_pass) in enumerate(cases):
            actual=copy.deepcopy(expected)
            if change is not None:
                change(actual)
            receipt={"actual_process":copy.deepcopy(actual)}
            if name=="receipt_mismatch":
                receipt["actual_process"]["pid"]+=1
            folder=out/("case-"+str(number).zfill(2)+"-"+name)
            folder.mkdir()
            calls=[]
            def actual_process(script):
                calls.append(script)
                return copy.deepcopy(actual)
            custody=types.SimpleNamespace(actual_process=actual_process)
            caught=None
            try:
                invoke(adapter,custody,Path("/fixture/worker.py"),copy.deepcopy(initial),
                       copy.deepcopy(receipt),folder)
            except BaseException as error:
                caught=error
            need(len(calls)==1 and calls[0]==Path("/fixture/worker.py"),"one entire actual capture "+name)
            need((caught is None)==should_pass,"original exact acceptance/rejection "+name)
            if caught is not None:
                need(type(caught) is ValueError and str(caught)=="Unified training source: "+MESSAGE,
                     "original strict identity failure remains primary "+name)
            raw,fact=base.whole(folder/RECORD)
            saved=base.decode(raw)
            need(saved==dict(
                schema="heptatorch.half-f64.complete-process-identity-before-validation.v1",
                initial_process=initial,expected_process=expected,
                receipt_process=receipt["actual_process"],actual_process=actual,
                explicit_environment_updates=updates),"all complete recorded identities "+name)
            report["complete_cases"].append(dict(name=name,expected_acceptance=should_pass,
                accepted=caught is None,complete_record=fact,error=None if caught is None else
                dict(type=type(caught).__name__,message=str(caught),notes=getattr(caught,"__notes__",[]))))
        for mismatch in (False,True):
            name="retention_collision_with_"+("identity_failure" if mismatch else "identity_match")
            folder=out/name
            folder.mkdir()
            sentinel=b"original existing evidence must remain unchanged\n"
            (folder/RECORD).write_bytes(sentinel)
            actual=copy.deepcopy(expected)
            if mismatch:
                actual["pid"]+=1
            custody=types.SimpleNamespace(actual_process=lambda script:copy.deepcopy(actual))
            caught=None
            try:
                invoke(adapter,custody,Path("/fixture/worker.py"),copy.deepcopy(initial),
                       {"actual_process":copy.deepcopy(actual)},folder)
            except BaseException as error:
                caught=error
            need(caught is not None and type(caught) is ValueError,
                 "no success when required complete evidence cannot be saved")
            need((folder/RECORD).read_bytes()==sentinel,"existing evidence never overwritten")
            if mismatch:
                need(str(caught)=="Unified training source: "+MESSAGE
                    and len(getattr(caught,"__notes__",[]))==1
                    and "complete process identity retention also failed:" in caught.__notes__[0]
                    and "new complete output only" in caught.__notes__[0],
                    "original identity failure retained with write failure note")
            else:
                need(str(caught)=="Unified training source: new complete output only",
                     "matching identity cannot mask evidence write failure")
            report["complete_cases"].append(dict(name=name,accepted=False,
                complete_preserved_existing_record=base.whole(folder/RECORD)[1],
                error=dict(type=type(caught).__name__,message=str(caught),
                           notes=getattr(caught,"__notes__",[]))))
        need(len(report["complete_cases"])==20,"twenty exact controlled regression cases")
        report.update(status="PASS_COMPLETE_PROCESS_IDENTITY_RETENTION_SOURCE_REGRESSION",
            original_predicate_unchanged=True,original_environment_updates_unchanged=True,
            original_finish_read_unchanged=True,whole_forward_inverse=True,
            original_physical_writer_executed=True,actual_controlled_cases=20)
    except BaseException as error:
        primary=error
        report["complete_primary"]=dict(type=type(error).__name__,message=str(error),
            traceback="".join(traceback.format_exception(error)),notes=getattr(error,"__notes__",[]))
        raise
    finally:
        report["primary_present"]=primary is not None
        if base is not None:
            try:
                base.write(out/"report.json",report)
            except BaseException as storage_error:
                if primary is None:
                    raise
                primary.add_note("complete regression report also failed: "+repr(storage_error))
        else:
            with (out/"bootstrap-failure.json").open("x",encoding="utf-8") as stream:
                json.dump(report,stream,sort_keys=True,indent=2,allow_nan=False)
                stream.write("\n")
    print(report["status"],flush=True)

if __name__=="__main__":
    main()
