"""Exact3997 late binding; earlier image qualifications remain separate."""
import json
import re
from pathlib import Path
SCHEMA="heptatorch.cumsum-typed3997.exact-image-binding.v1"
FIELDS={"schema","status","source_publication_commit","source_contract","native_contract",
        "public_contract","required_HIA_bodies","installed_roles","old_image_qualification_transferred"}
ROLES={"runtime","admit","journal","protocol","template"}
OLD_SOURCE={"bytes":13070319,"sha256":"611b4dbf98bfe91db3c6cf91607b2b8c25431b058cef689564eb57a293002dea"}

def pure_pending(value):
    return value.get("schema")==SCHEMA and value.get("status")=="HOLD_MISSING_NEW3997_SOURCE_NATIVE_PUBLIC_BINDING"

def read_native_template(C,read_source,binding,public):
    declared=binding["native_contract"];template=public["native_template"]
    required={"path","blob_sha","bytes","sha256"}
    C.need(type(declared) is dict and type(template) is dict
        and required<=set(declared) and required<=set(template)
        and public["native_contract"]==declared
        and {key:template[key] for key in ("blob_sha","bytes","sha256")}
            =={key:declared[key] for key in ("blob_sha","bytes","sha256")}
        and template["path"]!=declared["path"],
        "immutable public package native template retains the full declared storage identity")
    raw=read_source(template)
    C.need(C.identity(raw)=={key:declared[key] for key in ("bytes","sha256")},
        "complete immutable template bytes before original active-contract admission")
    return raw

DYNAMIC_PROFILE="heptatorch/profiles/training-runtime.json"
SOURCE_SPEC="heptatorch/profiles/training-source-spec.json"

def read_installed_profile(C,read_source,public,installation,candidate):
    files=public["installed_package"]
    C.need(len(files)==23 and DYNAMIC_PROFILE in files and SOURCE_SPEC in files,
           "exact23 installed sources with one explicitly dynamic profile")
    pending_raw=read_source(files[DYNAMIC_PROFILE])
    source_raw=read_source(files[SOURCE_SPEC]);spec=C.decode(source_raw)
    pending=C.decode(pending_raw)
    C.need(type(pending) is dict
        and set(pending)=={"schema","profile","spec","activation","native"}
        and pending["schema"]=="heptatorch.public.training3997.runtime-profile.v1"
        and pending["profile"]==spec["profile"]==public["runtime_source_profile"]
        and pending["spec"]==C.identity(source_raw)
        and spec["schema"]=="heptatorch.public.training3997.source-spec.v1"
        and spec["source"]==candidate and spec["native_image"] is None
        and spec["old_image_qualification_transferred"] is False
        and pending["activation"] is None and pending["native"] is None
        and type(installation["source_pending_runtime_profile"]) is str
        and installation["source_pending_runtime_profile"].encode("utf-8")==pending_raw,
        "whole original pending profile and its exact complete source spec")
    C.need(type(installation["complete_installed_runtime_profile"]) is str,
           "complete installed profile bytes are present")
    active_raw=installation["complete_installed_runtime_profile"].encode("utf-8")
    active=C.decode(active_raw)
    C.need(type(active) is dict and set(active)==set(pending)
        and type(active["activation"]) is dict and type(active["native"]) is dict,
        "installed profile retains every original field")
    proof=installation["complete_native_admission_report"]
    C.need(proof["schema"]=="heptatorch.training-unified.public-native-admission.v1"
        and proof["status"]=="PASS_COMPLETE_NEW_LOWLEVEL_IMAGE_ONLY"
        and proof["source"]==candidate and proof["native"]==installation["native"]
        and proof["Module_application_qualified"] is False
        and proof["Optimizer_application_qualified"] is False
        and proof["Training_application_qualified"] is False
        and proof["old_image_qualification_transferred"] is False
        and installation["complete_native_admission"]==C.identity(C.encode(proof)),
        "complete installation proof remains low-level only until original admission is reapplied")
    expected=dict(pending)
    expected["activation"]=dict(schema="heptatorch.public.training3997.activation.v1",
        status="ADMITTED_UNIFIED3997_LOWLEVEL_TRAINING_UNEXECUTED",source=candidate,
        native_contract=active["activation"]["native_contract"],
        complete_gate_report=proof["complete_gate_report"],
        complete_admission=installation["complete_native_admission"],
        old_image_qualification_transferred=False,Module_application_qualified=False,
        Optimizer_application_qualified=False)
    expected["native"]=installation["native"]
    C.need(active_raw==C.encode(expected),
        "entire installed profile is the original installer two-field afterimage")
    inverse=dict(active,activation=None,native=None)
    C.need(C.encode(inverse)==C.encode(pending),
        "only activation and native differ from the complete pending profile")
    return dict(raw=active_raw,identity=C.identity(active_raw),
        pending_raw=pending_raw,source_raw=source_raw,
        native_contract=active["activation"]["native_contract"])

