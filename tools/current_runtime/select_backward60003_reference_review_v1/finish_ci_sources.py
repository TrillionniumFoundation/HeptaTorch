#!/usr/bin/env python3
"""Adapt the retained official-reference CI pattern for the new standalone gate."""
from pathlib import Path
import hashlib

BASE = Path(__file__).resolve().parent
ROOT = BASE / 'package/repository'
PACKAGE = 'tests/rankn_select_backward60003_v2_reference'
CI = 'tools/ci/select_backward60003_reference_v1'

p = ROOT / CI / 'verify.py'
s = p.read_text()
s = s.replace('REFERENCE_LOCK = "1bbd4f02e4e1511d1ccea0cb091b37e8c4d4978ce9a2d2c91d670d24d6c81998"', 'REFERENCE_LOCK = "REFERENCE_LOCK_PIN"')
s = s.replace('SUPPORT = "118481775593d9f204c9eb718495ad3ce22ab52ab3f2ee3f021b62f90c8aea19"', 'SUPPORT = "SUPPORT_PIN"')
s = s.replace('lock["fixed_main"] == "7fbd4dc05fa0be49bd1658b52cfdf32a6bdabe88"', 'lock["template_head"] == "72224c58193bfc350f70bbee1e6922d6da620bcd"')
s = s.replace('workflow_is_observed_push_source=True', 'workflow_is_observed_dispatch_source=True')
s = s.replace('len(installed_names) == 14', 'len(installed_names) == 18')
s = s.replace('exact14', 'exact18').replace('all14', 'all18')
s = s.replace('    reader_source = stage / PACKAGE / "compare_reference.py"', '    public_source = stage / PACKAGE / "public_arguments.py"\n    public = load(public_source, "select_reference_ci_public_arguments", inp.read(public_source))\n    reader_source = stage / PACKAGE / "compare_reference.py"')
s = s.replace('{"tensor_impl", "storage", "data_ptr"}', '{"python_object", "storage_data_ptr", "storage_bytes"}')
s = s.replace('whole actual Tensor, Storage and data pointer identities', 'actual Python object identity and public storage pointer/length observations')
s = s.replace('len(row["errors"]) == 5\n                 and [x["input"] for x in row["errors"]] == cases.refusals(row["input"])', 'len(row["errors"]) == len(public.recipes(row["input"]))\n                 and [x["input"] for x in row["errors"]] == public.recipes(row["input"])')
s = s.replace('all five original argument observations', 'every original ordinary public argument observation')
s = s.replace('        for observed in row["errors"]:', '        need(row["operator_schema"] == public.OPERATOR_SCHEMA, "same actual declared public operator")\n        for observed in row["errors"]:')
s = s.replace('            need(observed["status"] in ("error", "returned"), "actual argument outcome")', '            need(observed["status"] in ("error", "returned"), "actual argument outcome")\n            need(type(observed["live_tensors_unchanged"]) is bool\n                 and all(re.fullmatch("[0-9a-f]{64}", observed[key]) for key in\n                         ("live_before_sha256", "live_after_sha256")), "original public live-tensor digest observations")')
s = s.replace('    evidence = work / "evidence"', '    need(report["operator_schema"] == public.OPERATOR_SCHEMA\n         and report["coverage"]["public_arguments"] == public.coverage(expected),\n         "complete public-argument population including explicit rank65 domain observations")\n    evidence = work / "evidence"')
assert 'len(installed_names) == 18' in s and 'public = load' in s and 'tensor_impl' not in s
p.write_text(s)

p = ROOT / CI / 'archive.py'
s = p.read_text()
s = s.replace('    "stage-processes", "source-before.json", "source-after.json",', '    "stage-processes", "source-before.json", "source-after.json",\n    "production-restore.json", "reference-comparison.json",')
s = s.replace('OMITTED_COMPACT_ROOTS = ("reference", "private-reference", "wheels")', 'OMITTED_COMPACT_ROOTS = ("reference", "private-reference", "wheels", "production-originals")')
s = s.replace('every compact omission is an explicit original installation or wheel tree', 'compact omissions are installation/wheel trees or original production bytes fully retained by frozen carriers')
p.write_text(s)

p = ROOT / '.github/workflows/select-backward60003-reference.yml'
s = p.read_text()
start = s.index('permissions:')
s = "name: Select backward60003 public Torch72 comparison\n'on':\n  workflow_dispatch: {}\n" + s[start:]
s = s.replace('reference-only:', 'public-reference:')
# The reference package contains four additional helpers/data contracts.
needle = '          /' + PACKAGE + '/support.py\n'
addition = ''.join('          /' + PACKAGE + '/' + name + '\n' for name in
                   ('public_arguments.py', 'numeric.py', 'native_admission.py', 'native-evidence-lock.json'))
