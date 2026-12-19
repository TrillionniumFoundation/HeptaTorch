"""Bind the actual two factory observations without changing other Half controls."""
import ast,hashlib,importlib.util,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ORIGINAL=Path("/tmp/HeptaTorch-original35-retain800-ai395-complete33-reference-physical-v3/candidate")
REFERENCE=Path("/var/tmp/HeptaTorch-original35-half-factory2-reference-preparation-v1/actual-v1/candidate")
SOURCE="8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2"
IMAGE="b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057"
sha=lambda b:hashlib.sha256(b).hexdigest()
def need(ok,message):
    if not ok:raise ValueError("explicit Half371 factory successor: "+message)
def load(path,name,inputs):
    raw=inputs.bind(path)
    spec=importlib.util.spec_from_file_location(name,path);mod=importlib.util.module_from_spec(spec)
    sys.modules[name]=mod;spec.loader.exec_module(mod);return mod
def original_sources(inputs):
    lock=json.loads(inputs.bind(HERE/"source-lock.json"))
    for row in lock["files"]:
        path=HERE/row["path"];raw=inputs.bind(path,row["sha256"])
        need(len(raw)==row["bytes"] and stat.S_IMODE(path.stat().st_mode)==row["mode"],"whole frozen successor package")
    proof=json.loads(inputs.bind(HERE/"run-inverse.json"))
    old=inputs.bind(HERE/"basis-selected-half-neg.py",proof["original"]["sha256"])
    new=inputs.bind(HERE/"derived-half-neg.py",proof["derived"]["sha256"])
    need(inputs.bind(ORIGINAL/"tests/half_neg/run.py",proof["original"]["sha256"])==old,"full original selected consumer unchanged")
    inverse=new
    for edit in reversed(proof["edits"]):
        a,b=edit["before"].encode(),edit["after"].encode()
        need(inverse.count(b)==edit["count"],"exact whole inverse count")
        inverse=inverse.replace(b,a,edit["count"])
    need(inverse==old,"every original Half371 comparison and unexecuted old assertion restored")
    def definitions(raw):
        lines=raw.splitlines(keepends=True)
        return {n.name:b"".join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
    a,b=definitions(old),definitions(new)
    need(a.keys()==b.keys() and [name for name in a if a[name]!=b[name]]==proof["changed_functions"],
         "only explicit reference/compare/replay/binding definitions changed")
    for name in("Observer","factory_packet"):need(a[name]==b[name],"whole original metadata or request routine unchanged")
    cases=inputs.bind(ORIGINAL/"tests/half_neg/cases.py","643da7cd50f0b9364444bac11a091b99b1fd6670b91979dca40e3227ee07cd69")
    need(cases==inputs.bind(HERE/"basis-half-cases.py"),"all371 literal recipes unchanged")
    return proof
def companion(inputs):
    before=list(sys.path);sys.path.insert(0,str(REFERENCE/"tests"))
    try:
        for name,want in (("native.py","72d6d99c7d0268fd87ca93ff9acd2b2001f1f5aa344c5050b0b3e20bbb0b6cf5"),
                          ("reader.py","7cc88bde51670e704c364fd08910471fc1dc4de96fb39380d97310b53dd2d0cb")):
            inputs.bind(REFERENCE/"tests/original35_half_grad_factory_control"/name,want)
        from original35_half_grad_factory_control import native,reader
        need(Path(native.__file__).resolve()==REFERENCE/"tests/original35_half_grad_factory_control/native.py"
             and Path(reader.__file__).resolve()==REFERENCE/"tests/original35_half_grad_factory_control/reader.py",
             "exact actual independently observed companion source paths")
        return native,reader
    finally:sys.path[:]=before
def admit(build,inputs):
    proof=original_sources(inputs);native,reader=companion(inputs)
    source=native.admit_source(Path(build)/"runtime.hepta",inputs)
    need(source["source_sha256"]==SOURCE and source["native_sha256"]==IMAGE,"same whole actual b689 source")
    return dict(status="PASS_COMPLETE_EXPLICIT_HALF_FACTORY_SOURCE_ONLY",consumer_inverse=proof,constructor_source=source,
                native_executed=False,Torch_executed=False)
def read_reference(inputs):
    original_sources(inputs);native,reader=companion(inputs)
    return reader.read_locator(REFERENCE,inputs)
def compare(n,row,source,result,generator,request,reference):
    need(row["index"]in(369,370),"only two original Half factory slots")
    # The companion was fully bound by the required read_reference path.
    from original35_half_grad_factory_control import native
    return native.compare(n,row,source,result,generator,request,reference,"half_neg")
def qualify(reference,records,build,inputs):
    source=admit(build,inputs)
    need([r["original_case_index"]for r in records]==[369,370],"both exact original factory slots replayed in order")
    for row,dtype in zip(records,(5,6)):
        need(row["native_dtype"]==dtype and row["actual_status"]==0 and row["original_expected_status"]==5
             and row["reference_sha256"]==reference["report_sha256"]
             and row["original_request_unchanged"]is True
             and row["complete_Tensor_Storage_Version_identity_and_release_checked"]is True
             and row["actual_gradient_absence_and_retain_flag_checked"]is True
             and row["original_refusal_counted_as_pass"]is False,"complete admitted constructor observation")
    return dict(cases=2,original_case_indices=[369,370],records=records,source_proof=source,
                reference_sha256=reference["report_sha256"],complete_original371_required=True,
                original46_controls_and_two_allocation_refusals_retained=True,
                backward_numerical_qualification=False)
