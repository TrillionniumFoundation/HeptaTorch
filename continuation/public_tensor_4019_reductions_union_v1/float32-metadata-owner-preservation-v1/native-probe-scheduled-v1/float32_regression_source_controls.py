#!/usr/bin/env python3
"""Actual SOURCE-only admission controls for the separate21-case native hook.

Only complete source imports, strict file reads and controlled fixture copies run.
No Runtime, Tensor, NativeAPI, HIA compiler, Torch or subprocess is constructed.
"""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import traceback
import types

PREFIX = "continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/"
SCHEMA = "heptatorch.float32-owner.separate-hook.actual-source.v1"
PASS = "PASS_EXACT_SEPARATE_FLOAT32_OWNER_HOOK_SOURCE_ONLY"
FIELDS = ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")
REJECTIONS = json.loads("[[\"cases-count\",\"set\",[\"float32_owner_regressions\",\"cases_per_cold\"],20,\"fixed separate supplemental declaration\"],[\"cases-type\",\"float\",[\"float32_owner_regressions\",\"cases_per_cold\"],null,\"fixed separate supplemental declaration\"],[\"empty-count\",\"set\",[\"float32_owner_regressions\",\"empty_Owner_checks_per_cold\"],3,\"fixed separate supplemental declaration\"],[\"empty-type\",\"float\",[\"float32_owner_regressions\",\"empty_Owner_checks_per_cold\"],null,\"fixed separate supplemental declaration\"],[\"original164-replaced\",\"set\",[\"float32_owner_regressions\",\"old_164_and29_replaced\"],true,\"fixed separate supplemental declaration\"],[\"original-seven-populations-replaced\",\"set\",[\"float32_owner_regressions\",\"old_1320_comparisons180_controls74_empty_replaced\"],true,\"fixed separate supplemental declaration\"],[\"unknown-declaration-field\",\"set\",[\"float32_owner_regressions\",\"unknown\"],true,\"exact separate supplemental declaration fields\"],[\"declaration-schema\",\"set\",[\"float32_owner_regressions\",\"schema\"],\"invalid-source-schema\",\"fixed separate supplemental declaration\"],[\"hook-identity\",\"set\",[\"programs\",\"float32_owner_regressions\",\"sha256\"],\"0000000000000000000000000000000000000000000000000000000000000000\",\"fixed separate supplemental declaration\"],[\"declared-hook-path\",\"set\",[\"float32_owner_regressions\",\"program\",\"path\"],\"unknown-source.py\",\"fixed separate supplemental declaration\"],[\"declared-plan-bytes-type\",\"float\",[\"float32_owner_regressions\",\"plan\",\"bytes\"],null,\"strict complete four-field source pin\"],[\"own-bytes-type\",\"float\",[\"programs\",\"float32_owner_binding\",\"bytes\"],null,\"strict complete four-field source pin\"],[\"own-path\",\"set\",[\"programs\",\"float32_owner_binding\",\"path\"],\"unknown-binding.py\",\"fixed separate supplemental declaration\"],[\"owner-bytes-type\",\"float\",[\"owner_source\",\"bytes\"],null,\"strict complete four-field source pin\"],[\"owner-identity\",\"set\",[\"owner_source\",\"sha256\"],\"0000000000000000000000000000000000000000000000000000000000000000\",\"the additional native program names exactly the admitted current Owner and image\"],[\"component-identity\",\"set\",[\"owner_component\",\"sha256\"],\"0000000000000000000000000000000000000000000000000000000000000000\",\"the additional native program names exactly the admitted current Owner and image\"],[\"complete-units-identity\",\"set\",[\"complete_unit_inputs\",\"sha256\"],\"0000000000000000000000000000000000000000000000000000000000000000\",\"the additional native program names exactly the admitted current Owner and image\"],[\"scalar-adapter-bytes-type\",\"float\",[\"programs\",\"scalar_index_native_adapter\",\"bytes\"],null,\"strict complete four-field source pin\"],[\"scalar-adapter-identity\",\"set\",[\"programs\",\"scalar_index_native_adapter\",\"sha256\"],\"0000000000000000000000000000000000000000000000000000000000000000\",\"exact complete supplemental source declaration\"],[\"duplicate-hook-registry\",\"duplicate-hook\",[],null,\"unique current complete fixture rows\"],[\"missing-hook-registry\",\"drop-hook\",[],null,\"strict complete four-field source pin\"],[\"hook-registry-bytes-type\",\"hook-row-float\",[],null,\"strict complete four-field source pin\"],[\"hook-registry-identity\",\"hook-row-identity\",[],null,\"exact complete supplemental source declaration\"],[\"unknown-own-pin-field\",\"set\",[\"programs\",\"float32_owner_binding\",\"unknown\"],true,\"strict complete four-field source pin\"]]")


