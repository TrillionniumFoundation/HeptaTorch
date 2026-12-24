"""Complete isolated public package stager with an explicit current native boundary.

The default rejects before arguments. The authorized API requires whole final
canonical SOURCE, the current common build, and all original dtype custody.
Every original26-role staging, import and cleanup body remains retained.
"""
HELD_REASON = "HELD: current logical/tracked canonical SOURCE, whole reports, two-cold build and native admission are required"
if __name__ == "__main__":
    raise RuntimeError(HELD_REASON)

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path, PurePosixPath
import sys
import traceback
import types

PREFIX = "continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/complete-program-table-repair-v1/"
CURRENT_ACTIVATION = json.loads(r'''{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/native-admission-v1/activation_guard.py","blob_sha":"7c66722e130a8bdc28ec499de643fb4f1b91290b","bytes":30943,"sha256":"0a13d9d2127e06db6b9ad6214669168f6597d56135565b85e4703a2cfd2b69e8"}''')
PARENT_DRIVER = json.loads(r'''{"path":"continuation/f64_mean_avx2_order_union_v1/public-native-qualification-v1/driver.py","blob_sha":"541787e82e4103c3467fb2c28f5e7843780e2551","bytes":108657,"sha256":"20a88f1a5d5d0bba74e8b5cb329a276aba307efb76e94ba3572b8e130cf591e2"}''')

def need(value,message):
    if not value:
        raise ValueError("tensor frontend reference: "+message)


def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest())


def fixed(root,pin):
    path=(root/pin["path"]).absolute()
    need(path.resolve(strict=True)==path and path.is_file() and not path.is_symlink(),"canonical fixed source")
    raw=path.read_bytes()
    need(identity(raw)=={k:pin[k] for k in ("bytes","sha256","blob_sha")},"whole fixed source "+pin["path"])
    need(path.read_bytes()==raw,"whole stable source")
    return path,raw


def module(root,pin,name,register=False):
    path,raw=fixed(root,pin)
    need(name not in sys.modules,"fresh source module")
    value=types.ModuleType(name)
    value.__file__=str(path)
    if register:
        sys.modules[name]=value
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
    need(path.read_bytes()==raw,"whole imported source unchanged")
    return value


def complete_error(error):
    return dict(type_module=type(error).__module__,type=type(error).__name__,
        message=str(error),traceback="".join(traceback.format_exception(error)),
        notes=list(getattr(error,"__notes__",[])))


def fresh(path):
    path=path.absolute()
    need(path.resolve()==path and not path.exists(),"fresh canonical output")
    path.mkdir(parents=True)
    return path


def decode(raw):
    def pairs(items):
        result={}
        for key,value in items:
            need(key not in result,"no duplicate JSON key")
            result[key]=value
        return result
    return json.loads(raw,object_pairs_hook=pairs,
        parse_constant=lambda value: (_ for _ in ()).throw(ValueError("nonfinite JSON "+value)))


