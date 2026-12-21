"""Future CPython SOURCE controls. These create no native/Torch qualification."""
import copy
from pathlib import Path

def run(C,P,T,I,Q,plan,pending,config):
    checks=[]
    def passed(name,condition):
        C.need(condition,name);checks.append(dict(name=name,passed=True,domain="NON_NATIVE"))
    def reject(name,operation):
        try:
            operation()
        except (ValueError,TypeError):
            checks.append(dict(name=name,passed=True,domain="NON_NATIVE",rejected=True))
        else:
            raise ValueError("SOURCE rejection did not occur: "+name)
    census=P.validate(plan)
    passed("all-original92-specifications",census["cases"]==92 and census["F64"]==80
           and census["F32_extent_one"]==12 and len(census["expected_reference_failures"])==4)
    passed("binary64-negative-zero-raw",P.word_bytes(["8000000000000000"],4)==b"\0"*7+b"\x80")
    passed("binary32-signalling-NaN-raw",P.word_bytes(["7f800001"],0)==b"\1\0\x80\x7f")
    raw,shape,strides=P.physical_literal(
        ["%016x"%i for i in range(1,7)],[2,3],[1,2],4)
    passed("noncontiguous-complete-word-permutation",
           raw==b"".join(i.to_bytes(8,"little") for i in (1,4,2,5,3,6))
           and shape==[6] and strides==[1,2])
    passed("empty-axis-no-host-data",P.physical_literal([],[2,0,3],[0,3,1],4)==(b"",[0],[0,3,1]))
    reject("no-host-word-width-coercion",lambda:P.word_bytes(["80000000"],4))
    reject("no-bool-dtype",lambda:P.word_bytes(["00000000"],False))
    reject("overlapping-fixture-rejected",lambda:P.physical_literal(
        ["0000000000000000"]*4,[2,2],[1,1],4))
    reject("rank5-outside-finite-population",lambda:P.count([1,1,1,1,1]))
    bad=copy.deepcopy(plan);bad["cases"].pop()
    reject("missing-original-case",lambda:P.validate(bad))
    bad=copy.deepcopy(plan);bad["cases"][0]["scans"][0]=True
    reject("bool-axis-is-not-signed-int",lambda:P.validate(bad))
    bad=copy.deepcopy(plan);bad["cases"][0]["words"]=["0"]
    reject("malformed-word-population",lambda:P.validate(bad))
    bad=copy.deepcopy(plan);bad["cases"][64]["expected_native_status"]=6
    reject("Saved-refusal-not-relabelled",lambda:P.validate(bad))
    bad=copy.deepcopy(plan);bad["cases"][68]["shape"]=[2]
    reject("singleton-not-broadened",lambda:P.validate(bad))
    class FakeBackend:
        kind="native"
        def __init__(self):self.frames=0;self.closed=[];self.collected=0
        def frame_position(self):return self.frames
        def collect(self):self.collected+=1
    class FakeTensor:
        def __init__(self,backend,handle,error=None):
            self.backend,self._handle,self.error=backend,handle,error
        def close(self):
            self.backend.closed.append(self._handle)
            if self.error is not None:raise self.error
    fake=FakeBackend();case=T.Case(C,P,fake,{"id":"NON_NATIVE_alias_control"})
    value=FakeTensor(fake,17);case.hold("one",value);case.hold("two",value)
    case.release("one")
    passed("held-alias-is-not-closed",fake.closed==[])
    case.release("two")
    passed("final-alias-closed-once",fake.closed==[17] and case.trace[-1]["status"]=="RETURNED")
    fake=FakeBackend();case=T.Case(C,P,fake,{"id":"NON_NATIVE_primary_control"})
    primary=ValueError("NON_NATIVE original primary")
    secondary=RuntimeError("NON_NATIVE independent cleanup")
    case.hold("cleanup",FakeTensor(fake,23,secondary))
    def fail():
        raise primary
    case.program=fail
    try:
        case.execute()
    except BaseException as error:
        passed("primary-exception-identity-preserved",error is primary)
        passed("secondary-cleanup-separately-retained",
            case.result["failure"]["type"]=="ValueError"
            and len(case.cleanup)==1 and case.cleanup[0]["complete_error"]["type"]=="RuntimeError"
            and case.result["status"]=="FAIL")
    else:
        raise ValueError("NON_NATIVE cleanup control did not raise original primary")
    class OnlyPending:
        def __init__(self):self.reads=[]
        def read(self,path,expected=None):
            self.reads.append((str(path),expected))
            C.need(len(self.reads)==1,"no read after pending image declaration")
            return C.encode(pending)
    reads=OnlyPending()
    reject("pending-image-before-any-admission",lambda:I.load(C,
        {"inputs":reads,"config":{},"producer":Path("/NON_NATIVE")},
        Path("/NON_NATIVE/pending.json"),"0"*64,Path("/NON_NATIVE/no-installation")))
    passed("pending-is-one-metadata-read-only",len(reads.reads)==1)
    # Fake bytes only: exercise the actual package-template selector after same-run activation.
    template_raw=C.encode(dict(native_execution_enabled=False,actual_source_qualification=None,
                              status="SOURCE_TEMPLATE_OWN3997_IMAGE_REQUIRED",unchanged="NON_NATIVE complete template"))
    native_pin=dict(path="native/contract.json",blob_sha="a"*40,**C.identity(template_raw))
    template_pin=dict(native_pin,path="package/heptatorch/profiles/training-native-source-contract.json")
    public=dict(native_contract=native_pin,native_template=template_pin)
    binding=dict(native_contract=native_pin)
    active=C.decode(template_raw)
    active.update(native_execution_enabled=True,actual_source_qualification={"NON_NATIVE":True},
                  status="AUTOMATIC_SAME_RUN_SOURCE_ADMITTED_NEW_IMAGE_REQUIRED")
    active_raw=C.encode(active);template_reads=[]
    def package_read(pin):
        template_reads.append(copy.deepcopy(pin))
        C.need(pin==template_pin,"NON_NATIVE must read the frozen package template, not active path")
        return template_raw
    selected=I.read_native_template(C,package_read,binding,public)
    passed("active-contract-differs-with-three-fields",
        active_raw!=template_raw
        and {key for key in active if active[key]!=C.decode(template_raw)[key]}
            =={"native_execution_enabled","actual_source_qualification","status"})
    passed("actual-template-selector-does-not-read-active-path",
        selected==template_raw and template_reads==[template_pin])
    wrong=copy.deepcopy(public);wrong["native_contract"]["sha256"]="0"*64
    reject("native-template-declaration-mismatch",lambda:I.read_native_template(C,package_read,binding,wrong))
    wrong=copy.deepcopy(public);wrong["native_template"]["blob_sha"]="c"*40
    reject("native-template-storage-pin-mismatch",lambda:I.read_native_template(C,package_read,binding,wrong))
    wrong=copy.deepcopy(public);wrong["native_template"]["path"]=native_pin["path"]
    reject("native-template-must-have-separate-immutable-path",
           lambda:I.read_native_template(C,package_read,binding,wrong))
    wrong=copy.deepcopy(public);del wrong["native_template"]["bytes"]
    reject("native-template-missing-complete-identity",
           lambda:I.read_native_template(C,package_read,binding,wrong))
    reject("native-template-rejects-active-bytes",
           lambda:I.read_native_template(C,lambda pin:active_raw,binding,public))
    passed("template-preconditions-refuse-before-another-source-read",template_reads==[template_pin])
    # Explicit fake storage controls exercise the actual pack/unpack implementation only.
    class Memory:
        files={}
        @staticmethod
        def whole(path,expected=None):
            raw,fact=Memory.files[str(path)]
            C.need(expected is None or C.identity(raw)==expected,"NON_NATIVE exact stored identity")
            return raw,fact
        @staticmethod
        def read(path,expected=None):
            return Memory.whole(path,expected)[0]
    class FakeC:
        need=staticmethod(C.need);encode=staticmethod(C.encode);decode=staticmethod(C.decode)
        whole=staticmethod(Memory.whole)
    root=Path("/NON_NATIVE/stored");value={"id":"original","words":"8000000000000000"}
    path=root/"cases/000.json";raw=C.encode(value)
    fact=dict(path=str(path),identity=C.identity(raw),
        physical={key:(len(raw) if key=="st_size" else 1) for key in C.FIELDS})
    Memory.files[str(path)]=(raw,fact)
    step=dict(ordinal=0,id="original",status="COMPLETE_CASE_SAVED",
              complete_result=value,complete_durable_case_receipt=fact)
    original=dict(cases=[value],case_outputs=[fact],complete_population_progress=[step],
        complete_population_observation=dict(cases=1,complete_original_cases=[step]),
        complete_Owner_journals=[])
    packed=Q.pack(FakeC,original)
    restored=Q.unpack(FakeC,packed,Memory,root)
    passed("complete-original-storage-roundtrip",C.encode(restored)==C.encode(original))
    passed("each-repeated-original-slot-explicit",
           len(packed["complete_saved_JSON_layout"]["complete_slots"])==2
           and packed["complete_saved_JSON_layout"]["original_member_cap_bytes"]==1<<24)
    broken=copy.deepcopy(packed);broken["complete_saved_JSON_layout"]["complete_slots"].pop()
    reject("missing-complete-stored-slot",lambda:Q.unpack(FakeC,broken,Memory,root))
    broken=copy.deepcopy(packed);broken["cases"][0]["complete_saved_JSON_slot"]=True
    reject("bool-storage-slot-is-not-index",lambda:Q.unpack(FakeC,broken,Memory,root))
    checks.extend(installation_controls(C,I))
    checks.extend(current_declaration_controls(C,I,config))
    checks.extend(repository_role_controls(C,I))
    return dict(schema="heptatorch.cumsum-typed.CPython-SOURCE-controls.v1",
        status="PASS_FINITE_NON_NATIVE_CONTROLS",checks=checks,assertions=len(checks),
        actual_native_executed=False,actual_Torch_executed=False,
        fabricated_actual_receipts=False)


