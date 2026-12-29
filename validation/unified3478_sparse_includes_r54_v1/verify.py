#!/usr/bin/env python3
"""Replay exact upstream sparse-checkout and Make dependency closure, without running SOURCE."""
import argparse,difflib,hashlib,io,json,re,shlex,shutil,subprocess,tarfile,time
from pathlib import Path
def pin(b):
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def need(v,m):
 if not v:raise AssertionError(m)
def patterns(s):
 marker='          sparse-checkout: |\n';need(s.count(marker)==1,'unique sparse block');a=[]
 for line in s.split(marker)[1].splitlines():
  if not line.startswith('            '):break
  a.append(line.strip())
 return a
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--snapshot',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 raw=a.snapshot.read_bytes();need(pin(raw)['sha256']=='27c448f83694f1df5b4d291ba5efe3687702497a43f19f4ef29305ad3e945385' and len(raw)==196706,'fixed complete upstream snapshot')
 s=json.loads(raw);root=a.output.resolve();root.mkdir(parents=True,exist_ok=False);(root/'SNAPSHOT.json').write_bytes(raw)
 before=s['workflow']['content'];trigger="      - 'Makefile'\n";checkout='            /Makefile\n'
 need(before.count(trigger)==before.count(checkout)==1,'unique original workflow anchors')
 after=before.replace(trigger,trigger+"      - 'tools/current_runtime/**/Makefile.inc'\n").replace(checkout,checkout+'            /tools/current_runtime/**/Makefile.inc\n')
 need(after.replace("      - 'tools/current_runtime/**/Makefile.inc'\n",'').replace('            /tools/current_runtime/**/Makefile.inc\n','')==before,'complete exact workflow inverse')
 need(pin(after.encode())==dict(bytes=4993,sha256='36d92699252f402eee3f6b79ddce307acf578986323096c17f81b8d20b01f07d',git_blob_sha1='acab26ba9c58e9bbb6bddd008907a8fa27654b0e'),'exact reviewed two-line workflow successor')
 make=s['make']['content'];includes=re.findall(r'^include\s+([^\n]+)$',make,re.M)
 need(includes==[r['path'] for r in s['includes']] and len(includes)==10 and len(set(includes))==10,'whole unconditional dependency closure')
 need(all(not re.search(r'^\s*(?:-?include|sinclude)\s',r['content'],re.M) for r in s['includes']),'no nested includes')
 workflow='.github/workflows/hia-unified3478-int64-source.yml';entry='tools/current_runtime/portable_training3478_int64_checkout_v1/source.py'
 rows=[('Makefile',s['make']),(workflow,s['workflow']),(entry,s['entry'])]+[(r['path'],r)for r in s['includes']]
 complete=root/'complete';source_pins={}
 for name,row in rows:
  b=row['content'].encode();need(pin(b)['git_blob_sha1']==row['sha'],'entire upstream Git blob '+name)
  target=complete/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b);source_pins[name]=pin(b)
 fixture=root/'fixture';shutil.copytree(complete,fixture);sentinel=fixture/'tools/current_runtime/unselected_fixture_v1/evidence.bin';sentinel.parent.mkdir(parents=True);sentinel.write_bytes(b'unselected evidence sentinel\n')
 records=[]
 def run(argv,expected=0,data=None):
  t=time.monotonic();r=subprocess.run(argv,cwd=fixture,input=data,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30)
  z=dict(argv=argv,exit_code=r.returncode,stdout_EOF=True,stderr_EOF=True,stdout=r.stdout.decode(),stderr=r.stderr.decode(),elapsed_seconds=time.monotonic()-t)
  records.append(z);need(r.returncode==expected,'actual command exit '+str(z));return z
 run(['git','--version']);run(['make','--version']);run(['git','init','-q']);run(['git','config','user.name','HeptaTorch static evidence']);run(['git','config','user.email','static-evidence@example.invalid'])
 run(['git','add','--all']);run(['git','commit','-qm','Exact fixed complete Make inputs']);run(['git','sparse-checkout','init','--no-cone'])
 pre=patterns(before);post=patterns(after)
 run(['git','sparse-checkout','set','--no-cone','--stdin'],data=('\n'.join(pre)+'\n').encode())
 need(all(not(fixture/n).exists() for n in includes),'original checkout lacks all ten required includes')
 output=root/'source-must-not-execute';command=['make','--no-print-directory','-n','unified3478-int64-source','UNIFIED3478_INT64_SOURCE_OUTPUT='+str(output)]
 baseline=run(command,2);need('No such file or directory' in baseline['stderr'] and any(n in baseline['stderr'] for n in includes),'same hosted absent-unconditional-include failure class')
 run(['git','sparse-checkout','set','--no-cone','--stdin'],data=('\n'.join(post)+'\n').encode())
 need(all((fixture/n).read_bytes()==(complete/n).read_bytes() for n in includes),'all ten exact include bodies restored')
 need(not sentinel.exists(),'unrelated evidence remains absent')
 passed=run(command);argv=shlex.split(' '.join(x.rstrip().removesuffix(chr(92)) for x in passed['stdout'].splitlines()))
 need(argv==['python3','-I','-S','-B',entry,'--output',str(output)] and not passed['stderr'],'exact original SOURCE target arguments')
 rejects=[]
 for name in includes:
  f=fixture/name;b=f.read_bytes();f.unlink();r=run(command,2);need(name in r['stderr'],'individual missing include rejection');f.write_bytes(b);rejects.append(dict(missing=name,process=r))
 need(not output.exists(),'SOURCE has not been run')
 need(all(pin((complete/n).read_bytes())==v and (fixture/n).read_bytes()==(complete/n).read_bytes() for n,v in source_pins.items()),'all complete input files unchanged')
 need(a.snapshot.read_bytes()==raw,'original snapshot unchanged')
 report=dict(schema='heptatorch.unified3478.sparse-includes.r54.v2',status='PASS_STATIC_SPARSE_INCLUDE_CLOSURE',upstream_ref=s['ref'],host='ai395',workflow_path=workflow,workflow_before=pin(before.encode()),workflow_after=pin(after.encode()),all_original_source_files=source_pins,original_unconditional_includes=includes,sparse_before=pre,sparse_after=post,baseline=baseline,after=passed,missing_include_controls=rejects,all_processes=records,full_workflow_exact_inverse=True,source_target_unchanged=True,all_original_budgets_unchanged=True,source_executed=False,native_executed=False,hosted_rerun_executed=False,full_SOURCE_qualified=False)
 (root/'REPORT.json').write_bytes(enc(report));(root/'WORKFLOW.before.yml').write_text(before);(root/'WORKFLOW.after.yml').write_text(after)
 (root/'WORKFLOW.diff').write_text(''.join(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile=workflow+'.before',tofile=workflow+'.after')))
 (root/'verify.py').write_bytes(Path(__file__).read_bytes())
 readme="""# Restore the original 3478 SOURCE workflow's Make dependencies

The hosted workflow run 52489282040, job 162383047745, failed while Make parsed an unconditional Makefile.inc. It never reached the original SOURCE entry. The original sparse checkout excluded all ten unconditional include files, including the two nested portable directories.

The workflow changes exactly two lines: it checks out /tools/current_runtime/**/Makefile.inc and reruns when those include files change. The top-level Makefile, original SOURCE command, all six original 1200-second child budgets, job timeout, action pins and complete evidence preservation remain byte-identical.

The exact 4c3f84494d3ddbbd0d0e3839a1c3a46907a91945 Makefile, workflow, source entry and all ten complete includes were fetched through GitHub and individually checked against their Git blob IDs. In a fresh isolated Git repository, actual non-cone sparse checkout reproduced exit 2 with the old patterns. The amended patterns restore all ten exact includes and make -n expands the unchanged SOURCE arguments successfully. Removing each include separately still produces exit 2. An unrelated evidence sentinel stays excluded. Full stdout/stderr and version records are in REPORT.json.

This is static checkout/dependency qualification. It does not execute SOURCE, native programs, or a hosted workflow rerun, and grants no SOURCE or PyTorch rewrite qualification.

For a fresh independent replay, extract COMPLETE_STATIC_ORIGINALS.tar.xz into a new directory, then run:
python3 -I -S -B verify.py --snapshot /absolute/extracted/SNAPSHOT.json --output /absolute/fresh-output

The archive preserves complete inputs, controller, before/after workflow, diff and every actual verification process record. ARCHIVE_READBACK.json binds every whole archive member. A preceding cloud execution reached the same static result, but its archive was unavailable after that executor went offline; this archive is the separately rerun ai395 evidence and is not presented as a recovery of those cloud bytes.
"""
 (root/'README.md').write_text(readme)
 selected=[p for p in sorted(complete.rglob('*')) if p.is_file()]+[root/n for n in ('SNAPSHOT.json','REPORT.json','WORKFLOW.before.yml','WORKFLOW.after.yml','WORKFLOW.diff','verify.py','README.md')]
 files={str(p.relative_to(root)):pin(p.read_bytes()) for p in selected}
 archive=root/'COMPLETE_STATIC_ORIGINALS.tar.xz'
 with tarfile.open(archive,'w:xz',format=tarfile.USTAR_FORMAT,preset=6) as tar:
  for rel in sorted(files):
   b=(root/rel).read_bytes();need(pin(b)==files[rel],'stable archive input');info=tarfile.TarInfo(rel);info.size=len(b);info.mode=0o600;tar.addfile(info,io.BytesIO(b))
  b=enc(dict(files=files));info=tarfile.TarInfo('ARCHIVE_INDEX.json');info.size=len(b);info.mode=0o600;tar.addfile(info,io.BytesIO(b))
 members={}
 with tarfile.open(archive) as tar:
  for m in tar:
   need(m.isfile() and m.name not in members,'unique regular member');b=tar.extractfile(m).read();members[m.name]=pin(b)
   if m.name=='ARCHIVE_INDEX.json':need(json.loads(b)==dict(files=files),'whole archive index')
   else:need(b==(root/m.name).read_bytes(),'whole archive member readback')
 need(set(members)==set(files)|{'ARCHIVE_INDEX.json'},'complete archive population')
 (root/'ARCHIVE_READBACK.json').write_bytes(enc(dict(archive=pin(archive.read_bytes()),members=members,all_members_exact_bytes=True,source_executed=False,native_executed=False)))
 summary=dict(status=report['status'],workflow=pin(after.encode()),report=pin(enc(report)),archive=pin(archive.read_bytes()),members=len(members),all_ten_dependencies_restored=True,all_ten_missing_controls_rejected=True,source_executed=False,native_executed=False)
 (root/'SUMMARY.json').write_bytes(enc(summary));print(json.dumps(summary,sort_keys=True))
if __name__=='__main__':main()
