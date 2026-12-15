#!/usr/bin/env python3
"""Bind all92 actual records with the entire unchanged17482-file custody contract."""
import types
from pathlib import Path
import support
HERE=Path(__file__).resolve().parent
ORIGINAL_SHA="89ebfd9c9890024d5f6510fb965fdb526fc0d669da477f384756c2d367fa977a"
def derive():
    path=HERE/"frozen/reference_binding2230.py";raw=path.read_bytes()
    support.need(support.sha(raw)==ORIGINAL_SHA,"whole frozen actual88 private-reference custody reader")
    changes=[
      ('heptatorch.cross-family-views.reference88-custody.v1','heptatorch.cross-family-terminal-add.reference92-custody.v1',1),
      ('PASS_ACTUAL_PRIVATE_TORCH88_WITH_FULL_CUSTODY','PASS_ACTUAL_PRIVATE_TORCH92_WITH_FULL_CUSTODY',1),
      ('complete actual fixed88 custody','complete actual fixed92 custody',1),
      ('actual-Torch88','actual-Torch92',4),
      ('PASS_ACTUAL_PRIVATE_TORCH88_CAPTURE','PASS_ACTUAL_PRIVATE_TORCH92_CAPTURE',1),
      ('actual["cases"]==88 and actual["supported"]==80','actual["cases"]==92 and actual["supported"]==64 and actual["native_domain_refusals"]==28',1),
      ('("status","cases","backwards","full17_snapshots","fields")','("status","cases","backwards","backward_attempts","full17_snapshots","fields")',1),
      ('original_cases=88,implementation_supported=80,implementation_refusals=8','original_cases=92,implementation_supported=64,implementation_refusals=28',1),
      ('    expected={"report.json","producer.py","payload.json","quiet.stdout","quiet.stderr",',
       '    need(custody.identity(root/"producer.py")==custody.identity(support.HERE/"collect_exact.py"),"entire exact actually executed outer producer")\n'
       '    need(json.loads((root/"payload.json").read_bytes())=={n:(support.HERE/n).read_text()for n in("cases.py","reference.py","snapshot.py")},"entire original actual producer request")\n'
       '    need(outer["producer_adaptation"]["whole_original_producer_inverse"]and outer["producer_adaptation"]["original_sha256"]=="b1b28f07e27c4efffc4fd90d612d0b35d2c9f5c5a86aee1634d6e82594c63089","complete original full-custody collector inverse")\n'
       '    expected={"report.json","producer.py","payload.json","quiet.stdout","quiet.stderr",',1)]
    derived=raw
    for before,after,count in changes:
        support.need(derived.count(before.encode())==count,"exact actual-reference scope context")
        derived=derived.replace(before.encode(),after.encode())
    inverse=derived
    for before,after,count in reversed(changes):
        support.need(inverse.count(after.encode())==count,"exact reference-reader inverse context")
        inverse=inverse.replace(after.encode(),before.encode())
    support.need(inverse==raw,"entire old actual reference reader recovered byte for byte")
    proof=dict(schema="heptatorch.cross-family-terminal-add.reference-reader-adapter.v1",original_sha256=ORIGINAL_SHA,
        derived_sha256=support.sha(derived),declared_changes=len(changes),complete_original_reference_reader_inverse=True,
        all17482_private_files_all12567_wheel_members_all4914_python_dependency_predicates_unchanged=True,
        all_actual_supervisor_argv_EOF_stream_and_cleanup_predicates_unchanged=True,
        explicit92_source_population_and_additional_exact_outer_producer_binding=True)
    return path,derived,proof
def bind(directory):
    path,raw,proof=derive()
    module=types.ModuleType("terminal_Add92_full_reference_reader");module.__file__=str(path)
    exec(compile(raw,str(path)+":actual-terminal-Add92","exec",dont_inherit=True,optimize=0),module.__dict__)
    result=module.bind(directory);result["Add_reference_reader_derivation"]=proof
    return result
