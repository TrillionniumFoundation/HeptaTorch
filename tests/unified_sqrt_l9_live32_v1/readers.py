#!/usr/bin/env python3
"""Exact historical Live32 readers with explicit new-image owner selection."""
import ast
import json
from pathlib import Path
import types

import archive

OWNER_SHA="67d0f09abbe06080a668b1c09454ead1a7fc01adb32a91f96af1cf80fe165d1f"
FROZEN_OWNER_SHA="c39600e7c37dea390f88cf9e74d86dfa924301456e0f32e127d82c98ad6778b0"
READBACK_SHA="5167d530c3cdc69b2a49401801dd85f959fc4ebebf32c4cb156bd345f7064a0b"
RUNNER_SHA="d736aa026f10ca5db6cbb887eab328412b1befb3c5788fce5269b128b3dae7f0"
CURRENT_EDITS=((b"functions == 2019",b"functions == 2662",1),
               (b"live32-current2019-UNBOUND",b"live32-current2662-UNBOUND",1))
FROZEN_EDITS=[['HTSINT01','HTSINT02',2],['HTOSIN01','HTOSIN02',2],
    ['functions == 699','functions == 2019',1],
    ['sum-integral-source01-UNBOUND-699','live32-current2019-UNBOUND',1],
    ['sum-integral-source01-%d-preserved47-48','live32-current%d-full-owner',1],
    ['heptatorch.sum-integral-owner-source01.v1','heptatorch.live32-current701-owner.v1',1]]


def declarations(raw):
    text=raw.decode()
    return {node.name:ast.get_source_segment(text,node) for node in ast.parse(text).body
            if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}


def derive_owner(history,report,output,current_source,current_image):
    path=archive.ORIGINAL+"/executed-owner.py"
    raw=history.read(path,dict(sha256=OWNER_SHA))
    proof=report["owner_source_inverse"]
    archive.need(proof["executed_sha256"]==OWNER_SHA and proof["frozen_sha256"]==FROZEN_OWNER_SHA
        and proof["edits"]==FROZEN_EDITS and proof["whole_file_inverse_exact"] is True
        and proof["all_original_84Q_predicates_retained"] is True,"complete fixed historical owner inverse")
    frozen=history.read("run/qualification/native/source/frozen/owner_integral.py",dict(sha256=FROZEN_OWNER_SHA))
    restored=raw
    for before,after,count in reversed(FROZEN_EDITS):
        archive.need(restored.count(after.encode())==count,"whole historical inverse edit count")
        restored=restored.replace(after.encode(),before.encode())
    archive.need(restored==frozen,"whole historical owner inverses to original frozen84Q checker")
    current=raw
    for before,after,count in CURRENT_EDITS:
        archive.need(current.count(before)==count,"one exact current owner profile edit")
        current=current.replace(before,after)
    inverse=current
    for before,after,count in reversed(CURRENT_EDITS):
        archive.need(inverse.count(after)==count,"one exact current owner inverse edit")
        inverse=inverse.replace(after,before)
    archive.need(inverse==raw,"complete current owner inverse to historical2019 checker")
    before,after=declarations(raw),declarations(current)
    archive.need(set(before)==set(after) and {n for n in before if before[n]!=after[n]}=={"bind_profile"},
                 "every complete function/class except explicit bind_profile remains byte-identical")
    historical=archive.load(history.root/path,raw,"legacy_live32_original_owner2019")
    historical.bind_profile(archive.HISTORICAL_SOURCE,archive.HISTORICAL_IMAGE,2019)
    current_path=output/"executed-owner2662.py"
    current_path.write_bytes(current)
    selected=archive.load(current_path,current,"legacy_live32_current_owner2662")
    selected.bind_profile(current_source,current_image,2662)
    result=dict(schema="heptatorch.live32.successor-owner-inverse.v1",historical=archive.identity(raw),
        original_frozen=archive.identity(frozen),current=archive.identity(current),
        complete_current_to_historical_inverse=True,complete_historical_to_frozen_inverse=True,
        all_declarations_except_bind_profile_byte_identical=True,
        unchanged_declarations=sorted(set(before)-{"bind_profile"}),
        edits=[dict(before=a.decode(),after=b.decode(),count=n)for a,b,n in CURRENT_EDITS],
        historical_edits=FROZEN_EDITS,all_original84Q_and_eight_table_predicates_retained=True,
        full_private_allocation_transition_ledger_claimed=False)
    return historical,selected,result


def load_historical_runner(history,report):
    name="run/qualification/native/source/run.py"
    raw=history.read(name,dict(sha256=RUNNER_SHA))
    runner=archive.load(history.root/name,raw,"legacy_live32_historical_census")
    # The historical command selected these globals before check_actual.
    # Only the fixed historical report is checked here; no old native process
    # or Torch interpreter is started and no new image inherits qualification.
    runner.SOURCE=archive.HISTORICAL_SOURCE;runner.IMAGE=archive.HISTORICAL_IMAGE
    original_raw=history.read(archive.ORIGINAL+"/original-report.json",report["original_report"])
    original=json.loads(original_raw)
    runner.check_actual(original,report["native_children_actual"])
    archive.need(report["case_plan"]==runner.PLAN,"all thirty-two original ordered trajectories")
    for key in ("frames","exact_binary32_words","serialized_state_bytes","absolute_version_comparisons",
                "gradient_presence_comparisons","oracle_provenance"):
        archive.need(report[key]==original[key],"historical aggregate and independent reference binding: "+key)
    return runner,dict(source=archive.identity(raw),original_report=archive.identity(original_raw),
        complete_unchanged_check_actual_executed=True,historical_identity_selection_explicit=True,
        original_order=runner.PLAN,fresh_Torch_execution=False,historical_native_reexecuted=False)


def load_readback(repository,inputs,runner):
    path=Path(repository)/"tests/current_runtime_live32_readback.py"
    raw=inputs.read(path,dict(sha256=READBACK_SHA))
    before=b"from current_runtime_admission import SOURCE, IMAGE, require, sha"
    after=b"SOURCE, IMAGE, require, sha = HISTORICAL_READER_HELPERS"
    archive.need(raw.count(before)==1,"one explicit historical helper import")
    derived=raw.replace(before,after,1)
    archive.need(derived.replace(after,before,1)==raw and declarations(derived)==declarations(raw),
                 "whole readback source inverse; every original parser/checker function byte-identical")
    module=types.ModuleType("legacy_live32_original_frame_and_owner_readback")
    module.__file__=str(path)
    module.HISTORICAL_READER_HELPERS=(archive.HISTORICAL_SOURCE,archive.HISTORICAL_IMAGE,runner.need,runner.sha)
    exec(compile(derived,str(path)+":explicit-historical-helper-selection","exec",dont_inherit=True,optimize=0),module.__dict__)
    proof=dict(schema="heptatorch.live32.successor-readback-import-inverse.v1",original=archive.identity(raw),
        derived=archive.identity(derived),complete_source_inverse=True,all_original_function_bodies_unchanged=True,
        parser="read_frame",owner_reader="owner_observation",original_helpers=RUNNER_SHA,
        read_frame_and_owner_observation_are_complete_original_bodies=True,
        unrelated_old_image_build_admission_not_executed=True,
        replacement=dict(before=before.decode(),after=after.decode()))
    return module,proof


class HistoricalInputs:
    def __init__(self,history):
        self.history=history

    def bind(self,path,sha=None):
        relative=str(Path(path).resolve(strict=True).relative_to(self.history.root.resolve(strict=True)))
        return self.history.read(relative,dict(sha256=sha)if sha else None)
