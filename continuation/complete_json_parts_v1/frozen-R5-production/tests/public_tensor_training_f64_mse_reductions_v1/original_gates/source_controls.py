"""Finite NON_NATIVE controls for exact source roles and original complete JSON bytes."""
from pathlib import Path


def proof_parts_reader_controls(C,inputs,spec,out,report):
    """Actual bound reader and real temporary files; no image admission or process execution."""
    rows=report["complete_proof_parts_reader_control_results"]
    common_path="tests/public_tensor_cumsum_typed_training3997_v1/common.py"
    common_pin=spec["production_files"][common_path]
    parts=inputs.module(C.relative(C.ROOT,common_path),common_pin,"proof_parts_control_typed_common")
    gate_pin=spec["mse_modules"]["supervisor"]
    gate=inputs.module(C.relative(C.ROOT,gate_pin["path"]),gate_pin,"proof_parts_control_actual_mse_gate")
    root=Path(out)/"proof-parts-reader-controls";root.mkdir()
    def record(label,operation,refusal=False):
        row=dict(name=label,classification="NON_NATIVE_REAL_FILE_IO",
                 refusal_expected=refusal,passed=False)
        rows.append(row)
        try:
            row["complete_return"]=operation(row)
        except (ValueError,TypeError,KeyError,OSError) as error:
            row["complete_error"]=C.error(error)
            C.need(refusal,"unexpected actual parts-reader rejection: "+label)
            row["passed"]=True
        else:
            C.need(not refusal,"required actual parts-reader rejection did not occur: "+label)
            row["passed"]=True
    def fixture(label,value,row):
        directory=root/label;directory.mkdir()
        progress={}
        row["complete_storage_progress"]=progress
        receipt=parts.write_complete_json_parts(directory/"new-image-before.json",value,progress)
        row["complete_receipt"]=receipt
        return directory,receipt,C.Inputs()
    small=dict(metadata=dict(shape=(2,),strides=(1,)),words=["0000000000000000","8000000000000000"])
    original=C.encode(small)
    def complete_small(row):
        directory,receipt,observed=fixture("complete-small",small,row)
        C.need(gate.verify_typed126_image_parts(C,observed,spec,directory,
            "new-image-before.json",receipt,small) is True,
            "the actual predecessor helper accepts all complete original proof bytes")
        C.need(type(small["metadata"]["shape"]) is tuple and C.encode(small)==original,
            "tuple-bearing caller proof stays unchanged")
        return dict(complete_input_facts=observed.recheck(),
                    complete_original_json_utf8=original.decode("utf-8","strict"))
    record("actual-bound-reader-retains-entire-tuple-bearing-proof",complete_small)
    def complete_large(row):
        value=dict(payload="p"*((1<<24)+37),words=["8000000000000000"])
        directory,receipt,observed=fixture("complete-large",value,row)
        C.need(gate.verify_typed126_image_parts(C,observed,spec,directory,
            "new-image-before.json",receipt,value) is True,
            "the actual predecessor helper accepts an over-cap complete proof via bounded parts")
        members=row["complete_storage_progress"]["complete_parts"]
        C.need(len(members)==17 and all(part["file"]["path"] in observed.rows for part in members)
            and str(directory/"new-image-before.json") in observed.rows,
            "all seventeen complete physical members and their manifest enter original input custody")
        return dict(logical_identity=C.identity(C.encode(value)),
                    complete_input_facts=observed.recheck(),physical_parts=len(members))
    record("actual-bound-reader-over16MiB-seventeen-parts",complete_large)
    def old_receipt(row):
        directory=root/"old-single-file";directory.mkdir()
        fact=C.write(directory/"new-image-before.json",small)
        row["complete_original_single_file_receipt"]=fact
        return gate.verify_typed126_image_parts(C,C.Inputs(),spec,directory,
            "new-image-before.json",fact,small)
    record("ordinary-file-receipt-cannot-masquerade-as-parts",old_receipt,True)
    def digest_only(row):
        directory,receipt,observed=fixture("digest-only",small,row)
        bad={key:receipt[key] for key in ("schema","logical_identity")}
        row["complete_changed_receipt"]=bad
        return gate.verify_typed126_image_parts(C,observed,spec,directory,
            "new-image-before.json",bad,small)
    record("logical-digest-without-complete-physical-parts-refused",digest_only,True)
    def different_proof(row):
        directory,receipt,observed=fixture("different-proof",small,row)
        changed=dict(small,words=["8000000000000000","8000000000000000"])
        row["complete_expected_json_utf8"]=C.encode(changed).decode("utf-8","strict")
        return gate.verify_typed126_image_parts(C,observed,spec,directory,
            "new-image-before.json",receipt,changed)
    record("any-original-proof-word-difference-refused",different_proof,True)
    def conflicting_source(row):
        directory,receipt,observed=fixture("conflicting-source",small,row)
        wrong=C.decode(C.encode(spec))
        wrong["production_files"][common_path]["sha256"]="0"*64
        row["complete_wrong_common_pin"]=wrong["production_files"][common_path]
        return gate.verify_typed126_image_parts(C,observed,wrong,directory,
            "new-image-before.json",receipt,small)
    record("conflicting-producer-reader-source-identity-refused",conflicting_source,True)
    def changed_after_read(row):
        directory,receipt,observed=fixture("changed-after-read",small,row)
        C.need(gate.verify_typed126_image_parts(C,observed,spec,directory,
            "new-image-before.json",receipt,small) is True,"initial complete reader acceptance")
        row["complete_input_facts_before"]=observed.recheck()
        part=Path(row["complete_storage_progress"]["complete_parts"][0]["file"]["path"])
        raw=part.read_bytes();part.write_bytes(raw+b" ")
        row["complete_changed_member"]=C.whole(part)[1]
        return observed.recheck()
    record("later-part-change-rejected-by-original-input-recheck",changed_after_read,True)
    C.need(len(rows)==7 and all(row["passed"] for row in rows),
        "seven independently counted real bound-reader SOURCE controls")
    report["complete_proof_parts_reader_controls"]=len(rows)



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
