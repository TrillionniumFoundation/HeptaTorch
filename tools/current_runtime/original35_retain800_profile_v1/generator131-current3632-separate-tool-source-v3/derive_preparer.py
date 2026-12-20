"""Keep the entire independent copy and add complete explicitly separate tool gates."""
from pathlib import Path
import types

def derive(raw,editor):
    changes=[]
    def change(label,before,after):changes.append((label,before,after))
    change('fixed original historical tool arguments',
        '    ap.add_argument("--stack-build",type=Path,required=True)\n',
        '    ap.add_argument("--stack-build",type=Path,required=True)\n'
        '    ap.add_argument("--historical-tool-build",type=Path,required=True)\n'
        '    ap.add_argument("--historical-stack-build",type=Path,required=True)\n')
    change('explicit source assembly schema',
        'schema="heptatorch.original-generator131.complete-owner-source-assembly.v1"',
        'schema="heptatorch.original-generator131.current3632-separate-tool-source-assembly.v3"')
    change('three complete source observers with all other original files unchanged',
        '        changed={"tests/current_runtime_generator_binding.py","tests/current_runtime_generator_fixtures.py"}\n',
        '        changed={"tests/current_runtime_generator_binding.py","tests/current_runtime_generator_fixtures.py",\n'
        '                 "tests/current_runtime_generator131.py"}\n'
        '        originals={name:package/"parent-owner-v2/candidate-tests/generator131_owner_basis"/Path(name).name\n'
        '                   for name in changed if name!="tests/current_runtime_generator131.py"}\n'
        '        originals["tests/current_runtime_generator131.py"]=package/"parent-owner-v2/basis-current-generator131-reader.py"\n')
    change('explicit complete repository-relative source additions',
        '        for source in sorted((package/"candidate-tests").rglob("*")):\n'
        '            if not source.is_file():continue\n'
        '            rel="tests/"+source.relative_to(package/"candidate-tests").as_posix()\n',
        '        for source in sorted((package/"candidate-files").rglob("*")):\n'
        '            if not source.is_file():continue\n'
        '            rel=source.relative_to(package/"candidate-files").as_posix()\n')
    change('all three full original observer bytes before replacement',
        '                need(target.read_bytes()==(package/"candidate-tests/generator131_owner_basis"/target.name).read_bytes(),\n',
        '                need(target.read_bytes()==originals[rel].read_bytes(),\n')
    change('exact installed source count',
        '        need(len(installed)==7 and {r["path"]for r in installed if r["operation"]=="whole-source-inverse"}==changed,\n'
        '             "only two original proof observers and five new complete source files")\n',
        '        need(len(installed)==19 and {r["path"]for r in installed if r["operation"]=="whole-source-inverse"}==changed,\n'
        '             "exactly three explicit observer inverses and sixteen complete new source files")\n')
    change('whole final population with sixteen additions',
        '        need(len(seen)==len(set(seen))==18847 and set(seen)==set(by_relative)|set(additions),\n'
        '             "complete final18847 source population")\n',
        '        need(len(seen)==len(set(seen))==18858 and set(seen)==set(by_relative)|set(additions),\n'
        '             "complete final18858 source population")\n')
    change('explicit replacement accounting',
        '            installed_new_files=5,explicitly_replaced_original_files=2,full_original_candidate_unchanged=True)\n',
        '            installed_new_files=16,explicitly_replaced_original_files=3,full_original_candidate_unchanged=True)\n')
    change('both historical and actual complete tool/limit gates before complete current admission',
        '        p=qualifier/"admission.py";raw=inputs.bind(p)\n',
        '        h=destination/"tools/current_runtime/generator131_current3632_tools_v1/historical.py"\n'
        '        history=types.ModuleType("generator131_complete_historical_and_current_tool_gate");history.__file__=str(h)\n'
        '        exec(compile(inputs.bind(h),str(h),"exec",dont_inherit=True,optimize=0),history.__dict__)\n'
        '        history_proof=history.admit(destination,candidate,build,args.historical_tool_build,args.historical_stack_build,inputs)\n'
        '        dump(output/"historical-tool-admission.json",history_proof)\n'
        '        result["historical_and_actual_profiles_admitted"]=digest(output/"historical-tool-admission.json")\n'
        '        tool_lock=json.loads(inputs.bind(destination/"tools/current_runtime/generator131_current3632_tools_v1/tool-role-lock.json"))\n'
        '        need(digest(args.tool_build/"build.json")["sha256"]==tool_lock["actual_new_three_tool_report_sha256"],\n'
        '             "exact independently executed current three-tool build")\n'
        '        p=qualifier/"admission.py";raw=inputs.bind(p)\n')
    change('fixed separately executed whole six-process tool build identity',
        '            expected_tool_build_sha256=digest(args.tool_build/"build.json")["sha256"])\n',
        '            expected_tool_build_sha256=tool_lock["actual_new_three_tool_report_sha256"])\n')
    change('label the explicit source-derived admission',
        '        result["unchanged_full_admission_attempted"]=True\n',
        '        result["explicit_full_admission_attempted"]=True\n')
    change('all previous and newly distinct admissions passed',
        '        result["status"]="PASS_COMPLETE_SOURCE_ASSEMBLY_AND_ORIGINAL_ADMISSION_ONLY"\n',
        '        result["status"]="PASS_COMPLETE_SOURCE_ASSEMBLY_HISTORICAL_AND_SEPARATE_TOOL_ADMISSION_ONLY"\n')
    change('explicit full admission output field',
        '            "unchanged_full_admission_attempted","error")}),flush=True)\n',
        '            "explicit_full_admission_attempted","error")}),flush=True)\n')
    change('strict final gate exit',
        '    return 0 if result["status"]=="PASS_COMPLETE_SOURCE_ASSEMBLY_AND_ORIGINAL_ADMISSION_ONLY"else 1\n',
        '    return 0 if result["status"]=="PASS_COMPLETE_SOURCE_ASSEMBLY_HISTORICAL_AND_SEPARATE_TOOL_ADMISSION_ONLY"else 1\n')
    return editor.edits(raw,changes,{'main'})
