#!/usr/bin/env python3
"""Preserve complete arithmetic tests while explicitly versioning the unknown-opcode input."""
import argparse,ast,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
PINS={'public_f64_arithmetic':'3a3b94a106af23972dc18177bfb4ab996e0d87351a3f49412ca85ed4a53b0e3b',
      'same_f64_arithmetic':'b85c19db360a112650cde116b1de3790702a0a940b82465e5511045091063d5f'}
COUNTS={'public_f64_arithmetic':2541,'same_f64_arithmetic':5088}
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def functions(source):
    return {n.name:ast.get_source_segment(source,n) for n in ast.parse(source).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def derive(family):
    raw=(HERE/('basis-'+family+'.py')).read_bytes()
    assert identity(raw)['sha256']==PINS[family]
    original=raw.decode();source=original;edits=[]
    def edit(before,after,count,reason):
        nonlocal source
        assert before and before!=after and source.count(before)==count and after not in source,reason
        source=source.replace(before,after);edits.append(dict(before=before,after=after,count=count,reason=reason))
    previous=functions(original)
    new_module="""def module(path,name,bind):
    if Path(path).resolve()==(ROOT/'tools/current_runtime/qualification.py').resolve():
        bind(path)
        require(name in ('FAMILY_readback_build','FAMILY_build'),
            'only complete original arithmetic build admission redirects to the fixed combined image')
        return EXACT_QUALIFICATION
    bind(path);spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value)
    return value""".replace('FAMILY',family)
    edit(previous['module'],new_module,1,'exact image admission at the two original call sites')
    edit(previous['source_inverse'],'def source_inverse(built,inputs):\n    return EXACT_SOURCE_INVERSE(built,inputs)',1,
         'independent complete current-image source proof and separately retained historical source admission')
    edit("struct.pack('<8Q',125,n.wire.reference(1),0,0,0,0,0,0)",
         "struct.pack('<8Q',(1<<64)-1,n.wire.reference(1),0,0,0,0,0,0)",
         2 if family=='public_f64_arithmetic' else 1,'change only the unassigned suffix opcode in complete factory packets')
    edit('n.wire.packet([command,(125,left)])','n.wire.packet([command,((1<<64)-1,left)])',1,
         'change only the unassigned suffix opcode after a successful original arithmetic command')
    old_schema='heptatorch.'+family.replace('_','-')+'.native-observation.v1'
    new_schema='heptatorch.'+family.replace('_','-')+'.unknown-u64max-successor.native-observation.v1'
    edit(old_schema,new_schema,2,'a new report schema preserves the original failed execution identity')
    inverse=source
    for row in reversed(edits):
        assert inverse.count(row['after'])==row['count'];inverse=inverse.replace(row['after'],row['before'])
    assert inverse==original
    current=functions(source);assert current.keys()==previous.keys()
    changed=[name for name in previous if previous[name]!=current[name]]
    allowed={'module','source_inverse','factory_packet','compare','qualify','main'}
    if family=='public_f64_arithmetic':allowed.add('legacy_alias_packet')
    assert set(changed)==allowed
    for name in ('require','Observer','read_reference','allocation_control'):
        assert current[name]==previous[name]
    comparator=current['compare'].replace('n.wire.packet([command,((1<<64)-1,left)])','n.wire.packet([command,(125,left)])')
    assert comparator==previous['compare']
    for name in ('factory_packet','legacy_alias_packet'):
        if name in current:
            assert current[name].replace("struct.pack('<8Q',(1<<64)-1,n.wire.reference(1),0,0,0,0,0,0)",
                "struct.pack('<8Q',125,n.wire.reference(1),0,0,0,0,0,0)")==previous[name]
    for name in ('qualify','main'):assert current[name].replace(new_schema,old_schema)==previous[name]
    proof=dict(schema='heptatorch.f64-arithmetic.unknown-opcode-source-successor.v1',
        status='PASS_COMPLETE_ORIGINAL_SOURCE_INVERSE_ONLY',family=family,cases=COUNTS[family],
        original=identity(raw),derived=identity(source.encode()),edits=edits,changed_functions=changed,
        unchanged_functions=[name for name in previous if name not in allowed],
        whole_original_source_inverse=True,original_Observer_reference_and_allocation_helpers_unchanged=True,
        all_arithmetic_expected_bytes_and_metadata_unchanged=True,
        all_original_status_assertions_unchanged=True,all_original_case_recipes_unchanged=True,
        only_transaction_suffix_opcode_changed=True,old_suffix_opcode=125,new_suffix_opcode=(1<<64)-1,
        suffix_expected_status_before=4,suffix_expected_status_after=4,
        original_failed_reports_reclassified=False,native_executed=False,Torch_executed=False,
        numerical_qualification=False,full_pytorch_rewrite_complete=False)
    return source.encode(),proof
def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument('--family',choices=tuple(PINS),required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();source,proof=derive(a.family);a.output.mkdir(parents=True,exist_ok=False)
    (a.output/'driver.py').write_bytes(source)
    (a.output/'source-inverse.json').write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:proof[k] for k in ('status','family','cases','derived','changed_functions')}))
if __name__=='__main__':main()