def need(ok, label):
    if not ok:
        raise AssertionError("stopped diagnostics SOURCE: "+label)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest(),
                bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def encode(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()


def decode(raw):
    def pairs(items):
        value={}
        for key,item in items:
            need(key not in value,"duplicate JSON field")
            value[key]=item
        return value
    return json.loads(raw,object_pairs_hook=pairs,
        parse_constant=lambda item: (_ for _ in ()).throw(ValueError("nonfinite JSON")))


def whole(path, limit=16<<20):
    path=Path(path).absolute()
    before=path.lstat()
    need(path.resolve(strict=True)==path and stat.S_ISREG(before.st_mode)
         and before.st_nlink==1 and 0<=before.st_size<=limit,"whole bounded canonical file")
    with path.open("rb") as stream:
        opened=os.fstat(stream.fileno())
        need(all(getattr(before,key)==getattr(opened,key) for key in FIELDS),
             "opened whole physical file")
        raw=stream.read(before.st_size+1)
        after=os.fstat(stream.fileno())
    final=path.lstat()
    need(len(raw)==before.st_size and all(getattr(before,key)==getattr(after,key)
         ==getattr(final,key) for key in FIELDS),"complete unchanged EOF")
    return raw,dict(path=str(path),identity=identity(raw),
                    physical={key:getattr(final,key) for key in FIELDS})


def save(path, value, *, raw=False):
    path=Path(path).absolute()
    body=value if raw else encode(value)
    need(type(body) is bytes and not path.exists() and not path.is_symlink(),
         "fresh complete SOURCE output")
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as stream:
        need(stream.write(body)==len(body),"write all SOURCE bytes")
        stream.flush()
        os.fsync(stream.fileno())
    restored,fact=whole(path,max(16<<20,len(body)))
    need(restored==body,"whole SOURCE output readback")
    return fact


def imported(repository,pin,name):
    path=repository/pin["path"]
    body,fact=whole(path)
    need(fact["identity"]=={key:pin[key] for key in ("blob_sha","bytes","sha256")},
         "complete imported fixed Python identity")
    module=types.ModuleType(name)
    module.__file__=str(path)
    exec(compile(body,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    need(whole(path)[1]==fact,"complete imported Python unchanged")
    return module


def mutation(I,spec):
    name,operation,path,value,unused_boundary=spec
    changed=copy.deepcopy(I)
    if operation in ("set","float"):
        target=changed
        for key in path[:-1]:
            target=target[key]
        target[path[-1]]=float(target[path[-1]]) if operation=="float" else value
    else:
        hook=changed["programs"]["float32_owner_regressions"]
        rows=[row for row in changed["files"] if row["path"]==hook["path"]]
        need(len(rows)==1,"one controlled original hook registry row")
        if operation=="duplicate-hook":
            changed["files"].append(copy.deepcopy(rows[0]))
        elif operation=="drop-hook":
            changed["files"]=[row for row in changed["files"] if row["path"]!=hook["path"]]
        elif operation=="hook-row-float":
            rows[0]["bytes"]=float(rows[0]["bytes"])
        elif operation=="hook-row-identity":
            rows[0]["sha256"]="0"*64
        else:
            raise AssertionError("unknown exact SOURCE mutation "+operation)
    return changed


def run(root,fixture_sha256,output):
    root,output=Path(root).absolute(),Path(output).absolute()
    need(root.resolve(strict=True)==root==Path.cwd()
         and root==Path(__file__).resolve(strict=True).parents[4],
         "current SOURCE repository and complete program path")
    need(output.parent.resolve(strict=True)==output.parent and not output.exists()
         and not output.is_symlink() and output!=root and root not in output.parents,
         "fresh separate SOURCE-only output outside repository")
    output.mkdir(mode=0o700)
    report=dict(schema=SCHEMA,status="ENTERED",source_only=True,actual_CPython=False,
        actual_file_IO=True,actual_native=False,actual_Torch=False,actual_HIA=False,
        actual_Runtime_constructed=False,actual_Tensor_operations=False,
        actual_NativeAPI_constructed=False,subprocesses_started=0,native_requests_sent=False,
        qualification_granted=False,original164_and29_replaced=False,
        original1320_comparisons180_controls74_empty_replaced=False,
        repository_files_modified=False,controlled_SOURCE_fixture_copies=True,
        controls=[],complete_errors=[],complete_primary=None,
        positive_controls=0,rejection_controls=0,control_count=0)
    save(output/"entered.json",report)
    try:
        need(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12)
             and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
             and __debug__ and not sys.flags.optimize,
             "isolated CPython3.12 -I -S -B with assertions")
        report["actual_CPython"]=True
        fixture_path=root/PREFIX/"arg-fixture-input.json"
        fixture_raw,fixture_fact=whole(fixture_path)
        need(fixture_fact["identity"]["sha256"]==fixture_sha256,"whole explicit current arg fixture")
        declared=decode(fixture_raw)
        driver=imported(root,declared["programs"]["driver"],"current_arg_driver_for_hook_SOURCE")
        I,fixture_pin=driver.load_fixture(root,types.SimpleNamespace(fixture_sha256=fixture_sha256))
        need(I==declared and fixture_pin==dict(path=fixture_path.relative_to(root).as_posix(),
            **identity(fixture_raw)),"complete unchanged native collector fixture admission")
        own=I["programs"]["float32_owner_source_controls"]
        need(own["path"]==PREFIX+"float32_regression_source_controls.py"
             and root/own["path"]==Path(__file__).resolve(strict=True)
             and own in I["files"],"whole current supplemental SOURCE program in current fixture")
        base,adapter,env,unused_helper=driver.boundary_environment(
            root,I,fixture_pin,"separate_float32_owner_SOURCE",False)
        binding_pin=I["programs"]["float32_owner_binding"]
        binding=adapter.module(env,root/binding_pin["path"],"current_float32_owner_SOURCE_binding")
        hook,plan=binding.source_binding(root,I,base,adapter,env)
        need(plan["case_count"]==21 and plan["metadata_cases"]==16
             and plan["index_refusals"]==3 and plan["positive_integer_index_cases"]==2,
             "only complete additional native plan is admitted at SOURCE")
        report["complete_current_fixture"]=fixture_fact
        report["complete_source_hook"]=I["programs"]["float32_owner_regressions"]
        report["complete_source_binding"]=binding_pin
        report["complete_source_plan"]=I["float32_owner_regressions"]["plan"]
        report["complete_plan_value"]=plan
        positive=dict(name="exact-current-complete-additional-hook-binding",kind="positive",
            status="PASS",case_count=21,metadata_cases=16,index_refusals=3,
            positive_integer_index_cases=2,additional_empty_checks_per_cold=4,
            actual_native=False,actual_NativeAPI_constructed=False,
            original_numeric_populations_replaced=False)
        positive_fact=save(output/"controls"/"00-positive.json",positive)
        report["controls"].append(dict(value=positive,complete_control=positive_fact))
        report["positive_controls"]=1
        for ordinal,spec in enumerate(REJECTIONS,1):
            name,unused_operation,unused_path,unused_value,boundary=spec
            changed=mutation(I,spec)
            changed_path=output/"controls"/("%02d-%s"%(ordinal,name))/"mutated-fixture.json"
            changed_fact=save(changed_path,changed)
            changed_raw,changed_saved=whole(changed_path)
            need(changed_saved==changed_fact and encode(decode(changed_raw))==changed_raw,
                 "complete controlled mutation fixture saved without lossy values")
            caught=None
            try:
                binding.source_binding(root,changed,base,adapter,env)
            except AssertionError as error:
                need(boundary in str(error),"specific original source rejection: "+str(error))
                caught=dict(type=type(error).__name__,message=str(error),
                    complete_traceback="".join(traceback.format_exception(error)))
            need(caught is not None,"controlled invalid supplemental declaration was refused: "+name)
            control=dict(name=name,kind="rejection",status="PASS",complete_mutation_spec=spec,
                complete_mutated_fixture=changed_fact,complete_error=caught,
                actual_native=False,actual_NativeAPI_constructed=False,
                qualification_granted=False)
            control_fact=save(changed_path.parent/"control-result.json",control)
            report["controls"].append(dict(value=control,complete_control=control_fact))
        report["rejection_controls"]=len(REJECTIONS)
        report["control_count"]=len(report["controls"])
        need(report["positive_controls"]==1 and report["rejection_controls"]==24
             and report["control_count"]==25
             and len({row["value"]["name"] for row in report["controls"]})==25,
             "one whole-source positive and twenty-four exact binding refusals")
        report["complete_source_input_readback"]=env["inputs"].finish()
        need(whole(fixture_path)[1]==fixture_fact,
             "all controlled mutations leave actual original fixture physically unchanged")
        for row in report["controls"]:
            raw,fact=whole(row["complete_control"]["path"])
            need(fact==row["complete_control"] and decode(raw)==row["value"],
                 "complete control value and full saved physical fact")
            mutated=row["value"].get("complete_mutated_fixture")
            if mutated is not None:
                need(whole(mutated["path"])[1]==mutated,"complete controlled mutation remains unchanged")
        report["status"]=PASS
    except BaseException as error:
        report["status"]="FAIL_SEPARATE_FLOAT32_OWNER_HOOK_SOURCE"
        report["complete_primary"]=dict(type=type(error).__name__,message=str(error),
            complete_traceback="".join(traceback.format_exception(error)))
    report_fact=save(output/"source-report.json",report)
    raw,actual=whole(report_fact["path"])
    need(actual==report_fact and decode(raw)==report,"complete entire SOURCE report readback")
    print(json.dumps(dict(schema=SCHEMA,status=report["status"],source_only=True,
        controls=report["control_count"],positive_controls=report["positive_controls"],
        rejection_controls=report["rejection_controls"],actual_native=False,
        actual_NativeAPI_constructed=False,qualification_granted=False),sort_keys=True),flush=True)
    if report["status"]!=PASS:
        raise RuntimeError("separate hook SOURCE failed; complete report retained")
    return report


def read_complete_source(root,source_output,fixture_pin):
    root,source_output=Path(root).absolute(),Path(source_output).absolute()
    need(root.resolve(strict=True)==root and source_output.resolve(strict=True)==source_output
         and source_output!=root and root not in source_output.parents,
         "complete stopped SOURCE output is canonical and separate")
    fixture_raw,fixture_fact=whole(root/fixture_pin["path"])
    need(identity(fixture_raw)=={key:fixture_pin[key] for key in ("blob_sha","bytes","sha256")}
         and fixture_pin["path"]==PREFIX+"arg-fixture-input.json",
         "complete exact current arg fixture for stopped SOURCE readback")
    I=decode(fixture_raw)
    own=I["programs"]["float32_owner_source_controls"]
    own_raw,unused=whole(root/own["path"])
    need(root/own["path"]==Path(__file__).resolve(strict=True)
         and identity(own_raw)=={key:own[key] for key in ("blob_sha","bytes","sha256")}
         and own in I["files"],"complete exact currently executing SOURCE reader")
    expected_files={}
    def read_output(path,expected=None):
        path=Path(path).absolute()
        path.relative_to(source_output)
        raw,fact=whole(path)
        if expected is not None:
            need(encode(fact)==encode(expected),"entire typed original output physical fact")
        key=str(path)
        need(key not in expected_files or expected_files[key]==fact,"one whole stopped output identity")
        expected_files[key]=fact
        return raw,fact
    report_raw,report_fact=read_output(source_output/"source-report.json")
    report=decode(report_raw)
    need(encode(report)==report_raw and report["schema"]==SCHEMA and report["status"]==PASS
         and report["source_only"] is True and report["actual_CPython"] is True
         and report["actual_file_IO"] is True and report["complete_primary"] is None
         and report["complete_errors"]==[]
         and type(report["subprocesses_started"]) is int and report["subprocesses_started"]==0,
         "complete actual SOURCE-only successful report without primary errors")
    for name in ("actual_native","actual_Torch","actual_HIA","actual_Runtime_constructed",
                 "actual_Tensor_operations","actual_NativeAPI_constructed","native_requests_sent",
                 "qualification_granted","original164_and29_replaced",
                 "original1320_comparisons180_controls74_empty_replaced","repository_files_modified"):
        need(report[name] is False,"whole original SOURCE scope "+name)
    need(report["controlled_SOURCE_fixture_copies"] is True
         and type(report["positive_controls"]) is type(report["rejection_controls"]) is int
         and type(report["control_count"]) is int
         and (report["control_count"],report["positive_controls"],report["rejection_controls"])==(25,1,24)
         and len(report["controls"])==25
         and encode(report["complete_current_fixture"])==encode(fixture_fact)
         and report["complete_source_hook"]==I["programs"]["float32_owner_regressions"]
         and report["complete_source_binding"]==I["programs"]["float32_owner_binding"]
         and report["complete_source_plan"]==I["float32_owner_regressions"]["plan"],
         "all current programs, fixture and complete25 control population")
    plan=I["float32_owner_regressions"]["plan"]
    plan_raw,unused=whole(root/plan["path"])
    need(identity(plan_raw)=={key:plan[key] for key in ("blob_sha","bytes","sha256")}
         and encode(report["complete_plan_value"])==encode(decode(plan_raw)),
         "whole unchanged21-case source plan without native qualification")
    entered_raw,entered_fact=read_output(source_output/"entered.json")
    entered=decode(entered_raw)
    need(encode(entered)==entered_raw and entered["schema"]==SCHEMA and entered["status"]=="ENTERED"
         and entered["controls"]==[] and entered["complete_errors"]==[]
         and entered["complete_primary"] is None and entered["control_count"]==0
         and entered["actual_CPython"] is False and entered["actual_native"] is False,
         "complete original pre-execution source marker")
    positive=dict(name="exact-current-complete-additional-hook-binding",kind="positive",
        status="PASS",case_count=21,metadata_cases=16,index_refusals=3,
        positive_integer_index_cases=2,additional_empty_checks_per_cold=4,
        actual_native=False,actual_NativeAPI_constructed=False,original_numeric_populations_replaced=False)
    first=report["controls"][0]
    raw,fact=read_output(source_output/"controls"/"00-positive.json",first["complete_control"])
    need(raw==encode(positive)==encode(first["value"]),"whole exact positive SOURCE control")
    for ordinal,(spec,row) in enumerate(zip(REJECTIONS,report["controls"][1:],strict=True),1):
        name,unused_operation,unused_path,unused_value,boundary=spec
        directory=source_output/"controls"/("%02d-%s"%(ordinal,name))
        value=row["value"]
        raw,fact=read_output(directory/"control-result.json",row["complete_control"])
        need(raw==encode(value) and value["name"]==name and value["kind"]=="rejection"
             and value["status"]=="PASS" and value["complete_mutation_spec"]==spec
             and value["actual_native"] is value["actual_NativeAPI_constructed"] is False
             and value["qualification_granted"] is False
             and value["complete_error"]["type"]=="AssertionError"
             and boundary in value["complete_error"]["message"]
             and type(value["complete_error"]["complete_traceback"]) is str
             and value["complete_error"]["complete_traceback"],
             "whole concrete rejection, exact boundary and entire original traceback")
        changed_raw,changed_fact=read_output(directory/"mutated-fixture.json",
                                             value["complete_mutated_fixture"])
        need(changed_raw==encode(mutation(I,spec)),
             "every controlled mutation is the full exact original fixture with only its fixed edit")
    registry={pin["path"]:pin for pin in I["files"]}
    need(len(registry)==len(I["files"]),"unique entire current fixture input population")
    registry[fixture_pin["path"]]=fixture_pin
    previous=report["complete_source_input_readback"]
    need(set(previous)=={str(root/name) for name in registry},
         "all and only complete original source inputs are re-read")
    sources=[]
    for name,pin in registry.items():
        raw,fact=whole(root/name)
        need(identity(raw)=={key:pin[key] for key in ("blob_sha","bytes","sha256")},
             "all three complete original source identities after controls")
        original=previous[str(root/name)]
        need(type(original) is dict and set(original)=={"path","identity","physical"}
             and type(original["identity"]) is dict and set(original["identity"])=={"bytes","sha256"}
             and set(original["physical"])==set(FIELDS),
             "exact original two-identity physical-helper report schema")
        projected=dict(path=fact["path"],identity={key:fact["identity"][key] for key in ("bytes","sha256")},
                       physical=fact["physical"])
        need(encode(projected)==encode(original),
             "full typed original helper physical fact equals current three-identity readback")
        sources.append(dict(pin=pin,original_physical_fact=original,current_complete_fact=fact))
    wanted_dirs={str(source_output)}
    for filename in expected_files:
        directory=Path(filename).parent
        while directory==source_output or source_output in directory.parents:
            wanted_dirs.add(str(directory))
            if directory==source_output:
                break
            directory=directory.parent
    actual_files,actual_dirs=set(),set()
    for dirname,dirnames,filenames in os.walk(source_output,followlinks=False):
        directory=Path(dirname)
        need(directory.resolve(strict=True)==directory and not directory.is_symlink(),
             "no redirected stopped SOURCE directory")
        actual_dirs.add(str(directory))
        for name in dirnames:
            need(not (directory/name).is_symlink(),"no undeclared SOURCE directory link")
        for name in filenames:
            path=directory/name
            need(stat.S_ISREG(path.lstat().st_mode) and not path.is_symlink(),
                 "only complete ordinary stopped SOURCE files")
            actual_files.add(str(path))
    need(actual_files==set(expected_files) and actual_dirs==wanted_dirs
         and len(actual_files)==51 and len(actual_dirs)==26,
         "complete exact51-file26-directory stopped SOURCE tree")
    for path,fact in expected_files.items():
        need(encode(whole(Path(path))[1])==encode(fact),"all complete SOURCE output facts remain unchanged")
    return dict(schema="heptatorch.float32-owner.separate-hook.complete-source-readback.v1",
        status="PASS_COMPLETE_SEPARATE_HOOK_SOURCE_READBACK_ONLY",
        original_report=dict(fact=report_fact,value=report),
        original_entered=dict(fact=entered_fact,value=entered),
        complete_output_facts=list(expected_files.values()),complete_output_directories=sorted(actual_dirs),
        complete_source_readback=sources,source_control_count=25,positive_count=1,rejection_count=24,
        complete_output_files=51,complete_output_directory_count=26,
        source_only=True,actual_native=False,actual_Torch=False,qualification_granted=False)


def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository",type=Path,required=True)
    parser.add_argument("--fixture-sha256",required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    run(args.repository,args.fixture_sha256,args.output)


if __name__=="__main__":
    main()