def read_installed_files(C,inputs,package,public,installation,profile):
    files=public["installed_package"]
    C.need(len(files)==23 and set(installation["installed_files"])==set(files),
           "all23 installed files and no undeclared dynamic exception")
    for name,fact in installation["installed_files"].items():
        expected=profile["identity"] if name==DYNAMIC_PROFILE else files[name]
        C.need(fact["identity"]=={key:expected[key] for key in ("bytes","sha256")}
            and C.whole(package/name,expected)[1]==fact,
            "all complete installed bytes and seven physical fields")
        raw=inputs.read(package/name,expected)
        if name==DYNAMIC_PROFILE:
            C.need(raw==profile["raw"],"whole installed dynamic profile equals the captured afterimage")

def read_active_native(C,read_working,expected,template_raw):
    C.need(type(expected) is dict and set(expected)=={"bytes","sha256"}
        and type(expected["bytes"]) is int and expected["bytes"]>0
        and type(expected["sha256"]) is str
        and re.fullmatch("[0-9a-f]{64}",expected["sha256"]) is not None,
        "actual native contract identity comes from the complete installed profile")
    raw=read_working(expected)
    C.need(C.identity(raw)==expected,"complete actual active native contract bytes")
    active=C.decode(raw);template=C.decode(template_raw)
    allowed={"native_execution_enabled","actual_source_qualification","status"}
    C.need(type(active) is dict and type(template) is dict and set(active)==set(template)
        and allowed<=set(template)
        and template["native_execution_enabled"] is False
        and template["actual_source_qualification"] is None
        and active["native_execution_enabled"] is True
        and type(active["actual_source_qualification"]) is dict
        and active["status"]=="AUTOMATIC_SAME_RUN_SOURCE_ADMITTED_NEW_IMAGE_REQUIRED"
        and {key for key in active if C.encode(active[key])!=C.encode(template[key])}==allowed,
        "the working native contract changes exactly the original three activation fields")
    inverse=dict(active)
    for key in allowed:
        inverse[key]=template[key]
    def native_bytes(value):
        return (json.dumps(value,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode("utf-8")
    C.need(native_bytes(active)==raw and native_bytes(inverse)==template_raw,
        "entire original native template is recovered byte-for-byte by the activation inverse")
    return raw

def require_current_declarations(C,c,binding):
    """Pure exact declarations only; no process or actual qualification."""
    fixed=c["required_current_image"]
    C.need(binding["schema"]==SCHEMA
        and binding["source_contract"]==fixed["source_contract"]
        and binding["native_contract"]==fixed["native_contract"]
        and binding["required_HIA_bodies"]==c["required_HIA_bodies"],
        "exact current3997 source/native declarations and all nine current bodies")
    return fixed


def installation_roots(C,producer,installation):
    """Resolve the two original installation roles before any active-contract admission."""
    source_root=Path(installation["source_root"])
    native_root=Path(installation["native_source_repository"])
    C.need(source_root.is_absolute() and native_root.is_absolute()
        and source_root==producer
        and source_root.resolve(strict=True)==source_root
        and native_root.resolve(strict=True)==native_root,
        "exact immutable source_root and canonical active native_source_repository")
    return source_root,native_root

def load(C,env,path,sha,installation):
    inputs=env["inputs"];c=env["config"];repo=env["producer"]
    raw=inputs.read(path,sha);binding=C.decode(raw)
    C.need(type(binding) is dict and set(binding)==FIELDS and binding["schema"]==SCHEMA
        and not pure_pending(binding)
        and binding["status"]=="EXACT_NEW_IMAGE_BINDING_REQUIRES_ACTUAL_ADMISSION"
        and binding["old_image_qualification_transferred"] is False
        and re.fullmatch("[0-9a-f]{40}",binding["source_publication_commit"]) is not None,
        "HOLD until a separate exact new source/native/public binding exists; no child may start")
    C.need(binding["required_HIA_bodies"]==c["required_HIA_bodies"]
        and set(binding["installed_roles"])==ROLES,
        "all nine fixed candidate bodies and the complete original public ABI roles")
    fixed=require_current_declarations(C,c,binding)
    def source(pin):
        C.need(type(pin) is dict and {"path","bytes","sha256","blob_sha"}<=set(pin),
               "complete immutable source path and identity")
        return inputs.read(C.relative(repo,pin["path"]),pin)
    source_raw=source(binding["source_contract"]);S=C.decode(source_raw)
    public_raw=source(binding["public_contract"]);P=C.decode(public_raw)
    native_raw=read_native_template(C,source,binding,P);N=C.decode(native_raw)
    candidate=S["source"]
    C.need(candidate!=OLD_SOURCE and candidate==fixed["source"]
        and N["candidate_source"]==P["candidate_source"]==candidate
        and P["runtime_source_profile"]==fixed["runtime_source_profile"]
        and {key:P["installed_package"][SOURCE_SPEC][key] for key in ("blob_sha","bytes","sha256")}
            ==fixed["source_spec_identity"]
        and N["source_contract"]==binding["source_contract"]
        and P["native_contract"]==binding["native_contract"]
        and P["old_image_qualification_transferred"] is False
        and P["native_execution_enabled"] is False
        and P["actual_native_qualification"] is None and P["actual_Torch_qualification"] is None,
        "new public declaration, native template and complete source contract form one exact chain")
    limits={"strict_external_calls":32768,"source_bytes":1048576,"object_bytes":1048576,
        "compiler_functions":256,"compiler_signatures":256,"compiler_blocks":2560,
        "compiler_blocks_per_function":256,"compiler_instructions":8192,
        "parameters":16,"results":3,"objects":64,"request_bytes":1048576,
        "response_bytes":1048576,"stack_path_bytes":8384512,"stack_bytes":8388608,
        "stack_reserve_bytes":4096}
    C.need(S["limits"]==limits and N["strict_external_call_limit"]==32768
        and N["original_source_object_stack_limits"]["objects"]==64
        and N["original_source_object_stack_limits"]["stack_bytes"]==8388608
        and N["explicit_existing_image16_profile"]["image_bytes"]==16777216,
        "original compiler, object, frame, stack, image and strict relocation bounds")
    units=S["complete_units"]
    C.need(type(units) is list and len(units)==64
        and len({row["name"] for row in units})==len({row["path"] for row in units})==64,
        "complete64 current physical source units")
    required=c["required_HIA_bodies"];found={};reads=[]
    for row in units:
        body=source(row)
        C.need(len(body)<=1<<20,"original complete source-unit cap")
        text=body.decode("ascii")
        for match in re.finditer(r"(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]* entry\([^\n]*\)\n",text):
            name=match.group(1)
            if name not in required:
                continue
            end=text.index("\nend\n",match.start())+5
            whole=text[match.start():end].encode("ascii")
            C.need(name not in found and C.identity(whole)=={
                key:required[name][key] for key in ("bytes","sha256")},
                "complete actual source body for new typed cumsum route "+name)
            found[name]=dict(unit=row["name"],path=row["path"],identity=C.identity(whole))
        reads.append(dict(path=row["path"],identity=C.identity(body)))
    C.need(set(found)==set(required),"all fixed new cumsum definitions must be present exactly")
    C.need(S["complete_counts"]["core_functions"]==4005
        and S["complete_counts"]==fixed["complete_counts"]
        and S["qualification_only_counts"]==fixed["qualification_only_counts"]
        and N["source_population"]["candidate_core_functions"]==4005
        and S["complete_counts"]["external_calls"]<32768
        and S["qualification_only_counts"]["external_calls"]<32768,
        "actual complete new main and Owner-probe graph, not a callsite estimate")
    installed_raw=inputs.read(installation);I=C.decode(installed_raw)
    C.need(I["status"]=="PASS_TRAINING_UNIFIED_INSTALLATION_NEW_IMAGE_ADMITTED_UNEXECUTED"
        and I["source_contract"]==C.identity(public_raw)
        and set(I["installed_files"])==set(P["installed_package"]),
        "entire new installation is an unexecuted public entry, never numerical qualification")
    source_repo,native_repo=installation_roots(C,repo,I)
    package=Path(I["package_root"])
    C.need(package.is_absolute() and package.resolve(strict=True)==package,"real exact installed package")
    profile=read_installed_profile(C,source,P,I,candidate)
    read_installed_files(C,inputs,package,P,I,profile)
    for role,row in binding["installed_roles"].items():
        name=row["installed_path"]
        C.need(name in P["installed_package"] and row["pin"]==P["installed_package"][name],
               "exact role joins complete public installed manifest "+role)
    roles=binding["installed_roles"]
    def installed_module(role):
        row=roles[role]
        return inputs.module(package/row["installed_path"],row["pin"],"typed_cumsum_new_"+role)
    A=installed_module("admit")
    template=inputs.read(package/roles["template"]["installed_path"],roles["template"]["pin"])
    C.need(C.identity(template)==C.identity(native_raw),"same complete native source template")
    active_identity=profile["native_contract"]
    active_raw=read_active_native(C,
        lambda expected:inputs.read(C.relative(native_repo,binding["native_contract"]["path"]),expected),
        active_identity,native_raw)
    proof=A.admit(Path(I["native_gate"]),native_repo,active_identity,candidate,template_contract=template)
    C.need(proof==I["complete_native_admission_report"] and proof["native"]==I["native"]
        and proof["source"]==candidate and proof["old_image_qualification_transferred"] is False,
        "whole new two-cold/ELF/stack/Owner/numeric low-level admission must actually exist")
    return dict(binding=binding,binding_identity=C.identity(raw),source=S,native=N,public=P,
        candidate_source=candidate,complete_required_HIA_body_bindings=found,
        complete_unit_reads=reads,installation=I,installation_identity=C.identity(installed_raw),
        installed_package=package,admit=A,template=template,native_contract_raw=native_raw,
        installed_profile=profile,active_native_contract_identity=active_identity,
        active_native_contract_raw=active_raw,
        source_root=source_repo,native_source_repository=native_repo,
        proof=proof,journal=installed_module("journal"),protocol=installed_module("protocol"))

def recheck(C,env,image):
    I=image["installation"];P=image["public"];package=image["installed_package"]
    active_raw=read_active_native(C,
        lambda expected:env["inputs"].read(C.relative(image["native_source_repository"],
            image["binding"]["native_contract"]["path"]),expected),
        image["active_native_contract_identity"],image["native_contract_raw"])
    C.need(active_raw==image["active_native_contract_raw"],"the complete original active contract is unchanged")
    after=image["admit"].admit(Path(I["native_gate"]),image["native_source_repository"],
        image["active_native_contract_identity"],image["candidate_source"],template_contract=image["template"])
    C.need(after==image["proof"],"whole exact newly admitted image remains unchanged")
    read_installed_files(C,env["inputs"],package,P,I,image["installed_profile"])
    return after
