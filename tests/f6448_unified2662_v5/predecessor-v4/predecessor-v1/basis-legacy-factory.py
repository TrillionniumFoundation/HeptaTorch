"""Explicit actual2019 admission around unchanged original Half/F64 fixture gates.

The old800 source chain runs against a separately named historical repository.
It never sees or admits the current ELF. Actual build admission uses the complete
current117-artifact reader. Owner changes are the original two profile count
guards and the explicit source/image namespace, with a whole source inverse.
"""
import hashlib,importlib.util,json,stat,types
from pathlib import Path
SOURCE="0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
IMAGE="babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c"
HISTORICAL="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
FACTORY_SHA="16fc0df715400049a09cd38a00122d1f0eeb40c2a0fa5b74467dc281100d61b9"
PROFILE_SHA="566dddd2c038a5228df44a034211c61a59012a8094dd091e03c3a298f43ed640"
SOURCE_BINDING_SHA="e1b55e4bf3d2e134b5cd57c18076e82e8eb880cf4974729edc6a8d4db5a2d14b"
HISTORICAL_PROFILE_SHA="f4be6d41c29659c3132f1f64014ad9d8ebcf612db3a9cb556ee5ddd178a540b6"
def need(ok,message):
    if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def load(path,pin,name,bind):
    raw=bind(path,pin);module=types.ModuleType(name);module.__file__=str(path)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    need(bind(path,pin)==raw,"complete immutable admission source")
    return module
def rows(inputs):
    return inputs.records if hasattr(inputs,"records") else inputs.rows
