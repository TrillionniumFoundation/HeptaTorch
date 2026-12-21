"""Bounded controls of the actual saved-wire reader using synthetic data only."""
import copy
import struct
import tempfile
from pathlib import Path
from types import SimpleNamespace


def check(C, R):
    results=[]
    def observe(label,call,refusal=False):
        try:
            value=call()
        except ValueError as error:
            if not refusal:raise
            results.append(dict(label=label,status="PASS_EXPLICIT_NON_NATIVE_REFUSAL",
                error=dict(type=type(error).__name__,message=str(error))))
        else:
            C.need(not refusal,"missing source refusal: "+label)
            results.append(dict(label=label,status="PASS_EXPLICIT_NON_NATIVE_MODEL",complete_value=value))
    def frame(commands,records,status=0):
        return dict(commands=commands,records=records,status=status,
            request=C.identity(C.encode([list(x) for x in commands])),
            response=C.identity(C.encode([dict(value=x["value"],payload=x["payload"].hex()) for x in records])))
    def record(value,payload=b""):return dict(value=value,payload=payload)
    def command(op,*args):return (op,*args,*([0]*(7-len(args))))
    def clone_rows():
        q=[2,4,1,2,2,0,0,2,1,0,0,(1<<32)|(2<<24)|5,(1<<32)|(3<<24)|6,3,0,32]
        r=list(q);r[11]+=1;r[12]+=1;r[13]=0
        def metadata(h,values,incarnation):
            return frame([command(13,h),command(96,h)],[
                record(h,struct.pack("<16Q",*values)),record(4,struct.pack("<4Q",4,8,incarnation,0))])
        before=metadata(11,q,91)
        return [before,frame([command(18,11)],[record(12)]),metadata(12,r,92),copy.deepcopy(before)]
    observe("clone-independent-storage-version",lambda:R.bind_clone(C,clone_rows(),1,4))
    for label,field,value in (
            ("same-storage",11,None),("same-version",12,None),("new-version",13,1),
            ("output-offset",14,8),("output-capacity",15,40)):
        def invalid(field=field,value=value):
            rows=clone_rows()
            old=list(struct.unpack("<16Q",rows[0]["records"][0]["payload"]))
            new=list(struct.unpack("<16Q",rows[2]["records"][0]["payload"]))
            new[field]=old[field] if value is None else value
            rows[2]["records"][0]["payload"]=struct.pack("<16Q",*new)
            return R.bind_clone(C,rows,1,4)
        observe("clone-"+label,invalid,True)
    def changed_source():
        rows=clone_rows();q=list(struct.unpack("<16Q",rows[3]["records"][0]["payload"]));q[13]+=1
        rows[3]["records"][0]["payload"]=struct.pack("<16Q",*q)
        return R.bind_clone(C,rows,1,4)
    observe("clone-source-metadata-change",changed_source,True)
    def noncontiguous():
        rows=clone_rows()
        for index in (0,2,3):
            q=list(struct.unpack("<16Q",rows[index]["records"][0]["payload"]));q[7:9]=[1,2]
            rows[index]["records"][0]["payload"]=struct.pack("<16Q",*q)
        return R.bind_clone(C,rows,1,4)
    observe("clone-noncontiguous-default-unsupported",noncontiguous,True)
    def duplicate_clone():
        rows=clone_rows();rows.append(copy.deepcopy(rows[1]))
        return R.bind_clone(C,rows,1,5)
    observe("clone-two-unbound-calls",duplicate_clone,True)

    def default_rows(prior):
        code=0 if prior=="float32" else 4
        rows=[frame([command(60081)],[record(code)]),frame([command(60080,0)],[record(1)]),
            frame([command(60081)],[record(0)]),frame([command(15,11,12,13)],[record(14)]),
            frame([command(60080,code)],[record(1)]),frame([command(60081)],[record(code)])]
        windows=dict(observe=dict(owner_root="NON_NATIVE_OWNER",first=1,last=1),
            configure=dict(owner_root="NON_NATIVE_OWNER",first=2,last=3),
            restore=dict(owner_root="NON_NATIVE_OWNER",first=5,last=6))
        case=dict(default_dtype_policy=dict(required="float32",before=prior,configured="float32",
            restored=prior,native_windows=windows,restoration_failure=None),
            native_only=dict(case_window=dict(owner_root="NON_NATIVE_OWNER",first=4,last=4)),
            facts=dict(scalar_default_policy=dict(required="float32",configured="float32",restored_to_before=True)))
        return case,{"NON_NATIVE_OWNER":dict(rows=rows)}
    for prior in ("float32","float64"):
        observe("default-configure-restore-"+prior,lambda prior=prior:R.bind_scalar_default(C,*default_rows(prior)))
    def bad_default(kind):
        case,owners=default_rows("float64");rows=owners["NON_NATIVE_OWNER"]["rows"]
        if kind=="wrong-restore":rows[-1]["records"][0]["value"]=0
        elif kind=="wrong-configure":rows[1]["commands"][0]=command(60080,4)
        elif kind=="hidden-setter":
            rows[0]["commands"].append(command(60080,0));rows[0]["records"].append(record(1))
        elif kind=="foreign-owner":case["default_dtype_policy"]["native_windows"]["configure"]["owner_root"]="FOREIGN"
        elif kind=="interval-gap":case["native_only"]["case_window"]["first"]=5
        elif kind=="restore-error":case["default_dtype_policy"]["restoration_failure"]=dict(type="SyntheticError")
        else:raise AssertionError(kind)
        return R.bind_scalar_default(C,case,owners)
    for kind in ("wrong-restore","wrong-configure","hidden-setter","foreign-owner","interval-gap","restore-error"):
        observe("default-"+kind,lambda kind=kind:bad_default(kind),True)

    class TwoCases:
        COUNTS={"training":2}
        @staticmethod
        def names(population,modules):
            C.need(population=="training","explicit finite control population")
            return ["synthetic-first","synthetic-second"]
    modules={"observer":TwoCases,"training_cases":SimpleNamespace(comparison_view=lambda row:dict(
        id=row["id"],complete_words=row["complete_words"]))}
    spec={"populations":{"training":{"names":TwoCases.names("training",modules),"count":2}}}
    with tempfile.TemporaryDirectory(prefix="heptatorch-training-reader-NON_NATIVE-") as temp:
        root=Path(temp).resolve(strict=True)
        rows=[dict(id=name,complete_words=["0000000000000000","0000000000000080"])
              for name in TwoCases.names("training",modules)]
        facts=[C.write(root/"cases"/(str(i).zfill(2)+"-"+row["id"]+".json"),row)
               for i,row in enumerate(rows)]
        progress=[dict(ordinal=i,id=row["id"],status="COMPLETE_CASE_SAVED",
            complete_result=row,complete_durable_case_receipt=facts[i]) for i,row in enumerate(rows)]
        report=dict(cases=rows,case_outputs=facts,complete_population_observation=dict(
            population="training",cases=2,complete_original_cases=progress),complete_population_progress=progress)
        def saved(value):return R.saved_cases(C,C.Inputs(),spec,root,value,"training",TwoCases,modules)
        observe("saved-physical-two-case-order",lambda:saved(report))
        for kind in ("missing-output","reordered","unconfirmed","physical-change","body-change"):
            def bad_saved(kind=kind):
                value=copy.deepcopy(report)
                if kind=="missing-output":value["case_outputs"].pop()
                elif kind=="reordered":value["cases"].reverse()
                elif kind=="unconfirmed":value["complete_population_progress"][0]["status"]="RETURNED_STORAGE_PENDING"
                elif kind=="physical-change":value["case_outputs"][0]["physical"]["st_size"]+=1
                elif kind=="body-change":value["cases"][0]["complete_words"][0]="0100000000000000"
                else:raise AssertionError(kind)
                return saved(value)
            observe("saved-"+kind,bad_saved,True)
        native=dict(population="training",cases=rows);reference=copy.deepcopy(native)
        observe("comparison-binary-words",lambda:R.compare_population(C,"training",native,reference,modules))
        for kind in ("count","order","signed-zero"):
            def bad_compare(kind=kind):
                bad=copy.deepcopy(reference)
                if kind=="count":bad["cases"].pop()
                elif kind=="order":bad["cases"].reverse()
                else:bad["cases"][1]["complete_words"][1]="0000000000000000"
                return R.compare_population(C,"training",native,bad,modules)
            observe("comparison-"+kind,bad_compare,True)
    C.need(len(results)==27,"whole bounded reader control population")
    return dict(schema="heptatorch.training-unified.reader-controls.v1",
        status="PASS_COMPLETE_EXPLICIT_NON_NATIVE_READER_MODELS",complete_results=results,cases=len(results),
        actual_native=False,actual_Torch=False,actual_Owner=False,actual_tensor_math=False,synthetic_wire_only=True)
