#!/usr/bin/env python3
"""Execute the entire unchanged original206 preparation on the admitted current image."""
import argparse,hashlib,json,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
PREPARER="6fcb3108c6176d491d6461e403ca7e23b65091de8be921fd725ac05a51159dd1"
PROFILE="e8b9db3ec4397f9d28134242ea7ee43056c16c2f213a31e5a131ea59ec54eb6a"
def need(ok,msg):
    if not ok:raise ValueError(msg)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for n in("repository","admission","validation-source","output","audit-output"):p.add_argument("--"+n,type=Path,required=True)
    p.add_argument("--expected-admission-sha256",required=True);a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and sys.version_info[:2]==(3,12),"unchanged isolated CPython3.12")
    repo=a.repository.resolve(strict=True);original_path=repo/"tools/current_runtime/successor_admission/prepare_execution.py";original_raw=original_path.read_bytes()
    need(pin(original_raw)==dict(bytes=29220,sha256=PREPARER)and original_raw==(HERE/"basis-prepare_execution.py").read_bytes(),"entire original preparation code remains exact")
    path=repo/"tools/current_runtime/successor_admission/prepare_execution_routes_v1.py";raw=path.read_bytes()
    need(raw==(HERE/"prepare_execution_routes_v1.py").read_bytes()and pin(raw)==dict(bytes=30648,sha256="c5e35860db0bc3624bcd028a90601bd6867d574c72a0bb812100e0423c4262e3"),"entire header-derived physical preparer")
    for fname in("transition_envelope_v1.py","transition_current3836_v1.py","hook_discovery3836_v1.py"):
        need((repo/"tools/current_runtime/successor_admission"/fname).read_bytes()==(HERE/fname).read_bytes(),"whole physically staged header reader")
    profile=repo/"tools/current_runtime/successor_admission/profile.py";profile_raw=profile.read_bytes()
    need(pin(profile_raw)["sha256"]==PROFILE,"complete current profile code")
    admission=a.admission.resolve(strict=True);ar=admission.read_bytes()
    need(pin(ar)["sha256"]==a.expected_admission_sha256,"entire actual admission")
    prior=json.loads(ar);need(prior["status"]=="PASS_TWO_COLD_BUILD_AND_SOURCE_ADMISSION_ONLY"and prior["numerical_qualification_transferred"]is False,"current actual physical admission only")
    audit=dict(process_attempts=[],Torch_import_attempts=0)
    expected=["git","ls-files","-z","--","tools","tests","compatibility","validation"]
    def hook(event,args):
        if event=="import"and args and(str(args[0])=="torch"or str(args[0]).startswith("torch.")):
            audit["Torch_import_attempts"]+=1;raise RuntimeError("source preparation cannot import Torch")
        if event.startswith("subprocess"):
            if event!="subprocess.Popen":raise RuntimeError("unregistered source preparation subprocess")
            argv=list(args[1]);cwd=Path(args[2]).resolve(strict=True)if args[2]else Path.cwd()
            audit["process_attempts"].append(dict(event=event,argv=argv,cwd=str(cwd)))
            need(argv==expected and cwd==repo,"only the unchanged original read-only Git inventory command")
        if event in("os.system","os.posix_spawn","os.fork","os.forkpty"):raise RuntimeError("unregistered source preparation process")
    sys.addaudithook(hook)
    original=types.ModuleType("retained800_complete_original206");original.__file__=str(original_path)
    exec(compile(original_raw,str(original_path),"exec",dont_inherit=True,optimize=0),original.__dict__)
    adapter_path=repo/"tools/current_runtime/successor_admission/transition_envelope_v1.py"
    adapter=types.ModuleType("retained800_full_header_controls");adapter.__file__=str(adapter_path)
    exec(compile(adapter_path.read_bytes(),str(adapter_path),"exec",dont_inherit=True,optimize=0),adapter.__dict__)
    reader_path=repo/"tools/current_runtime/canonical933_admission/transition.py";reader_raw=reader_path.read_bytes()
    need(reader_raw==(HERE/"basis-transition.py").read_bytes(),"the complete original transition reader remains unchanged")
    canonical=(repo/"tools/current_runtime/source/runtime.hepta").read_bytes()
    candidate=(Path(prior["profile"]["build_directory"])/"runtime.hepta").read_bytes()
    header_controls=adapter.verify(reader_raw,canonical,candidate,prior["profile"],original.source_transition)
    need(len(header_controls["controls"])==10,"all original and current header refusal controls")
    with (a.audit_output.parent/"header-controls.json").open("xb")as f:f.write(enc(header_controls))
    m=types.ModuleType("retained800_unchanged_original206_preparation");m.__file__=str(path);sys.modules[m.__name__]=m
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
    result=m.prepare(admission,a.expected_admission_sha256,a.output,a.validation_source)
    need(result["status"]=="PREPARED_ALL206_SOURCE_INVERSES_ONLY"and result["original_files"]==result["whole_file_inverse_files"]==206
         and result["original_groups"]==35 and result["original_cases"]==16365 and result["additional_f64_cases"]==1124
         and result["additional_f64_sessions"]==1175 and result["functions"]==3632 and result["units"]==31,"all complete unchanged source and numerical denominators")
    need(result["fixed_validation_files"]==2829 and result["fixed_validation_bytes"]==708963896,"the entire unchanged validation inventory")
    need(len(audit["process_attempts"])==1 and audit["Torch_import_attempts"]==0,"actual source-only process audit")
    need(path.read_bytes()==raw and original_path.read_bytes()==original_raw and reader_path.read_bytes()==reader_raw and profile.read_bytes()==profile_raw and admission.read_bytes()==ar,"whole original and header-derived sources and admission remain unchanged")
    report=dict(status="PASS_ACTUAL_ORIGINAL206_PREPARATION_WITH_HEADER_AND_HOOK_DISCOVERY_ONLY",preparation=pin((a.output/"preparation.json").read_bytes()),original_preparer=pin(original_raw),derived_preparer=pin(raw),header_controls=pin((a.audit_output.parent/"header-controls.json").read_bytes()),current_admission=pin(ar),audit=audit,original_files=206,original35_groups=35,original35_cases=16365,mandatory_f64_cases=1124,mandatory_f64_sessions=1175,validation_files=2829,validation_bytes=708963896,native_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
    with a.audit_output.open("xb")as f:f.write(enc(report))
    print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()