def dtype_inputs(base,env,root,I,args):
    legacy=args.dtype_package.absolute()
    need(legacy.resolve(strict=True)==legacy and legacy.is_dir()
         and legacy!=root,"canonical actual original dtype package")
    P=decode(fixed(root,I["public_contract"])[1])
    for name,wanted in P["complete_original_dtype_files"].items():
        raw,fact=base.whole(root/name,wanted)
        env["inputs"].bind(root/name,fact["identity"])
    old=module(root,I["dtype_common"],"typed_permute_original_complete_dtype_context")
    ctx=old.context(legacy,args.dtype_installation.absolute())
    before={name:base.whole(legacy/name,row["identity"])[1]
            for name,row in ctx["installation"]["installed_package"].items()}
    need(set(before)=={"heptatorch/__init__.py","heptatorch/values.py",
         "heptatorch/profiles/dtype-spec.json","heptatorch/profiles/public_dtype_object_v1.json"},
         "all four complete original installed dtype files")
    raw,fact=base.whole(args.dtype_qualification.absolute())
    pure=decode(raw)
    need(pure["schema"]=="heptatorch.public.dtype-complete-readback.v1"
         and pure["status"]=="PASS_COMPLETE_ORIGINAL_DTYPE_PUBLIC_ENTRY_TWO_COLD_AND_SCOPED_PICKLE_READBACK"
         and pure["actual_public_entry_receipts_received"] is True
         and pure["all_original_semantic_assertions_retained"] is True
         and pure["all_complete_inputs_unchanged"] is True,
         "complete unchanged original public dtype qualification")
    wanted=dict(actual_public_argument_rows=60372,actual_property_observations=658,
        actual_object_controls=2504,actual_surviving_owner_modes=8,
        actual_pickle_value_protocol_pairs=684,actual_pickle_type_protocol_pairs=12)
    need(all(pure["complete_two_cold_join"][k]==v for k,v in wanted.items()),
         "all original dtype and lifetime populations")
    for path,pin in pure["inputs"].items():
        ctx["inputs"].read(path,pin)
    producer=pure["original_producer"]
    producer_raw,producer_fact=base.whole(producer["path"],producer)
    need(decode(producer_raw)["complete_two_cold_join"]==pure["complete_two_cold_join"],
         "whole original six-process dtype producer")
    dtype_inputs_after=old.finish(ctx)
    installation_raw,installation_fact=base.whole(args.dtype_installation.absolute())
    need(decode(installation_raw)==ctx["installation"],"whole original dtype installation return")
    for p,f in [(args.dtype_installation.absolute(),installation_fact),
                (args.dtype_qualification.absolute(),fact),
                (Path(producer["path"]),producer_fact)]:
        env["inputs"].bind(p,f["identity"])
    for name,f in before.items():
        env["inputs"].bind(legacy/name,f["identity"])
    cold=[row["directory"] for row in ctx["installation"]["cold"]]
    need(len(cold)==2 and len(set(cold))==2
         and all(Path(p).resolve(strict=True)==Path(p) and Path(p).is_dir() for p in cold),
         "both independent original qualified dtype cold directories")
    result=dict(original_package_root=str(legacy),dtype_runtime_directories=cold,
        complete_original_dtype_join=pure["complete_two_cold_join"],
        complete_original_dtype_input_readback=dtype_inputs_after,
        original_four_files=before,installation=installation_fact,
        qualification=fact,producer=producer_fact,
        dtype_source_or_qualification_changed=False)
    return legacy,before,result


def import_candidate_modules(base, I, copied, original, after, registered):
    need(type(registered) is dict and not registered,
         "fresh mutable cleanup map before any actual candidate module import")
    native_path = copied / "heptatorch/tensors.py"
    values_path = original / "heptatorch/values.py"
    values_raw, unused = base.whole(values_path)
    need(identity(values_raw) == {key: I["values_source"][key]
                                 for key in ("bytes", "sha256", "blob_sha")}
         and base.whole(copied / "heptatorch/values.py")[0] == values_raw
         and base.whole(native_path)[0] == after,
         "whole real copied runtime and original canonical values dependency")
    prefix = "heptatorch"
    need(not any(name in (prefix, "heptatorch_optimizer") or name.startswith(prefix + ".") for name in sys.modules),
         "fresh entire candidate namespace before importing real package sources")
    try:
        package_spec = importlib.util.spec_from_file_location(
            prefix, copied / "heptatorch/__init__.py",
            submodule_search_locations=[str(copied / "heptatorch")])
        need(package_spec is not None and package_spec.loader is not None, "actual installed package spec")
        package = importlib.util.module_from_spec(package_spec)
        sys.modules[prefix] = package
        values_spec = importlib.util.spec_from_file_location(prefix + ".values", values_path)
        need(values_spec is not None and values_spec.loader is not None, "actual original values module spec")
        values = importlib.util.module_from_spec(values_spec)
        sys.modules[values.__name__] = values
        package.values = values
        exec(compile(values_raw, str(values_path), "exec", dont_inherit=True, optimize=0), values.__dict__)
        tensors_spec = importlib.util.spec_from_file_location(prefix + ".tensors", native_path)
        need(tensors_spec is not None and tensors_spec.loader is not None, "actual copied tensors module spec")
        tensors = importlib.util.module_from_spec(tensors_spec)
        sys.modules[tensors.__name__] = tensors
        package.tensors = tensors
        exec(compile(after, str(native_path), "exec", dont_inherit=True, optimize=0), tensors.__dict__)
        need(tensors._values is values and Path(values.__file__) == values_path
             and values._ROOT == original,
             "actual original qualified values path and runtime dependency namespace")
        return tensors
    finally:
        registered.update({name: value for name, value in tuple(sys.modules.items())
                           if name in (prefix, "heptatorch_optimizer") or name.startswith(prefix + ".")})



