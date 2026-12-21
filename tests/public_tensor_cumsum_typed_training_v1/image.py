"""Explicit late binding to a newly qualified image; old3960 qualification is refused."""
import re
from pathlib import Path
SCHEMA="heptatorch.cumsum-typed.exact-image-binding.v1"
FIELDS={"schema","status","source_publication_commit","source_contract","native_contract",
        "public_contract","required_HIA_bodies","installed_roles","old_image_qualification_transferred"}
ROLES={"runtime","admit","journal","protocol","template"}
OLD_SOURCE={"bytes":13070319,"sha256":"611b4dbf98bfe91db3c6cf91607b2b8c25431b058cef689564eb57a293002dea"}

def pure_pending(value):
    return value.get("schema")==SCHEMA and value.get("status")=="HOLD_MISSING_NEW3963_SOURCE_NATIVE_PUBLIC_BINDING"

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

def load(C,env,path,sha,installation):
    inputs=env["inputs"];c=env["config"];repo=env["producer"]
    raw=inputs.read(path,sha);binding=C.decode(raw)
    C.need(type(binding) is dict and set(binding)==FIELDS and not pure_pending(binding)
        and binding["status"]=="EXACT_NEW_IMAGE_BINDING_REQUIRES_ACTUAL_ADMISSION"
        and binding["old_image_qualification_transferred"] is False
        and re.fullmatch("[0-9a-f]{40}",binding["source_publication_commit"]) is not None,
        "HOLD until a separate exact new source/native/public binding exists; no child may start")
    C.need(binding["required_HIA_bodies"]==c["required_HIA_bodies"]
        and set(binding["installed_roles"])==ROLES,
        "all nine fixed candidate bodies and the complete original public ABI roles")
    def source(pin):
        C.need(type(pin) is dict and {"path","bytes","sha256","blob_sha"}<=set(pin),
               "complete immutable source path and identity")
        return inputs.read(C.relative(repo,pin["path"]),pin)
    source_raw=source(binding["source_contract"]);S=C.decode(source_raw)
    public_raw=source(binding["public_contract"]);P=C.decode(public_raw)
    native_raw=read_native_template(C,source,binding,P);N=C.decode(native_raw)
    candidate=S["source"]
    C.need(candidate!=OLD_SOURCE and N["candidate_source"]==P["candidate_source"]==candidate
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
    C.need(S["complete_counts"]["core_functions"]==3963
        and N["source_population"]["candidate_core_functions"]==3963
        and S["complete_counts"]["external_calls"]<32768
        and S["qualification_only_counts"]["external_calls"]<32768,
        "actual complete new main and Owner-probe graph, not a callsite estimate")
    installed_raw=inputs.read(installation);I=C.decode(installed_raw)
    C.need(I["status"]=="PASS_TRAINING_UNIFIED_INSTALLATION_NEW_IMAGE_ADMITTED_UNEXECUTED"
        and I["source_contract"]==C.identity(public_raw)
        and set(I["installed_files"])==set(P["installed_package"]),
        "entire new installation is an unexecuted public entry, never numerical qualification")
    package=Path(I["package_root"])
    C.need(package.is_absolute() and package.resolve(strict=True)==package,"real exact installed package")
    for name,fact in I["installed_files"].items():
        pin=P["installed_package"][name]
        C.need(fact["identity"]=={key:pin[key] for key in ("bytes","sha256")}
            and C.whole(package/name,fact["identity"])[1]==fact,
            "all complete installed bytes and seven physical fields")
        inputs.read(package/name,pin)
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
    proof=A.admit(Path(I["native_gate"]),repo,C.identity(native_raw),candidate,template_contract=template)
    C.need(proof==I["complete_native_admission_report"] and proof["native"]==I["native"]
        and proof["source"]==candidate and proof["old_image_qualification_transferred"] is False,
        "whole new two-cold/ELF/stack/Owner/numeric low-level admission must actually exist")
    return dict(binding=binding,binding_identity=C.identity(raw),source=S,native=N,public=P,
        candidate_source=candidate,complete_required_HIA_body_bindings=found,
        complete_unit_reads=reads,installation=I,installation_identity=C.identity(installed_raw),
        installed_package=package,admit=A,template=template,native_contract_raw=native_raw,
        proof=proof,journal=installed_module("journal"),protocol=installed_module("protocol"))

def recheck(C,env,image):
    I=image["installation"];P=image["public"];package=image["installed_package"]
    after=image["admit"].admit(Path(I["native_gate"]),env["producer"],
        C.identity(image["native_contract_raw"]),image["candidate_source"],template_contract=image["template"])
    C.need(after==image["proof"],"whole exact newly admitted image remains unchanged")
    for name,fact in I["installed_files"].items():
        C.need(C.whole(package/name,P["installed_package"][name])[1]==fact,
               "all complete installed public sources remain unchanged")
    return after
