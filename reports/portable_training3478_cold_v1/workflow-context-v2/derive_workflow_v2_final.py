#!/usr/bin/env python3
"""Exact workflow-only recovery from the observed zero-job validation failure."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OLD=ROOT/'workflow-context-fix-v2/before.yml'
OUT=ROOT/'workflow-context-fix-v2/final-v3'
TARGET=ROOT/'repository/.github/workflows/hia-portable3478-double-cold.yml'
EXPECTED='414db9540f627214bb280101aa7264c6bb499f42a312d4774c99604fe3e30ff7'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def main():
 original=OLD.read_bytes();need(len(original)==8017 and pin(original)['sha256']==EXPECTED,'complete original failed workflow')
 OUT.mkdir();raw=original.decode();edits=[]
 def replace(old,new,count):
  nonlocal raw
  need(raw.count(old)==count,'exact workflow edit multiplicity')
  positions=[];start=0
  while True:
   pos=raw.find(old,start)
   if pos<0:break
   positions.append(pos);start=pos+len(old)
  edits.append({'old':old,'new':new,'count':count,'before_positions':positions})
  raw=raw.replace(old,new)
 replace('tools/ci/portable_training3478_cold_v1/execute-v1.json','tools/ci/portable_training3478_cold_v1/execute-v2.json',2)
 replace('"launch_id":"portable3478-source-derived-double-cold-v1"','"launch_id":"portable3478-source-derived-double-cold-v2"',1)
 replace('      HOSTED_RUNNER_ENVIRONMENT: ${{ runner.environment }}\n','',1)
 replace('      ATTEMPT_ROOT: ${{ runner.temp }}/portable3478-double-cold-${{ github.run_id }}-${{ github.run_attempt }}\n','',1)
 replace('      ARCHIVE_ROOT: ${{ runner.temp }}/portable3478-double-cold-archive-${{ github.run_id }}-${{ github.run_attempt }}\n','',1)
 anchor='      - name: Validate the unique marker and retain its actual source commit\n'
 initializer='''      - name: Initialize fresh runtime paths for this attempt
        if: always()
        shell: bash
        run: |
          set -euo pipefail
          python -I -S -B - <<'PY'
          import os
          from pathlib import Path
          def need(v,m):
              if not v:raise AssertionError(m)
          temp=Path(os.environ["RUNNER_TEMP"])
          need(temp.is_absolute() and temp.resolve()==temp and temp.is_dir(),"canonical runner temporary directory")
          run_id=os.environ["GITHUB_RUN_ID"]
          attempt=os.environ["GITHUB_RUN_ATTEMPT"]
          need(all(v.isascii() and v.isdecimal() and int(v)>0 for v in (run_id,attempt)),"positive actual run identifiers")
          values={"ATTEMPT_ROOT":str(temp/("portable3478-double-cold-"+run_id+"-"+attempt)),"ARCHIVE_ROOT":str(temp/("portable3478-double-cold-archive-"+run_id+"-"+attempt))}
          need(all(not any(c in value for c in "\\r\\n\\0") for value in values.values()),"single-line runtime paths")
          with open(os.environ["GITHUB_ENV"],"a",encoding="utf-8",newline="\\n") as stream:
              for key,value in values.items():stream.write(key+"="+value+"\\n")
          PY
'''
 replace(anchor,initializer+anchor,1)
 anchor='      - name: Admit original disk floor and reserve on the disposable hosted runner\n'
 replace(anchor,anchor+'        env:\n          HOSTED_RUNNER_ENVIRONMENT: ${{ runner.environment }}\n',1)
 replace('      - name: Preserve every complete or partial original with the unchanged packager\n        id: preserve\n        if: always()\n','      - name: Preserve every complete or partial original with the unchanged packager\n        id: preserve\n        if: always() && env.ATTEMPT_ROOT != \'\' && env.ARCHIVE_ROOT != \'\'\n',1)
 replace('      - name: Upload the complete attempt and whole archive readback\n        if: always()\n','      - name: Upload the complete attempt and whole archive readback\n        if: always() && env.ATTEMPT_ROOT != \'\' && env.ARCHIVE_ROOT != \'\'\n',1)
 replace("        if: always() && steps.preserve.outcome != 'success'\n","        if: always() && steps.preserve.outcome != 'success' && env.ATTEMPT_ROOT != '' && env.ARCHIVE_ROOT != ''\n",1)
 derived=raw.encode();restored=raw
 for edit in reversed(edits):
  old,new=edit['old'],edit['new'];delta=len(new)-len(old)
  after_positions=[p+i*delta for i,p in enumerate(edit['before_positions'])]
  for pos in reversed(after_positions):
   need(restored[pos:pos+len(new)]==new,'complete positional inverse occurrence')
   restored=restored[:pos]+old+restored[pos+len(new):]
 need(restored.encode()==original,'complete workflow inverse')
 proof={'schema':'heptatorch.portable3478.workflow-context-recovery.v2','status':'PASS_COMPLETE_WORKFLOW_INVERSE_ONLY','original':pin(original),'derived':pin(derived),'edits':edits,'complete_forward_and_inverse_equal':True,'failed_run_id':50255430754,'failed_run_jobs':0,'controller_input_lock_unchanged':'9ab6a2c357bd93f1a66e4588bde789b0ed0edddaa3eed8ddd401cd6a1c7eab76','old_marker_preserved':True,'new_marker':'tools/ci/portable_training3478_cold_v1/execute-v2.json','new_execution_launched':False}
 for path,data in ((OUT/'before.yml',original),(OUT/'after.yml',derived),(OUT/'derivation.json',(json.dumps(proof,sort_keys=True,indent=2)+'\n').encode())):
  with path.open('xb')as f:f.write(data)
 TARGET.write_bytes(derived)
 print(json.dumps({'status':proof['status'],'original':pin(original),'derived':pin(derived),'edits':len(edits)}))
if __name__=='__main__':main()