def remove_candidate_modules(registered):
    need(type(registered) is dict, "real mutable imported namespace map")
    if not registered:
        return []
    prefix = "heptatorch"
    current = {name: value for name, value in tuple(sys.modules.items())
               if name in (prefix, "heptatorch_optimizer") or name.startswith(prefix + ".")}
    mismatch = [name for name, value in registered.items() if current.get(name) is not value]
    names = sorted(current, key=lambda name: (name.count("."), name), reverse=True)
    for name in names:
        del sys.modules[name]
    need(not any(name in (prefix, "heptatorch_optimizer") or name.startswith(prefix + ".") for name in sys.modules),
         "complete actual candidate namespace removed including initializer relative imports")
    need(not mismatch, "all imported candidate module objects remained unchanged until cleanup")
    return names


def execute_public_package(base, root, I, tensors, registered, binder, report, *, canonical_source_context=None):
    if canonical_source_context is None:
        raise RuntimeError(HELD_REASON)
    current_activation = require_native_context(root, I, canonical_source_context)
    report["complete_current_native_prerequisite"] = current_activation
    copied = Path(tensors.__file__).parents[1]
    before_path = list(sys.path)
    primary = None
    try:
        need(tensors.__package__ == "heptatorch"
             and "heptatorch_optimizer" not in sys.modules,
             "the real installed package namespace and a fresh actual optimizer bridge")
        sys.path.insert(0, str(copied))
        package = binder.execute_public_initializer(
            base, tensors, registered, I["programs"]["initializer"], report)
        P = decode(fixed(root, I["public_contract"])[1])
        complete = {}
        for name, value in tuple(sys.modules.items()):
            if name in ("heptatorch", "heptatorch_optimizer") or name.startswith("heptatorch."):
                registered[name] = value
                path = Path(value.__file__)
                if name == "heptatorch.values":
                    expected = I["values_source"]
                    need(value is tensors._values, "the actual original qualified values module")
                else:
                    relative = path.relative_to(copied).as_posix()
                    expected = (I["programs"]["runtime_candidate"] if relative == "heptatorch/tensors.py"
                                else I["programs"]["initializer"] if relative == "heptatorch/__init__.py"
                                else I["programs"]["logical_reductions"] if relative == "heptatorch/logical_reductions.py"
                                else P["installed_package"][relative])
                raw, fact = base.whole(path)
                need(identity(raw) == {key: expected[key] for key in ("bytes", "sha256", "blob_sha")},
                     "whole original relative or absolute public import " + name)
                complete[name] = dict(path=str(path), source=expected, file=fact)
        report["complete_public_imports"] = complete
        need("heptatorch_optimizer" in complete
             and "heptatorch._optimizer" in complete
             and package.optim.SGD is sys.modules["heptatorch_optimizer"].SGD
             and sys.modules["heptatorch._optimizer.owned"].Tensor is tensors.Tensor
             and sys.modules["heptatorch._optimizer.runtime"].Runtime is tensors.Runtime,
             "unchanged original absolute optimizer imports bind the actual candidate module objects")
        report["original_absolute_imports_executed"] = True
        return package
    except BaseException as error:
        primary = error
        report.setdefault("outer_import_errors", []).append(complete_error(error))
        raise
    finally:
        sys.path[:] = before_path
        registered.update({name: value for name, value in tuple(sys.modules.items())
                           if name in ("heptatorch", "heptatorch_optimizer")
                           or name.startswith("heptatorch.")})
        report["complete_import_namespace_names"] = sorted(registered)
        report["sys_path_restored"] = sys.path == before_path





def source_inputs(root, I):
    path = root / (PREFIX + "fixture-input.json")
    raw = path.read_bytes()
    pin = dict(path=PREFIX + "fixture-input.json", **identity(raw))
    need(decode(fixed(root, pin)[1]) == I
         and I["schema"] == "heptatorch.public-logical.complete-native-canonical-fixture.v1"
         and I["status"] == "PENDING_ACTUAL_SOURCE_AND_NATIVE"
         and I["actual_native"] is False and I["actual_Torch"] is False
         and I["old_image_qualification_transferred"] is False,
         "one complete canonical SOURCE fixture; no numerical qualification transferred")
    need(I["staging_parent_driver"] == PARENT_DRIVER, "entire fixed original staging parent")
    return pin, raw, I