def regular(path):
    path=Path(path);a=path.lstat()
    need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not path.is_symlink(),"ordinary single-link source")
    raw=path.read_bytes();b=path.lstat()
    need(all(getattr(a,k)==getattr(b,k)for k in("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),
         "stable whole admission source")
    return raw

def current_adapter_type(original_type,bridge,repository,extension_files,kind):
    repository=Path(repository).resolve(strict=True)
    need(kind in("half","f64"),"only the two original fixture families")
    context_path=repository/"tests/common2019_dtype_fixture_adapter_v1/context.json"
    context_raw=regular(context_path);context=json.loads(context_raw)
    need(set(context)=={"schema","historical_repository","build_directory","build_sha256"}
         and context["schema"]=="heptatorch.current2019.dtype-fixture.context.v1",
         "explicit actual and historical source context")
    historical=Path(context["historical_repository"]).resolve(strict=True)
    build_directory=Path(context["build_directory"]).resolve(strict=True)
    need(historical!=repository and not historical.is_relative_to(repository)
         and not repository.is_relative_to(historical),"separate historical source-only repository")
    helper_path=repository/"tests/current_runtime_f64_fixtures.py"
    helper_raw=regular(helper_path)
    need(sha(helper_raw)==FACTORY_SHA,"unchanged full original800 fixture factory")
    helper=types.ModuleType("dtype_fixture_unchanged_original800_factory");helper.__file__=str(helper_path)
    exec(compile(helper_raw,str(helper_path),"exec",dont_inherit=True,optimize=0),helper.__dict__)
    Legacy=helper.current_adapter_type(original_type,bridge,historical,extension_files,kind)
    frozen_source=bridge.SOURCE
    old_main=Legacy.current_main
    new_globals=dict(old_main.__globals__,CURRENT_SOURCE=SOURCE,CURRENT_IMAGE=IMAGE)
    actual_main=types.FunctionType(old_main.__code__,new_globals,old_main.__name__,
                                  old_main.__defaults__,old_main.__closure__)
    actual_main.__kwdefaults__=old_main.__kwdefaults__
    need(actual_main.__code__ is old_main.__code__ and actual_main.__closure__==old_main.__closure__,
         "whole original main-adapter code and closure retained")
    class Actual2019Adapter(Legacy):
        def bind_package(self,inputs):
            digest=super().bind_package(inputs)
            inputs.bind(Path(__file__).resolve())
            inputs.bind(helper_path,FACTORY_SHA)
            need(inputs.bind(context_path)==context_raw,"complete frozen source context")
            inputs.bind(repository/"tests/common2019_dtype_fixture_adapter_v1/source_binding.py",SOURCE_BINDING_SHA)
            return digest

        def candidate_admission(self,directory,inputs):
            need(Path(directory).resolve(strict=True)==repository,"the actual native source repository")
            need(inputs.bind(context_path)==context_raw,"whole current/historical context unchanged")
            inputs.bind(helper_path,FACTORY_SHA)
            inputs.bind(historical/"tools/current_runtime/qualification.py",HISTORICAL_PROFILE_SHA)
            proof=load(repository/"tests/common2019_dtype_fixture_adapter_v1/source_binding.py",
                       SOURCE_BINDING_SHA,"dtype_fixture_whole_current_relation",inputs.bind)
            baseline,relation=proof.restore(inputs.bind(build_directory/"runtime.hepta",SOURCE),inputs.bind)
            need(baseline==inputs.bind(historical/"tools/current_runtime/source/runtime.hepta",HISTORICAL)
                 ==inputs.bind(repository/"tools/current_runtime/source/runtime.hepta",HISTORICAL),
                 "the exact historical800 source is only an inverse input")
            # Every original800->775->...->736->producer check executes unchanged
            # against the explicitly historical source tree. No ELF is admitted here.
            prior=super().candidate_admission(historical,inputs)
            need(prior["source_sha256"]==HISTORICAL and prior["functions"]==800
                 and prior["native_executed"] is False and prior["Torch_executed"] is False,
                 "historical source-only chain remains explicitly labelled800")
            profile=load(repository/"tools/current_runtime/qualification.py",PROFILE_SHA,
                         "dtype_fixture_actual_complete2019",inputs.bind)
            need(profile.ROOT==repository and profile.SOURCE==SOURCE and profile.IMAGE==IMAGE
                 and profile.FUNCTIONS==2019 and profile.UNITS==37,
                 "independent current full-image admission")
            self.repository,self.profile=repository,profile
            return dict(schema="heptatorch.current2019."+kind+".explicit-source-admission.v1",
                source_sha256=SOURCE,native_sha256=IMAGE,functions=2019,units=37,
                actual_current_relation=relation,historical800_source_only_admission=prior,
                historical_repository=str(historical),actual_repository=str(repository),
                original800_factory_source_sha256=FACTORY_SHA,
                original_full_historical_source_inverses_executed=True,
                historical_source_is_executable_or_current_build=False,
                original_owner_source_sha256=bridge.OWNER,
                exact_owner_profile_count_guards_changed=2,owner_profile_functions=[736,2019],
                original_owner_structural_predicates_changed=False,
                original_main_adapter_code_object_and_closure_unchanged=True,
                explicit_main_identity_globals=dict(SOURCE=SOURCE,IMAGE=IMAGE),
                original_reference_namespace_unchanged=True,
                prior_numeric_or_native_PASS_transferred=False,native_executed=False,Torch_executed=False)

        def cold_admission(self,directory,image_sha,report_sha,*args):
            need(len(args)==(1 if kind=="f64"else 2),"original cold argument shape")
            inputs=args[-1]
            need(self.repository==repository and self.profile is not None,"actual source admission precedes cold admission")
            if kind=="half":need(Path(args[0]).resolve(strict=True)==repository,"same actual Half repository")
            directory=Path(directory).resolve(strict=True)
            need(directory==build_directory and image_sha==IMAGE and report_sha==context["build_sha256"],
                 "the independently named actual current build")
            physical={}
            def bound(path,expected=None):
                raw=inputs.bind(path,expected);key=str(Path(path).resolve(strict=True))
                physical[key]=dict(rows(inputs)[key]);return raw
            built,complete=self.profile.complete_binding(directory,bound,report_sha)
            # The full reader separately proves all external inputs/ancestors.
            # Retain each actual native artifact in the original Inputs recheck.
            artifacts=complete["complete_native_artifacts"]["artifacts"]
            need(type(artifacts) is dict and len(artifacts)==117,
                 "the independent reader names every actual native artifact")
            actual_files={str(p.relative_to(directory)):p for p in directory.rglob("*")if p.is_file()}
            need(set(actual_files)==set(artifacts)|{"build.json","manifest.json"}and
                 not ({"build.json","manifest.json"}&set(artifacts))and len(actual_files)==119,
                 "exact119 native files: all117 artifacts plus build and manifest reports")
            expected=dict(artifacts)
            expected["build.json"]=complete["complete_native_artifacts"]["build_report"]
            expected["manifest.json"]=complete["complete_native_artifacts"]["manifest"]
            need(expected["build.json"]["sha256"]==report_sha,
                 "the exact two native report identities are independently admitted")
            for name,path in sorted(actual_files.items()):
                row=expected[name]
                need(set(row)=={"bytes","sha256"},"exact native artifact/report identity schema")
                raw=bound(path,row["sha256"])
                need(len(raw)==row["bytes"],"whole bytes of every named artifact and both reports")
            need(built["source_sha256"]==SOURCE and built["native_sha256"]==IMAGE
                 and built["functions"]==2019 and len(built["units"])==37
                 and len(complete["complete_native_artifacts"]["artifacts"])==117,
                 "full current build and complete independent117 artifact admission")
            return dict(schema="heptatorch.current2019."+kind+".complete-cold-admission.v1",
                status="PASS_BUILD_ADMISSION_ONLY",source_sha256=SOURCE,native_sha256=IMAGE,
                build_sha256=report_sha,functions=2019,units=37,
                physical_inputs=len(physical),files=physical,complete_build_binding=complete,
                all_actual117_artifacts_in_original_input_recheck=True,
                exact_native_directory_files=119,artifact_files=117,
                separate_native_report_files=["build.json","manifest.json"],
                all_external_build_inputs_and_complete_ancestry_rechecked=True,
                original73_input_historical_cold_gate_not_relabelled=True,
                historical_fixed_build_receipt_used=False,runtime_qualification_inferred=False,
                native_executed_by_admission=False,Torch_executed_by_admission=False)

        def make_owner(self,candidate_directory,image_sha,inputs):
            need(Path(candidate_directory).resolve(strict=True)==repository
                 and self.repository==repository and image_sha==IMAGE,
                 "original complete Owner bound to actual admitted image")
            path=bridge.HERE/"owner736.py";original=inputs.bind(path,bridge.OWNER)
            guards=(
                b'    need(type(functions) is int and functions == 736, "sum02-actual-function-count-required")\n',
                b'    need(source_sha256 == F64_SOURCE_SHA256 and functions == 736,\n'
                b'         "f64-source-candidate-profile-required")\n')
            need(original.count(b"functions == 736")==2 and b"functions == 2019"not in original,
                 "exact two original profile guards")
            current=original;changes=[]
            for before in guards:
                after=before.replace(b"functions == 736",b"functions == 2019")
                need(current.count(before)==1 and after not in current,"one complete original profile guard")
                current=current.replace(before,after,1);changes.append((before,after))
            restored=current
            for before,after in reversed(changes):
                need(restored.count(after)==1,"one inverse profile guard");restored=restored.replace(after,before,1)
            need(restored==original,"whole original Owner source inverse")
            owner=types.ModuleType(kind+"_complete_original_owner_actual2019");owner.__file__=str(path)
            exec(compile(current,str(path),"exec",dont_inherit=True,optimize=0),owner.__dict__)
            need(owner.F64_SOURCE_SHA256==frozen_source and owner.SOURCE is None and owner.IMAGE is None,
                 "unbound original complete Owner identity namespace")
            owner.F64_SOURCE_SHA256=SOURCE;owner.bind_profile(SOURCE,IMAGE,2019)
            return owner

        def current_main(self):
            return actual_main(self)
    return Actual2019Adapter
