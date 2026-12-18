#!/usr/bin/env python3
"""Adapt the completed math build controller to a complete public runtime build.

All eight underlying builder files, resource implementation, supervisor, tool
pins, limits, complete-input rereads and process terminal predicates remain.
Every textual controller adaptation has an executable whole-file inverse.
"""
from pathlib import Path
import hashlib
import json

HERE=Path(__file__).resolve().parent
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def derive(source,target,transforms):
    raw=(HERE/source).read_text();text=raw
    for before,after in transforms:
        if text.count(before)!=1:raise ValueError('exact controller transform '+before)
        text=text.replace(before,after,1)
    restored=text
    for before,after in reversed(transforms):
        if restored.count(after)!=1:raise ValueError('exact controller inverse '+after)
        restored=restored.replace(after,before,1)
    if restored!=raw:raise ValueError('entire controller inverse')
    (HERE/target).write_text(text)
    return dict(source=source,target=target,original=pin(raw.encode()),derived=pin(text.encode()),
        whole_original_file_inverse=True,transforms=[dict(before=b,after=a) for b,a in transforms])

def main():
    build=[
('"""Use unchanged full source/build gates for a separately identified math fixture."""',
 '"""Build the complete 3532-function public RMSprop production source twice."""'),
("FIXTURE={'bytes':185249,'sha256':'38eaaa7d7f6ecc3fc0c6a7842e31868fbb339ab95fc0314f66e8fbb133943610'}",
 "FIXTURE={'bytes':11464199,'sha256':'1b6aac54a8684a847a8f016b2459632114e269b09335e8edb0738f6243d07420'}"),
("PARENT={'bytes':11316532,'sha256':'5df78f18e9d8296457ecd1a226485342dd83ccb4a39f6af26b8ec751cad25c6f'}",
 "PARENT={'bytes':11334645,'sha256':'46f087409f845320d0179016ebec32aadb1392e483b42c1acf998d32c1fda4fe'}"),
("('parent','builder','compiler','linker','supervisor','reference','reference-custody','output')",
 "('parent','builder','compiler','linker','supervisor','output')"),
("result=dict(schema='heptatorch.rmsprop-math.paired-fixture-native.v1',status='FAIL_RETAINED',\n        fixture_only=True,whole_3487_runtime_qualified=False,public_RMSprop_API_qualified=False,full_PyTorch_rewrite_complete=False)",
 "result=dict(schema='heptatorch.owned-rmsprop-f32.paired-production-build.v1',status='FAIL_RETAINED',\n        fixture_only=False,whole_3532_runtime_built=False,public_RMSprop_API_qualified=False,full_PyTorch_rewrite_complete=False)"),
("        admit(a.reference,manifest['reference']);admit(a.reference_custody,manifest['reference_custody'])",
 "        need(manifest['source']==FIXTURE and manifest['production_parent']==PARENT,'complete production source identities')"),
("phase('source',HERE/'native_compose.py',['--parent',a.parent,'--builder',builder,'--output',source])",
 "phase('source',HERE/'compose.py',['--parent',a.parent,'--output',source])"),
("need(proof['fixture_source']==FIXTURE and proof['functions']==89 and proof['unchanged_math_function_count']==32 and\n             proof['unchanged_new_math_helper_count']==16 and proof['unchanged_owner_dependency_count']==52,\n             'complete finite fixture source derivation')",
 "need(proof['source']==FIXTURE and proof['functions']==3532 and proof['whole_parent_byte_inverse'] and\n             proof['unchanged_math_helpers']==16 and proof['unchanged_parent_functions']==3485 and\n             proof['complete_old_routes_retained'] and len(proof['added_functions'])==45,\n             'complete public production source derivation')"),
("'--owners',part/'owners.hepta','--name','rmsprop-finite-mathematics-only','--prefix','rmspropmath','--output',units]",
 "'--owners',part/'owners.hepta','--name','owned-rmsprop-public3532','--prefix','rmsprop3532','--output',units]"),
("build['functions']==89", "build['functions']==3532"),
    ]
    original=(HERE/'basis-native-build.py').read_text()
    start=original.index("        numeric=a.output/'native-math'")
    end=original.index("        for name,expected in zip(('native-first','native-second'),products):",start)
    build.append((original[start:end],"        # Public finite-value observation runs separately against this exact paired image.\n"))
    start=original.index("        result.update(status='PASS_PAIRED_NATIVE_AND_FINITE_RMSPROP_MATH_ONLY'")
    end=original.index("    except BaseException:",start)
    build.append((original[start:end],"""        result.update(status='PASS_PAIRED_COMPLETE_PUBLIC_RUNTIME_BUILD_ONLY',source=FIXTURE,functions=3532,units=count,
            native=builds['native-first']['native'],builds=builds,complete_products_identical=True,
            native_limits_unchanged=True,inputs_unchanged=True,inputs=inputs,
            whole_3532_runtime_built=True,HIA_native_executed=False)
"""))
    build.append(("return int(result['status']!='PASS_PAIRED_NATIVE_AND_FINITE_RMSPROP_MATH_ONLY')",
                  "return int(result['status']!='PASS_PAIRED_COMPLETE_PUBLIC_RUNTIME_BUILD_ONLY')"))
    resource=[
('"""Wrap the finite-math fixture in the unchanged complete sampled resource gate."""',
 '"""Wrap the complete public RMSprop production build in the unchanged resource gate."""'),
("('parent','builder','compiler','linker','supervisor','reference','reference-custody','repository','output')",
 "('parent','builder','compiler','linker','supervisor','repository','output')"),
("report=dict(schema='heptatorch.rmsprop-math.sampled-native-fixture.v1',status='FAIL_RETAINED',\n        fixture_only=True,whole_3487_runtime_qualified=False,public_RMSprop_API_qualified=False,full_PyTorch_rewrite_complete=False)",
 "report=dict(schema='heptatorch.owned-rmsprop-f32.sampled-production-build.v1',status='FAIL_RETAINED',\n        fixture_only=False,whole_3532_runtime_built=False,public_RMSprop_API_qualified=False,full_PyTorch_rewrite_complete=False)"),
("        admit(a.reference,manifest['reference']);admit(a.reference_custody,manifest['reference_custody'])",
 "        need(manifest['functions']==3532,'complete new production source inventory')"),
("str(HERE/'native_build.py')", "str(HERE/'build.py')"),
("('parent','builder','compiler','linker','supervisor','reference','reference_custody')",
 "('parent','builder','compiler','linker','supervisor')"),
("need(paired['status']=='PASS_PAIRED_NATIVE_AND_FINITE_RMSPROP_MATH_ONLY' and paired['complete_products_identical'] and\n             paired['inputs_unchanged'] and paired['native_limits_unchanged'] and paired['cases']==26 and\n             paired['snapshots']==124 and paired['exact_word_comparisons']==1931 and paired['differences']==0,\n             'complete unchanged paired fixture plus all finite comparisons')",
 "need(paired['status']=='PASS_PAIRED_COMPLETE_PUBLIC_RUNTIME_BUILD_ONLY' and paired['complete_products_identical'] and\n             paired['inputs_unchanged'] and paired['native_limits_unchanged'] and paired['functions']==3532 and\n             paired['whole_3532_runtime_built'] and not paired['public_RMSprop_API_qualified'],\n             'complete unchanged production paired build, with numerical qualification kept separate')"),
    ]
    original=(HERE/'basis-native-resource.py').read_text()
    start=original.index("        report.update(status='PASS_RESOURCE_OBSERVED_NATIVE_FINITE_RMSPROP_MATH_ONLY'")
    end=original.index("    except BaseException:",start)
    resource.append((original[start:end],"""        report.update(status='PASS_RESOURCE_OBSERVED_PAIRED_PUBLIC_RUNTIME_BUILD_ONLY',source=paired['source'],native=paired['native'],
            functions=paired['functions'],units=paired['units'],whole_3532_runtime_built=True,
            paired_report=pin(paired_raw),resource_report=pin(resource_raw),
            all_inputs_unchanged=True,complete_input_count=len(inputs),all_original_resource_limits_preserved=True,
            whole_original_resource_implementation_unchanged=True,whole_original_supervisor_unchanged=True,
            sample_count=resources['sample_count'],final_resource=final,HIA_native_executed=False)
"""))
    resource.append(("return int(report['status']!='PASS_RESOURCE_OBSERVED_NATIVE_FINITE_RMSPROP_MATH_ONLY')",
       "return int(report['status']!='PASS_RESOURCE_OBSERVED_PAIRED_PUBLIC_RUNTIME_BUILD_ONLY')"))
    rows=[derive('basis-native-build.py','build.py',build),derive('basis-native-resource.py','resource_build.py',resource)]
    (HERE/'build-controller-derivations.json').write_text(json.dumps(rows,sort_keys=True,indent=2)+'\n')
    print(json.dumps([dict(path=x['target'],identity=x['derived'],whole_inverse=x['whole_original_file_inverse']) for x in rows]))

if __name__=='__main__':main()