def verify_component(root, I):
    unused, raw, S = source_inputs(root, I)
    verifier = module(root, S["programs"]["package_verifier"], "public4019_reductions_stage_verifier")
    return verifier.verify(S, lambda pin: fixed(root, pin)[1])




def require_native_context(root, I, canonical_source_context):
    if canonical_source_context is None:
        raise RuntimeError(HELD_REASON)
    need(I["current_native_activation"] == CURRENT_ACTIVATION,
         "one exact final native activation program")
    activation = module(root, CURRENT_ACTIVATION, "logical_complete_actual_native_context")
    result = activation.require_current_native_context(canonical_source_context)
    need(result["canonical_fixture"] == source_inputs(root, I)[0]
         and result["context"]["roots"]["canonical"] == str(root)
         and result["current_final_programs"] == I["programs"]
         and result["composition"]["common_build_fixture"] == I["common_build_fixture"]
         and result["reference_child_only"] is False,
         "complete actual same-job source and build for this exact staged Runtime")
    return result


def stage_candidate(base,env,root,I,args,output, *, canonical_source_context=None):
    if canonical_source_context is None:
        raise RuntimeError(HELD_REASON)
    current_activation = require_native_context(root, I, canonical_source_context)
    component,before,candidate=verify_component(root,I)
    legacy,dtype_files,dtype_receipt=dtype_inputs(base,env,root,I,args)
    need([str(args.dtype_a.absolute()), str(args.dtype_b.absolute())] == dtype_receipt["dtype_runtime_directories"],
         "both explicit original dtype cold arguments equal the complete qualified installation")
    destination=fresh(output/"candidate-package")
    P=decode(fixed(root,I["public_contract"])[1])
    planned={}
    for relative,fact in dtype_files.items():
        raw,again=base.whole(legacy/relative,fact["identity"])
        need(again==fact,"all original qualified dtype package bytes unchanged")
        planned[relative]=(raw,fact,None)
    for relative,pin in P["installed_package"].items():
        source,raw=fixed(root,pin)
        fact=base.whole(source)[1]
        env["inputs"].bind(source,fact["identity"])
        if relative=="heptatorch/tensors.py":
            need(raw==before,"entire canonical Runtime is the exact loading predecessor")
            raw=candidate
        elif relative=="heptatorch/__init__.py":
            need(identity(raw)=={k:I["public_binding"]["initializer_before"][k]
                                  for k in ("bytes","sha256","blob_sha")},
                 "complete original initializer is the exact public export predecessor")
            raw=fixed(root,I["programs"]["initializer"])[1]
        planned[relative]=(raw,fact,pin)
    need(len(P["installed_package"])==23 and len(planned)==26,
         "23 whole original Tensor package roles and the three other dtype files")
    rows=[]
    for relative,(raw,source_fact,pin) in sorted(planned.items()):
        rel=PurePosixPath(relative)
        need(not rel.is_absolute() and ".." not in rel.parts,"exact source-owned package path")
        target=destination/rel
        chosen=base.write_bytes(target,raw)
        original,again=base.whole(source_fact["path"],source_fact["identity"])
        need(again==source_fact,"all original source files unchanged while staged")
        changed=original!=raw
        need(changed==(relative in ("heptatorch/tensors.py","heptatorch/__init__.py")),
             "exactly the complete runtime and initializer public composition changes")
        rows.append(dict(relative=relative,source_pin=pin,complete_before=source_fact,
            complete_after=chosen,changed=changed,
            original_identity=identity(original),candidate_identity=identity(raw)))
    pending=decode(base.whole(destination/"heptatorch/profiles/training-runtime.json")[0])
    need(pending["activation"] is None and pending["native"] is None,
         "the old image profile remains its exact source-owned pending template")
    qualifier_pin=I["programs"]["qualifier"]
    qualifier_raw=fixed(root,qualifier_pin)[1]
    contract=I["profile_contract"]
    qualifier_relative="heptatorch/"+contract["qualifier_filename"]
    verifier_relative="heptatorch/"+contract["verifier_filename"]
    profile_relative="heptatorch/"+contract["filename"]
    qualifier_fact=base.write_bytes(destination/qualifier_relative,qualifier_raw)
    verifier_pin=I["programs"]["package_verifier"]
    verifier_raw=fixed(root,verifier_pin)[1]
    verifier_fact=base.write_bytes(destination/verifier_relative,verifier_raw)
    functional_pin=I["programs"]["logical_reductions"]
    functional_raw=fixed(root,functional_pin)[1]
    functional_relative="heptatorch/logical_reductions.py"
    functional_fact=base.write_bytes(destination/functional_relative,functional_raw)
    native_repository=args.native_repository.absolute()
    build=args.build.absolute()
    source=args.source.absolute()
    base_source=args.base_source.absolute()
    original_native=args.original_native.absolute()
    actual_build = current_activation["current_common_build"]
    need(str(native_repository) == actual_build["native_repository"]
         and str(build) == actual_build["build_root"]
         and str(source) == actual_build["source"] and str(base_source) == actual_build["base_source"]
         and str(original_native) == actual_build["original_native_contract"]["path"]
         and args.active_native_sha256 == actual_build["active_native_sha256"],
         "all five explicit native build arguments equal the complete current prerequisite")
    for path in (native_repository,build,source,base_source):
        need(path.resolve(strict=True)==path and path.is_dir(),"canonical candidate execution input directory")
    need(native_repository!=root and original_native.resolve(strict=True)==original_native,
         "separate immutable producer and original active source checkout")
    original_raw,original_fact=base.whole(original_native,I["base_native"])
    env["inputs"].bind(original_native,original_fact["identity"])
    active_raw,active_fact=base.whole(native_repository/I["base_native"]["path"])
    need(hashlib.sha256(active_raw).hexdigest()==args.active_native_sha256,
         "whole same-execution active baseline SOURCE contract")
    active=decode(active_raw)
    original=decode(original_raw)
    allowed={"native_execution_enabled","status","actual_source_qualification"}
    need({k:v for k,v in active.items() if k not in allowed}
         == {k:v for k,v in original.items() if k not in allowed},
         "exact three-field baseline SOURCE activation before isolated candidate loading")
    env["inputs"].bind(native_repository/I["base_native"]["path"],active_fact["identity"])
    expected=decode(fixed(root,I["source_construction"])[1])
    build_raw,build_fact=base.whole(build/"build/result.json")
    built=decode(build_raw)
    fixture_pin,fixture_raw,canonical_source=source_inputs(root,I)
    build_fixture_raw=fixed(root,I["common_build_fixture"])[1]
    build_fixture_pin={k:I["common_build_fixture"][k] for k in ("bytes","sha256")}
    need(decode(fixture_raw)==canonical_source
         and built["schema"]=="heptatorch.public-logical-reductions.tracked-common.actual-build.v1"
         and built["status"]=="PASS_LOGICAL_TRACKED_COMMON_OWNER_TWO_COLD_AND_ORIGINAL_PROBE_PREPARATION"
         and built["fixture_input"]==build_fixture_pin
         and built["candidate_source"]==expected["candidate_source"]
         and built["actual_cold_processes"]==130 and len(built["cold"])==2
         and built["cold"][0]["image"]==built["cold"][1]["image"]==built["image"]
         and built["error"] is None
         and built["historical_native_qualification_transferred"] is False
         and built["native_application_executed"] is False
         and built["original_production_owners_unchanged"] is False
         and built["exact_owner_successor_verified"] is True
         and built["owner_component"]==I["owner_component"]
         and built["all63_predecessor_non_owner_units_unchanged"] is True,
         "whole same-execution candidate two-cold build, no inherited numerical qualification")
    env["inputs"].bind(build/"build/result.json",build_fact["identity"])
    profile=dict(schema=contract["schema"],
        status=contract["status"],
        fixture=fixture_pin,native_repository=str(native_repository),build=str(build),
        source_directory=str(source),base_source_directory=str(base_source),
        original_native_contract=str(original_native),active_native_sha256=args.active_native_sha256,
        dtype_runtime_directories=dtype_receipt["dtype_runtime_directories"],
        source=expected["candidate_source"],native=built["image"],
        complete_build_report=build_fact["identity"],old_image_qualification_transferred=False,
        canonical_source_context=decode(json.dumps(canonical_source_context)))
    profile_fact=base.write(destination/profile_relative,profile)
    added=[dict(relative=qualifier_relative,source_pin=qualifier_pin,
                complete_after=qualifier_fact),
           dict(relative=verifier_relative,source_pin=verifier_pin,
                complete_after=verifier_fact),
           dict(relative=profile_relative,source_pin=None,
                complete_after=profile_fact),
           dict(relative=functional_relative,source_pin=functional_pin,
                complete_after=functional_fact)]
    need(len(rows)==26 and sum(r["changed"] for r in rows)==2,
         "whole isolated package census and exactly two changed original public files")
    for name,old_fact in dtype_files.items():
        need(base.whole(legacy/name,old_fact["identity"])[1]==old_fact,
             "the entire canonical original dtype package remains unchanged")
    result=dict(schema="heptatorch.public-logical.complete-isolated-public-source-package.v1",
        status="ISOLATED_CANDIDATE_PACKAGE_PENDING_INDEPENDENT_NATIVE_ADMISSION",
        original_package_root=str(legacy),candidate_package_root=str(destination),
        original_dtype_qualification=dtype_receipt,
        candidate=I["candidate"],component=I["component"],complete_files=rows,
        added_files=added,candidate_profile=profile,
        actual_values_module_path=str(legacy/"heptatorch/values.py"),
        canonical_installation_modified=False,original_Tensor_operations_changed=True,
        public_parent_routes_replayed=["public11","public_mean","native_union","public4019","f32_mean100","arg164","reductions_union","scalar_index","export_closed_native_union","composition_v2","integer_axis","integer_canonical","isfinite","predicate_extension","logical_reductions","tracked_metadata_owner"],
        public_source_fixture=fixture_pin,
        numerical_suite_executed=False,
        candidate_initializer=I["programs"]["initializer"],
        common_build_fixture=I["common_build_fixture"],
        candidate_installation_admitted=False,actual_native=False,
        complete_current_native_prerequisite=current_activation)
    need(require_native_context(root, I, canonical_source_context) == current_activation,
         "whole same-job source and build remain unchanged through all original staging")
    fact=base.write(output/"candidate-copy-manifest.json",result)
    return result,fact


