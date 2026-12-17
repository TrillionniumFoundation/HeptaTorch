from pathlib import Path
import ast,hashlib,json,shutil,types

root=Path(__file__).resolve().parent
mother=Path('/workspace/scratch/c10d27f434b9/multizero2841-gates-v1/fixture')
original=(mother/'multizero96.py').read_bytes()
assert hashlib.sha256(original).hexdigest()=='ab65b385b3d1e78ebbabac49744ff551f6a94f885e3017310c9c727e8189f1fc'
replacement=(root/'population.py').read_text()
def bodies(text):
    lines=text.splitlines(keepends=True)
    return {n.name:(''.join(lines[n.lineno-1:n.end_lineno]),n.lineno,n.end_lineno)
            for n in ast.parse(text).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
def replace_functions(text,old,new):
    lines=text.splitlines(keepends=True)
    for name in sorted(new,key=lambda n:old[n][1],reverse=True):
        start,end=old[name][1:]
        lines[start-1:end]=[new[name][0]]
    return ''.join(lines)
before=bodies(original.decode());changed=bodies(replacement)
assert set(changed)=={'geometry','cases','seed_words'}
derived=replace_functions(original.decode(),before,changed)
labels={
 'PASS_FRESH_PINNED_LOADED_TORCH_MULTI_ZERO96_REFERENCE':'PASS_FRESH_PINNED_LOADED_TORCH_ZERO_POSITIVE_OVERLAP96_REFERENCE',
 'PASS_FINITE_MULTI_ZERO96_NATIVE_STRESS':'PASS_FINITE_ZERO_POSITIVE_OVERLAP96_NATIVE_STRESS',
 'FAIL_FINITE_MULTI_ZERO96_NATIVE_STRESS':'FAIL_FINITE_ZERO_POSITIVE_OVERLAP96_NATIVE_STRESS',
}
for old,new in labels.items():
    assert old in derived;derived=derived.replace(old,new)
reversed_labels=derived
for old,new in labels.items():reversed_labels=reversed_labels.replace(new,old)
inverse=replace_functions(reversed_labels,bodies(reversed_labels),{n:before[n]for n in changed})
assert inverse.encode()==original
fixture=root/'fixture';fixture.mkdir(exist_ok=False)
(fixture/'zero-positive-overlap96.py').write_text(derived)
(fixture/'basis-multizero96.py').write_bytes(original)
shutil.copytree(mother/'source',fixture/'source')
module=types.ModuleType('new_population_source_only');module.__file__=str(fixture/'zero-positive-overlap96.py')
exec(compile(derived,module.__file__,'exec',dont_inherit=True,optimize=0),module.__dict__)
rows=module.cases()
for case in rows:
    for step in range(3):module.seed_geometry(case,step)
after=bodies(reversed_labels)
same=[name for name in before if name not in changed]
assert all(before[n][0]==after[n][0]for n in same)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
report=dict(status='PASS_COMPLETE_OBSERVER_SOURCE_INVERSE_AND_POPULATION',
    original=pin(original),derived=pin(derived.encode()),modified_functions=sorted(changed),
    unchanged_complete_functions=same,status_label_replacements=labels,
    entire_original_reconstructed=True,all_original_Torch_native_value_version_owner_lifetime_predicates_unchanged=True,
    exact_case_count=96,planned_backward_calls=288,
    source_geometry_all_seeds_constructed=True,
    reference_executed=False,native_executed=False,numerical_qualification_granted=False,
    rows=rows)
(fixture/'source-inverse.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
shutil.copyfile('/workspace/scratch/c10d27f434b9/image16-successor2831-v1/support/current_runtime_process.py',root/'current_runtime_process.py')
print(json.dumps({k:v for k,v in report.items()if k!='rows'}))