assert needle in s
s = s.replace(needle, needle + addition)
s = s.replace('    - name: Prepare the original complete14 staged reference namespace', '''    - name: Restore exact original production records as data
      id: restore_originals
      run: |
        work="$RUNNER_TEMP/select-backward60003-reference-ci"
        python3.12 -I -S -B "$GITHUB_WORKSPACE/tools/ci/select_backward60003_reference_v1/restore_production.py" \\
          --repository "$GITHUB_WORKSPACE" --output "$work/production-originals" \\
          --report "$work/production-restore.json" --carrier-lock-sha256 CARRIER_LOCK_PIN
    - name: Prepare the complete18 staged reference namespace''')
needle = '    - name: Print the actual capture summary without normalizing observed values'
assert needle in s
s = s.replace(needle, '''    - name: Compare exact original native records with actual public Torch observations
      id: compare
      run: |
        work="$RUNNER_TEMP/select-backward60003-reference-ci"
        python3.12 -I -S -B "$work/reference-repository/tests/rankn_select_backward60003_v2_reference/compare_reference.py" \\
          --repository "$work/reference-repository" --reference-capture "$work/capture" \\
          --production-root "$work/production-originals" --output "$work/reference-comparison.json" \\
          --reference-source-lock-sha256 REFERENCE_LOCK_PIN
    - name: Print the complete strict17 numeric and public error comparison''')
s = s.replace('python3.12 -I -S -B - "$RUNNER_TEMP/select-backward60003-reference-ci/source-after.json"', 'python3.12 -I -S -B - "$RUNNER_TEMP/select-backward60003-reference-ci/reference-comparison.json"')
s = s.replace('("status","head","run_id","run_attempt","counts","planned_complete_fields","actual_native_comparison")', '("status","recipes","lifecycles","snapshots","fields","numeric_comparison","shared_public_error_comparisons")')
s = s.replace('assert value["status"]=="PASS_COMPLETE_ORIGINAL_CAPTURE_NOT_NATIVE_COMPARISON"\n        assert value["counts"]["recipes"]==72 and value["counts"]["lifecycles"]==144\n        assert value["actual_native_comparison"] is None', 'assert value["status"]=="PASS_FINITE_STRICT17_NUMERIC_PUBLIC_REFERENCE_COMPARISON"\n        assert value["recipes"]==72 and value["lifecycles"]==144\n        assert value["snapshots"]==1152 and value["fields"]==19584\n        assert not value["differences"] and value["Version_exceptions"]==0\n        assert value["native_executed"] is False and value["Torch_executed"] is False')
s = s.replace('        import json,os,sys\n        steps=', '        import hashlib,json,os,sys\n        from pathlib import Path\n        steps=')
s = s.replace('          steps=steps,native_executed=False,actual_comparison=None)', '''          steps=steps,native_executed=False,actual_comparison=None)
        comparison=Path(os.environ["RUNNER_TEMP"])/"select-backward60003-reference-ci/reference-comparison.json"
        if comparison.is_file():
          raw=comparison.read_bytes()
          value["actual_comparison"]=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),status=json.loads(raw)["status"])''')
s = s.replace('"checkout","before","install","private","stage","collect","recheck","after","summary"', '"checkout","before","install","private","restore_originals","stage","collect","recheck","after","compare","summary"')
s = s.replace('Require complete original capture and all three actual artifact identities', 'Require strict public reference comparison and all actual artifact identities')
s = s.replace('PASS_REFERENCE_CAPTURE_AND_COMPLETE_ARTIFACT_IDENTITIES', 'PASS_PUBLIC_REFERENCE_COMPARISON_AND_COMPLETE_ARTIFACT_IDENTITIES')
s = s.replace('native_executed=False,native_compared=False,derivative_qualified=False', 'native_executed=False,native_compared=True,derivative_qualified=False')
s = s.replace('1bbd4f02e4e1511d1ccea0cb091b37e8c4d4978ce9a2d2c91d670d24d6c81998', 'REFERENCE_LOCK_PIN')
s = s.replace('804b374eff60d95ff9a520c8fa5b9af9f4c12366216c259158b69f9622314f64', 'CI_LOCK_PIN')
s = s.replace('assert len(b)==18145 and hashlib.sha256(b).hexdigest()=="df9887aff7c07e6951fd5dde7e5a91642f13e7691b6ed44f9d24f494cdee2602"', 'assert len(b)==VERIFY_BYTES_PIN and hashlib.sha256(b).hexdigest()=="VERIFY_SHA_PIN"')
assert 'push:' not in s and 'restore_originals' in s and 'reference-comparison.json' in s
p.write_text(s)
print('Prepared manual reference-only execution and pure original-data comparison workflow')