def installation_controls(C,image):
    """Exercise actual installation helpers and recheck with explicit fake byte storage."""
    import json
    checks=[]
    def passed(name,condition):
        C.need(condition,name)
        checks.append(dict(name=name,passed=True,domain="NON_NATIVE",scope="installed-active-contract"))
    def reject(name,operation):
        try:
            operation()
        except (ValueError,TypeError,KeyError):
            checks.append(dict(name=name,passed=True,domain="NON_NATIVE",
                               scope="installed-active-contract",rejected=True))
        else:
            raise ValueError("installed/active SOURCE rejection did not occur: "+name)
    def native_bytes(value):
        return (json.dumps(value,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode("utf-8")
    def fixture():
        package=Path("/NON_NATIVE/package");repo=Path("/NON_NATIVE/repository")
        source_repo=Path("/NON_NATIVE/immutable-source")
        candidate=C.identity(b"NON_NATIVE source composition")
        native=C.identity(b"NON_NATIVE image bytes")
        source=dict(schema="heptatorch.public.training3997.source-spec.v1",
            profile="main3908-unified-f64-mse-scalar-broadcast-native-v1",source=candidate,
            native_image=None,old_image_qualification_transferred=False)
        source_raw=C.encode(source)
        pending=dict(schema="heptatorch.public.training3997.runtime-profile.v1",
            profile=source["profile"],spec=C.identity(source_raw),activation=None,native=None)
        pending_raw=C.encode(pending)
        template=dict(schema="NON_NATIVE source template",status="SOURCE_TEMPLATE_OWN3997_IMAGE_REQUIRED",
            native_execution_enabled=False,actual_source_qualification=None,
            candidate_source=candidate,strict_external_call_limit=32768,all_other_fields=[1,2,3])
        template_raw=native_bytes(template)
        active=dict(template,native_execution_enabled=True,
            actual_source_qualification={"NON_NATIVE_only":"complete synthetic qualification"},
            status="AUTOMATIC_SAME_RUN_SOURCE_ADMITTED_NEW_IMAGE_REQUIRED")
        active_raw=native_bytes(active);active_identity=C.identity(active_raw)
        proof=dict(schema="heptatorch.training-unified.public-native-admission.v1",
            status="PASS_COMPLETE_NEW_LOWLEVEL_IMAGE_ONLY",source=candidate,native=native,
            complete_gate_report=C.identity(b"NON_NATIVE complete gate"),
            Module_application_qualified=False,Optimizer_application_qualified=False,
            Training_application_qualified=False,old_image_qualification_transferred=False)
        proof_identity=C.identity(C.encode(proof))
        installed_profile=dict(pending)
        installed_profile["activation"]=dict(schema="heptatorch.public.training3997.activation.v1",
            status="ADMITTED_UNIFIED3997_LOWLEVEL_TRAINING_UNEXECUTED",source=candidate,
            native_contract=active_identity,complete_gate_report=proof["complete_gate_report"],
            complete_admission=proof_identity,old_image_qualification_transferred=False,
            Module_application_qualified=False,Optimizer_application_qualified=False)
        installed_profile["native"]=native
        installed_raw=C.encode(installed_profile)
        source_files={image.DYNAMIC_PROFILE:pending_raw,image.SOURCE_SPEC:source_raw,
            "heptatorch/profiles/training-native-source-contract.json":template_raw}
        for index in range(20):
            source_files["heptatorch/NON_NATIVE_static_%02d.py"%index]=(
                "NON_NATIVE immutable source %d\n"%index).encode()
        pins={name:dict(path="source/"+name,blob_sha="a"*40,**C.identity(raw))
              for name,raw in source_files.items()}
        public=dict(installed_package=pins,runtime_source_profile=source["profile"])
        memory={};reads=[];source_reads=[]
        def put(path,raw):
            fact=dict(path=str(path),identity=C.identity(raw),
                physical={key:(len(raw) if key=="st_size" else 17) for key in C.FIELDS})
            memory[str(path)]=[raw,fact]
            return copy.deepcopy(fact)
        installed={}
        for name,raw in source_files.items():
            installed[name]=put(package/name,installed_raw if name==image.DYNAMIC_PROFILE else raw)
            put(source_repo/pins[name]["path"],raw)
        working=repo/"native/contract.json";put(working,active_raw)
        installation=dict(status="PASS_TRAINING_UNIFIED_INSTALLATION_NEW_IMAGE_ADMITTED_UNEXECUTED",
            package_root=str(package),native_gate="/NON_NATIVE/gate",native=native,
            source_pending_runtime_profile=pending_raw.decode("utf-8"),
            complete_installed_runtime_profile=installed_raw.decode("utf-8"),
            complete_native_admission=proof_identity,complete_native_admission_report=proof,
            installed_files=installed)
        def fake_whole(path,expected=None):
            raw,saved=memory[str(path)]
            fact=copy.deepcopy(saved);fact["identity"]=C.identity(raw)
            C.need(expected is None or fact["identity"]==
                   {key:expected[key] for key in ("bytes","sha256")},"NON_NATIVE exact file identity")
            return raw,fact
        class FakeC:
            need=staticmethod(C.need);encode=staticmethod(C.encode);decode=staticmethod(C.decode)
            identity=staticmethod(C.identity);whole=staticmethod(fake_whole)
            relative=staticmethod(lambda root,name:Path(root)/name)
        class Inputs:
            def read(self,path,expected=None):
                reads.append(dict(path=str(path),expected=copy.deepcopy(expected)))
                return fake_whole(path,expected)[0]
        inputs=Inputs()
        def read_source(pin):
            source_reads.append(copy.deepcopy(pin))
            C.need(pin in pins.values(),"NON_NATIVE declared complete source pin only")
            return inputs.read(source_repo/pin["path"],pin)
        class Admission:
            def __init__(self):self.calls=[]
            def admit(self,gate,repository,expected,actual_source,*,template_contract):
                self.calls.append(dict(gate=str(gate),repository=str(repository),expected=copy.deepcopy(expected)))
                C.need(Path(gate)==Path(installation["native_gate"]) and repository==repo
                    and expected==active_identity and actual_source==candidate
                    and template_contract==template_raw,
                    "NON_NATIVE call must use active identity and immutable template separately")
                return copy.deepcopy(proof)
        return dict(C=FakeC,inputs=inputs,public=public,installation=installation,candidate=candidate,
            package=package,repo=repo,source_repo=source_repo,read_source=read_source,reads=reads,source_reads=source_reads,
            memory=memory,working=working,template_raw=template_raw,active_raw=active_raw,
            active_identity=active_identity,proof=proof,admit=Admission())
    def profile(f):
        return image.read_installed_profile(f["C"],f["read_source"],f["public"],
                                            f["installation"],f["candidate"])
    def active(f,expected=None,raw=None):
        return image.read_active_native(f["C"],
            lambda wanted:(f["inputs"].read(f["working"],wanted) if raw is None else raw),
            f["active_identity"] if expected is None else expected,f["template_raw"])
    def files(f,p=None):
        image.read_installed_files(f["C"],f["inputs"],f["package"],f["public"],
                                   f["installation"],profile(f) if p is None else p)
    def image_value(f):
        p=profile(f)
        return dict(installation=f["installation"],public=f["public"],installed_package=f["package"],
            binding={"native_contract":{"path":"native/contract.json"}},admit=f["admit"],
            native_contract_raw=f["template_raw"],template=f["template_raw"],proof=f["proof"],
            candidate_source=f["candidate"],installed_profile=p,
            source_root=f["source_repo"],native_source_repository=f["repo"],
            active_native_contract_identity=f["active_identity"],active_native_contract_raw=f["active_raw"])
    f=fixture();p=profile(f);files(f,p)
    passed("real-helper-exact-two-field-profile-and-all23-files",
        p["raw"].decode()==f["installation"]["complete_installed_runtime_profile"]
        and p["identity"]!=C.identity(p["pending_raw"])
        and p["native_contract"]==f["active_identity"]
        and len([row for row in f["reads"] if row["path"].startswith(str(f["package"])+"/")])==23)
    passed("real-helper-actual-three-field-native-inverse",active(f)==f["active_raw"]
        and f["active_identity"]!=C.identity(f["template_raw"]))
    proof=image.recheck(f["C"],{"inputs":f["inputs"],"producer":f["source_repo"]},image_value(f))
    passed("real-recheck-active-identity-and-disabled-template-remain-distinct",
        proof==f["proof"] and len(f["admit"].calls)==1
        and f["admit"].calls[0]["expected"]==f["active_identity"])
    static=[name for name in f["public"]["installed_package"] if name!=image.DYNAMIC_PROFILE]
    passed("exact22-static-one-dynamic-census",len(static)==22)
    for name in static:
        f=fixture();f["memory"][str(f["package"]/name)][0]+=b"\n"
        reject("static-source-mutation:"+name,lambda f=f:files(f))
    for field in C.FIELDS:
        f=fixture();f["memory"][str(f["package"]/image.DYNAMIC_PROFILE)][1]["physical"][field]+=1
        reject("dynamic-profile-physical-field:"+field,lambda f=f:files(f))
    f=fixture();f["memory"][str(f["package"]/image.DYNAMIC_PROFILE)][0]+=b" "
    reject("dynamic-profile-byte-change",lambda:files(f))
    f=fixture();f["installation"]["source_pending_runtime_profile"]+=" "
    reject("source-pending-profile-literal-mismatch",lambda:profile(f))
    for label,change in (
        ("profile-extra-field",lambda v:v.update(unplanned=True)),
        ("profile-schema",lambda v:v.update(schema="OTHER")),
        ("profile-spec",lambda v:v["spec"].update(sha256="0"*64)),
        ("profile-native",lambda v:v["native"].update(sha256="0"*64)),
        ("activation-source",lambda v:v["activation"]["source"].update(sha256="0"*64)),
        ("activation-report",lambda v:v["activation"]["complete_gate_report"].update(sha256="0"*64)),
        ("activation-admission",lambda v:v["activation"]["complete_admission"].update(sha256="0"*64)),
        ("activation-extra-field",lambda v:v["activation"].update(unplanned=True)),
        ("activation-training-qualification",lambda v:v["activation"].update(Module_application_qualified=True)),
    ):
        f=fixture();value=C.decode(f["installation"]["complete_installed_runtime_profile"])
        change(value);f["installation"]["complete_installed_runtime_profile"]=C.encode(value).decode()
        reject(label,lambda f=f:profile(f))
    f=fixture();f["installation"]["complete_native_admission"]["sha256"]="0"*64
    reject("whole-admission-identity",lambda:profile(f))
    f=fixture();f["installation"]["complete_native_admission_report"]["Training_application_qualified"]=True
    reject("no-training-qualification-by-installation",lambda:profile(f))
    f=fixture();f["public"]["installed_package"]["extra.py"]=dict(
        path="extra.py",blob_sha="b"*40,bytes=1,sha256="0"*64)
    reject("no-second-installed-exception",lambda:profile(f))
    f=fixture();del f["installation"]["installed_files"]["heptatorch/NON_NATIVE_static_00.py"]
    reject("missing-static-installed-file",lambda:files(f))
    f=fixture();value=C.decode(f["installation"]["complete_installed_runtime_profile"])
    value["activation"]["native_contract"]=C.identity(f["template_raw"])
    f["installation"]["complete_installed_runtime_profile"]=C.encode(value).decode()
    p=profile(f)
    reject("profile-cannot-send-template-identity-to-active-read",
           lambda:active(f,expected=p["native_contract"]))
    for label,change in (
        ("active-fourth-field",lambda v:v.update(all_other_fields=[1,2,4])),
        ("active-relaxed-limit",lambda v:v.update(strict_external_call_limit=32769)),
        ("active-new-key",lambda v:v.update(unplanned=True)),
        ("active-source-change",lambda v:v["candidate_source"].update(sha256="0"*64)),
        ("active-status-change",lambda v:v.update(status="OTHER")),
        ("active-source-qualification-missing",lambda v:v.update(actual_source_qualification=None)),
        ("active-disabled",lambda v:v.update(native_execution_enabled=False)),
        ("active-boolean-coercion",lambda v:v.update(native_execution_enabled=1)),
    ):
        f=fixture();value=C.decode(f["active_raw"]);change(value);raw=native_bytes(value)
        reject(label,lambda f=f,raw=raw:active(f,expected=C.identity(raw),raw=raw))
    f=fixture()
    reject("native-expectation-is-exact-pair",lambda:active(f,expected=dict(f["active_identity"],blob_sha="a"*40)))
    reject("native-expectation-not-bool",lambda:active(f,expected=dict(f["active_identity"],bytes=True)))
    reject("native-expectation-hash",lambda:active(f,expected=dict(f["active_identity"],sha256="BAD")))
    reject("active-read-rejects-disabled-template-bytes",
           lambda:active(f,expected=C.identity(f["template_raw"]),raw=f["template_raw"]))
    value=C.decode(f["active_raw"]);raw=native_bytes(dict(reversed(list(value.items()))))
    reject("native-complete-serialized-inverse-order",lambda:active(f,expected=C.identity(raw),raw=raw))
    f=fixture();image_before=image_value(f);f["memory"][str(f["working"])][0]+=b" "
    reject("real-recheck-changed-active-contract",lambda:image.recheck(
        f["C"],{"inputs":f["inputs"],"producer":f["source_repo"]},image_before))
    passed("changed-active-contract-refuses-before-admission",f["admit"].calls==[])
    f=fixture();image_before=image_value(f)
    f["memory"][str(f["package"]/image.DYNAMIC_PROFILE)][0]+=b" "
    reject("real-recheck-changed-installed-profile",lambda:image.recheck(
        f["C"],{"inputs":f["inputs"],"producer":f["source_repo"]},image_before))
    f=fixture();image_before=image_value(f)
    f["memory"][str(f["package"]/"heptatorch/NON_NATIVE_static_00.py")][0]+=b" "
    reject("real-recheck-changed-static-file",lambda:image.recheck(
        f["C"],{"inputs":f["inputs"],"producer":f["source_repo"]},image_before))
    return checks



def repository_role_controls(C,image):
    """NON_NATIVE: invoke the actual role selector; no admission, child or image read."""
    checks=[]
    def passed(name,ok):
        C.need(ok,name)
        checks.append(dict(name=name,passed=True,domain="NON_NATIVE",scope="repository-roles"))
    def reject(name,value):
        try:
            image.installation_roots(C,C.ROOT,value)
        except (ValueError,TypeError,KeyError,OSError):
            checks.append(dict(name=name,passed=True,rejected=True,domain="NON_NATIVE",scope="repository-roles"))
        else:
            raise ValueError("repository role refusal did not occur: "+name)
    source=C.ROOT
    active=C.ROOT/"tests"
    value=dict(source_root=str(source),native_source_repository=str(active))
    actual=image.installation_roots(C,source,value)
    passed("actual-selector-preserves-two-existing-canonical-roles",actual==(source,active) and source!=active)
    reject("source-root-cannot-be-substituted-with-active",dict(value,source_root=str(active)))
    reject("relative-active-root-refused",dict(value,native_source_repository="."))
    reject("noncanonical-active-parent-refused",dict(value,native_source_repository=str(active/"..")))
    reject("missing-native-role-refused",dict(source_root=str(source)))
    return checks

def current_declaration_controls(C,image,config):
    """Explicit NON_NATIVE declarations exercise the production pure selector."""
    fixed=config["required_current_image"]
    value=dict(schema=image.SCHEMA,source_contract=copy.deepcopy(fixed["source_contract"]),
        native_contract=copy.deepcopy(fixed["native_contract"]),
        required_HIA_bodies=copy.deepcopy(config["required_HIA_bodies"]))
    C.need(image.require_current_declarations(C,config,value) is fixed,
           "same current3997 declarations selected without reads or actual admission")
    checks=[dict(name="exact3997-declaration-selector",passed=True,domain="NON_NATIVE")]
    mutations=[
        ("old3963-binding-schema",lambda v:v.update(schema="heptatorch.cumsum-typed.exact-image-binding.v1")),
        ("old3991-binding-schema",lambda v:v.update(schema="heptatorch.cumsum-typed3991.exact-image-binding.v1")),
        ("different-source-path",lambda v:v["source_contract"].update(path="NON_NATIVE/other/contract.json")),
        ("different-source-blob",lambda v:v["source_contract"].update(blob_sha="0"*40)),
        ("different-native-body",lambda v:v["native_contract"].update(sha256="0"*64)),
        ("old3963-global-body",lambda v:v["required_HIA_bodies"].update(f64ad_node_valid={"blob_sha":"ccab54c5771637a565821c6650aab0d5d0349dab","bytes":20569,"sha256":"4ffe97ef04633544a3073971c92572977ef822b43871665b37536f12233b77b6"})),
        ("missing-cumsum-body",lambda v:v["required_HIA_bodies"].pop("cumsumad_f64_v1_pullback")),
    ]
    for name,mutate in mutations:
        bad=copy.deepcopy(value);mutate(bad)
        try:
            image.require_current_declarations(C,config,bad)
        except (ValueError,TypeError,KeyError):
            checks.append(dict(name=name,passed=True,rejected=True,domain="NON_NATIVE"))
        else:
            raise ValueError("current3997 declaration rejection did not occur: "+name)
    return checks