def load_candidate(base,env,root,I,manifest_path,wanted_sha256,registered, *, canonical_source_context=None):
    if canonical_source_context is None:
        raise RuntimeError(HELD_REASON)
    current_activation = require_native_context(root, I, canonical_source_context)
    raw,fact=base.whole(manifest_path)
    need(hashlib.sha256(raw).hexdigest()==wanted_sha256,"complete caller candidate-copy manifest")
    env["inputs"].bind(manifest_path,fact["identity"])
    M=decode(raw)
    need(M["complete_current_native_prerequisite"] == current_activation,
         "actual whole prerequisite remains identical to the staged package manifest")
    need(M["schema"]=="heptatorch.public-logical.complete-isolated-public-source-package.v1"
         and M["status"]=="ISOLATED_CANDIDATE_PACKAGE_PENDING_INDEPENDENT_NATIVE_ADMISSION"
         and M["candidate"]==I["candidate"] and M["component"]==I["component"]
         and M["canonical_installation_modified"] is False
         and M["original_Tensor_operations_changed"] is True
         and M["public_parent_routes_replayed"]==["public11","public_mean","native_union","public4019","f32_mean100","arg164","reductions_union","scalar_index","export_closed_native_union","composition_v2","integer_axis","integer_canonical","isfinite","predicate_extension","logical_reductions","tracked_metadata_owner"]
         and M["numerical_suite_executed"] is False
         and M["public_source_fixture"]==source_inputs(root,I)[0]
         and M["candidate_initializer"]==I["programs"]["initializer"]
         and M["common_build_fixture"]==I["common_build_fixture"]
         and M["candidate_installation_admitted"] is False,"exact independent candidate loading scope")
    original=Path(M["original_package_root"])
    copied=Path(M["candidate_package_root"])
    need(original.resolve(strict=True)==original and copied.resolve(strict=True)==copied
         and original!=copied,"separate canonical original and candidate roots")
    P=decode(fixed(root,I["public_contract"])[1])
    dtype=M["original_dtype_qualification"]["original_four_files"]
    expected=set(P["installed_package"])|set(dtype)
    need(len(expected)==26 and len(M["complete_files"])==26
         and {r["relative"] for r in M["complete_files"]}==expected
         and sum(r["changed"] for r in M["complete_files"])==2,
         "complete unique26-file inventory and both public file changes")
    for row in M["complete_files"]:
        rel=PurePosixPath(row["relative"])
        need(not rel.is_absolute() and ".." not in rel.parts,"canonical copy member")
        pin=P["installed_package"].get(row["relative"])
        before_path=root/pin["path"] if pin is not None else original/rel
        need(row["source_pin"]==pin and row["complete_before"]["path"]==str(before_path),
             "original source path and complete role are fixed, not supplied by the copy")
        before,before_fact=base.whole(before_path)
        after,after_fact=base.whole(copied/rel)
        need(before_fact==row["complete_before"] and after_fact==row["complete_after"]
             and identity(before)==row["original_identity"]
             and identity(after)==row["candidate_identity"],"whole copy and original unchanged")
        need((before!=after)==row["changed"]
             and row["changed"]==(row["relative"] in ("heptatorch/tensors.py","heptatorch/__init__.py")),
             "no hidden source-copy change")
        if pin is not None:
            need(identity(before)=={k:pin[k] for k in ("bytes","sha256","blob_sha")},
                 "every whole original Tensor source role")
        else:
            need(before_fact==dtype[row["relative"]],"whole original installed dtype source role")
        env["inputs"].bind(before_path,before_fact["identity"])
        env["inputs"].bind(copied/rel,after_fact["identity"])
    contract=I["profile_contract"]
    added_programs={"heptatorch/"+contract["qualifier_filename"]:I["programs"]["qualifier"],
                    "heptatorch/"+contract["verifier_filename"]:I["programs"]["package_verifier"],
                    "heptatorch/logical_reductions.py":I["programs"]["logical_reductions"]}
    profile_relative="heptatorch/"+contract["filename"]
    need(len(M["added_files"])==4 and {r["relative"] for r in M["added_files"]}==
         set(added_programs)|{profile_relative},
         "exact four separate candidate-only qualifier verifier profile and logical function additions")
    for row in M["added_files"]:
        path=copied/PurePosixPath(row["relative"])
        added,added_fact=base.whole(path,row["complete_after"]["identity"])
        need(added_fact==row["complete_after"],"whole added candidate role")
        if row["relative"] in added_programs:
            need(row["source_pin"]==added_programs[row["relative"]]
                 and added==fixed(root,row["source_pin"])[1],
                 "exact complete canonical public qualifier or verifier")
        else:
            need(row["source_pin"] is None and decode(added)==M["candidate_profile"],
                 "complete explicit candidate profile")
        env["inputs"].bind(path,added_fact["identity"])
    profile=M["candidate_profile"]
    need(set(profile)=={"schema","status","fixture","native_repository","build","source_directory",
         "base_source_directory","original_native_contract","active_native_sha256",
         "dtype_runtime_directories","source","native","complete_build_report",
         "old_image_qualification_transferred","canonical_source_context"}
         and profile["schema"]==contract["schema"] and profile["status"]==contract["status"]
         and profile["fixture"]==source_inputs(root,I)[0]
         and profile["fixture"]==M["public_source_fixture"]
         and profile["source"]==contract["strict_native_union_source"]
         and profile["old_image_qualification_transferred"] is False
         and profile["canonical_source_context"] == canonical_source_context
         and profile["dtype_runtime_directories"]==M["original_dtype_qualification"]["dtype_runtime_directories"]
         and M["original_package_root"]==M["original_dtype_qualification"]["original_package_root"],
         "closed canonical SOURCE profile and complete independent dtype roots")
    for name in ("native_repository","build","source_directory","base_source_directory"):
        path=Path(profile[name])
        need(path.is_absolute() and path.resolve(strict=True)==path and path.is_dir(),
             "canonical complete candidate loading directory "+name)
    need(len(profile["dtype_runtime_directories"])==2
         and len(set(profile["dtype_runtime_directories"]))==2,
         "two distinct original qualified dtype cold paths")
    build_path=Path(profile["build"])/"build/result.json"
    build_raw,build_fact=base.whole(build_path,profile["complete_build_report"])
    built=decode(build_raw)
    need(built["schema"]=="heptatorch.public-logical-reductions.tracked-common.actual-build.v1"
         and built["status"]=="PASS_LOGICAL_TRACKED_COMMON_OWNER_TWO_COLD_AND_ORIGINAL_PROBE_PREPARATION"
         and built["fixture_input"]=={k:I["common_build_fixture"][k] for k in ("bytes","sha256")}
         and built["candidate_source"]==profile["source"]
         and built["image"]==profile["native"] and len(built["cold"])==2
         and built["cold"][0]["image"]==built["cold"][1]["image"]==built["image"]
         and built["actual_cold_processes"]==130 and built["error"] is None
         and built["historical_native_qualification_transferred"] is False
         and built["native_application_executed"] is False
         and built["original_production_owners_unchanged"] is False
         and built["exact_owner_successor_verified"] is True
         and built["owner_component"]==I["owner_component"]
         and built["all63_predecessor_non_owner_units_unchanged"] is True,
         "whole same-execution common build remains bound before actual Runtime admission")
    env["inputs"].bind(build_path,build_fact["identity"])
    complete_paths=set()
    for path in copied.rglob("*"):
        need(not path.is_symlink(),"no symlink in complete isolated public package")
        if path.is_file():
            complete_paths.add(path.relative_to(copied).as_posix())
        else:
            need(path.is_dir(),"only complete public package files and directories")
    need(complete_paths==expected|set(added_programs)|{profile_relative},
         "no undeclared installed file outside the26 unchanged/replaced roles and4 additions")
    unused,current,after=verify_component(root,I)
    native_path=copied/"heptatorch/tensors.py"
    need(base.whole(native_path)[0]==after,"complete candidate executable body")
    need(base.whole(copied/"heptatorch/__init__.py")[0]==fixed(root,I["programs"]["initializer"])[1]
         and M["actual_values_module_path"]==str(original/"heptatorch/values.py"),
         "whole actual public initializer and original values path")
    tensors=import_candidate_modules(base,I,copied,original,after,registered)
    return tensors,registered,M,fact



