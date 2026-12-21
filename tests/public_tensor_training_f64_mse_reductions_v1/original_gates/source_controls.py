"""Finite NON_NATIVE controls for exact source roles and original complete JSON bytes."""
from pathlib import Path


def run(C, spec, public_raw):
    cases=[]
    def require(ok,message):
        C.need(ok,message)
    def record(name,operation,refusal=False):
        row=dict(name=name,domain="NON_NATIVE_EXACT_SOURCE",passed=False,refusal_expected=refusal)
        cases.append(row)
        try:
            value=operation()
            row["complete_return"]=value
        except (ValueError,TypeError,KeyError,OSError) as error:
            row["complete_error"]=C.error(error)
            require(refusal,name+" unexpectedly rejected")
            row["passed"]=True
        else:
            require(not refusal,name+" did not reject")
            row["passed"]=True
    original=dict(metadata=dict(dtype=4,shape=(2,2),strides=(2,1)),
                  exchanges=[(18,11)],words=["8000000000000000","3ff0000000000000"])
    before=C.encode(original)
    original_whole=C.whole
    def saved_control(raw,change_physical=False):
        path="/NON_NATIVE/original-gates/complete.json"
        fact=dict(path=path,identity=C.identity(raw),
                  physical={key:(len(raw) if key=="st_size" else 23) for key in C.FIELDS})
        reads=[]
        def fake_whole(name,expected=None):
            require(str(name)==path,"explicit NON_NATIVE saved path")
            require(expected is None or expected==C.identity(raw),"entire NON_NATIVE byte identity")
            answer=dict(fact,physical=dict(fact["physical"]))
            if change_physical:
                answer["physical"]["st_mtime_ns"]+=1
            return raw,answer
        class Inputs:
            def read(self,name,expected=None):
                reads.append(dict(path=str(name),expected=expected))
                return fake_whole(name,expected)[0]
        C.whole=fake_whole
        try:
            result=C.verify_complete_saved_value(Inputs(),fact,original)
            require(C.encode(original)==before and type(original["metadata"]["shape"]) is tuple
                    and type(original["exchanges"][0]) is tuple,
                    "the complete original return has not been normalized or mutated")
            return dict(accepted=result,complete_original_encoding=before.decode("utf-8"),
                        complete_saved_encoding=raw.decode("utf-8"),complete_reads=reads,
                        direct_decoded_equality=C.decode(raw)==original)
        finally:
            C.whole=original_whole
    record("tuple-bearing-original-accepted-by-all-encoded-bytes",lambda:saved_control(before))
    changed=dict(original,words=["0000000000000000","3ff0000000000000"])
    record("changed-original-numerical-field-refused",lambda:saved_control(C.encode(changed)),True)
    record("same-value-different-complete-serialization-refused",lambda:saved_control(before+b" "),True)
    record("duplicate-JSON-field-refused",lambda:saved_control(b'{"value":1,"value":2}\n'),True)
    record("changed-original-physical-field-refused",lambda:saved_control(before,True),True)
    require(C.whole is original_whole,"the actual complete input reader is restored")
    class DeclarationInput:
        def read(self,path,expected=None):
            pin=spec["public_installation_contract"]
            require(Path(path)==C.relative(C.ROOT,pin["path"]) and expected==pin,
                    "only the actual complete immutable installation declaration is supplied")
            require(C.identity(public_raw)=={key:pin[key] for key in ("bytes","sha256")},
                    "complete actual installation declaration bytes")
            return public_raw
    installed=dict(status="PASS_TRAINING_UNIFIED_INSTALLATION_NEW_IMAGE_ADMITTED_UNEXECUTED",
                   source_contract=C.identity(public_raw),source_root=str(C.ROOT),
                   native_source_repository=str(C.ROOT/"tests"))
    record("actual-role-selector-accepts-immutable-and-active-roots",
        lambda:C.validate_installation_context(DeclarationInput(),spec,installed,C.ROOT/"tests"))
    wrong=dict(installed,source_contract=C.identity(C.encode(spec)))
    record("execution-contract-is-not-installation-contract",
        lambda:C.validate_installation_context(DeclarationInput(),spec,wrong,C.ROOT/"tests"),True)
    wrong_source=dict(installed,source_root=str(C.ROOT/"tests"))
    record("active-root-cannot-replace-immutable-source-root",
        lambda:C.validate_installation_context(DeclarationInput(),spec,wrong_source,C.ROOT/"tests"),True)
    wrong_active=dict(installed,native_source_repository=str(C.ROOT))
    record("CLI-active-root-must-equal-installation-active-root",
        lambda:C.validate_installation_context(DeclarationInput(),spec,wrong_active,C.ROOT/"tests"),True)
    require(len(cases)==9 and all(row["passed"] for row in cases),"all finite actual-source controls")
    return dict(schema="heptatorch.public3997.original-gates.NON_NATIVE-controls.v1",
                status="PASS_FINITE_EXACT_SOURCE_CONTROLS",cases=cases,assertions=len(cases),
                actual_native=False,actual_Torch=False,actual_subprocesses=0,
                original135_or126_or21_orShared_executed=False)
