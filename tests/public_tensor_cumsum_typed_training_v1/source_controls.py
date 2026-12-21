"""Future CPython SOURCE controls. These create no native/Torch qualification."""
import copy
from pathlib import Path

def run(C,P,T,I,Q,plan,pending):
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
                              source_publication_commit=None,unchanged="NON_NATIVE complete template"))
    native_pin=dict(path="native/contract.json",blob_sha="a"*40,**C.identity(template_raw))
    template_pin=dict(native_pin,path="package/heptatorch/profiles/training-native-source-contract.json")
    public=dict(native_contract=native_pin,native_template=template_pin)
    binding=dict(native_contract=native_pin)
    active=C.decode(template_raw)
    active.update(native_execution_enabled=True,actual_source_qualification={"NON_NATIVE":True},
                  source_publication_commit="b"*40)
    active_raw=C.encode(active);template_reads=[]
    def package_read(pin):
        template_reads.append(copy.deepcopy(pin))
        C.need(pin==template_pin,"NON_NATIVE must read the frozen package template, not active path")
        return template_raw
    selected=I.read_native_template(C,package_read,binding,public)
    passed("active-contract-differs-with-three-fields",
        active_raw!=template_raw
        and {key for key in active if active[key]!=C.decode(template_raw)[key]}
            =={"native_execution_enabled","actual_source_qualification","source_publication_commit"})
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
    return dict(schema="heptatorch.cumsum-typed.CPython-SOURCE-controls.v1",
        status="PASS_FINITE_NON_NATIVE_CONTROLS",checks=checks,assertions=len(checks),
        actual_native_executed=False,actual_Torch_executed=False,
        fabricated_actual_receipts=False)