def main():
    raise RuntimeError(HELD_REASON)
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--fixture-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    for name in ("dtype-package", "dtype-installation", "dtype-qualification",
                 "native-repository", "build", "source", "base-source", "original-native"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--active-native-sha256", required=True)
    args = parser.parse_args()
    need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "same isolated actual CPython3.12 staging environment")
    root = args.repository.absolute()
    need(root.resolve(strict=True) == root and root.is_dir(), "canonical immutable producer")
    path = root / (PREFIX + "fixture-input.json")
    raw = path.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == args.fixture_sha256, "whole caller-bound canonical SOURCE fixture")
    I = decode(raw)
    pin, checked, unused = source_inputs(root, I)
    need(checked == raw, "same complete fixture through canonical path")
    original = module(root, PARENT_DRIVER, "public4019_reductions_original_staging_support")
    output = fresh(args.output)
    base, adapter, env, helper = original.boundary_environment(root, I, pin, "reductions_stage", False)
    report = dict(schema="heptatorch.public-logical.complete-actual-public-staging.v1",
                  status="ENTERED", fixture=pin, actual_CPython=True,
                  actual_HIA_compiler=False, actual_native=False, actual_Torch=False,
                  Runtime_instantiated=False, numerical_suite_executed=False,
                  canonical_installation_modified=False)
    primary = None
    try:
        manifest, fact = stage_candidate(base, env, root, I, args, output)
        report["complete_package_manifest"] = manifest
        report["complete_package_manifest_file"] = fact
        report["status"] = "PASS_COMPLETE_PACKAGE_STAGING_ONLY_PENDING_RUNTIME_ADMISSION"
    except BaseException as error:
        primary = error
        report["complete_error"] = complete_error(error)
        report["status"] = "FAIL_COMPLETE_PACKAGE_STAGING"
    finally:
        report["primary_present"] = primary is not None
        fact = base.write(output / "staging-report.json", report)
        saved, actual = base.whole(output / "staging-report.json")
        need(actual == fact and saved == base.encode(report), "complete canonical staging report retained")
    if primary is not None:
        raise primary


if __name__ == "__main__":
    main()
