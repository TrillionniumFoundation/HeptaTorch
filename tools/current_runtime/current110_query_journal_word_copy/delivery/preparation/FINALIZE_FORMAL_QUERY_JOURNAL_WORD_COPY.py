"""Bind a complete preparation report to the isolated preflight; local copy is optional."""
import argparse,ast,hashlib,json
from pathlib import Path

def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def need(v,m):
 if not v:raise AssertionError(m)
def main():
 a=argparse.ArgumentParser(allow_abbrev=False);a.add_argument('--prepared',type=Path,required=True);a.add_argument('--originals',type=Path,required=True);a.add_argument('--template',type=Path,required=True);a.add_argument('--local-baseline',type=Path);q=a.parse_args()
 report=json.loads((q.prepared/'REPORT.json').read_bytes());rows=report['files'];need(len(rows)==19,'complete19 prepared overlay')
 expected={x['path']:{k:x[k]for k in ('bytes','sha256')}for x in rows};root=q.prepared/'package'
 for n,p in expected.items():need(pin((root/n).read_bytes())==p,'whole prepared input '+n)
 paths={'builder':'runtime/current110_query_journal_word_copy/source82/tools/current_runtime/build.py','activebuilder':'runtime/current110_query_journal_word_copy/tools/current_runtime/build.py','manifest':'runtime/current110_query_journal_word_copy/source82/tools/current_runtime/source/manifest.json','profile':'runtime/current110_query_journal_word_copy/PROFILE.json','transplant':'runtime/current110_query_journal_word_copy/SOURCE_TRANSPLANT.json','entry':'tools/current_runtime/current110_query_journal_word_copy.py','supervisor':'tools/current_runtime/current110_query_journal_word_copy_supervised65.py','machine':'tools/current_runtime/current110_query_journal_word_copy_machine64.py','gate':'tools/current_runtime/current110_query_journal_word_copy/CI_ADMISSION.py','frozen':'tests/current110_query_journal_word_copy/FROZEN_INPUTS.json','original3043':'tools/current_runtime/current110_query_journal_word_copy_original3043.py','ci':'tools/current_runtime/current110_query_journal_word_copy_ci.py','restorer':'tools/current_runtime/materialize_current110_query_journal_word_copy.py','test3043':'tests/current110_query_journal_word_copy/test_adapter.py'}
 orig=json.loads((q.originals/'INPUTS.json').read_bytes());original={x['name']:{k:x[k]for k in ('bytes','sha256')}for x in orig if x['name']in paths}
 for n,p in original.items():need(pin((q.originals/(n+'.txt')).read_bytes())==p,'whole canonical input '+n)
 src=q.template.read_text();values={'__EXPECTED__':expected,'__ORIGINAL__':original,'__INVERSE__':expected['tools/current_runtime/current110_query_journal_word_copy/COMPLETE_OVERLAY_INVERSES.json.gz'],'__PATHS__':paths}
 for token,value in values.items():need(src.count(token)==1,'one exact template marker');src=src.replace(token,repr(value))
 raw=src.encode();ast.parse(raw);compile(raw,'CHECK_FORMAL.py','exec');dst=root/'tests/current110_query_journal_word_copy/CHECK_FORMAL.py';need(not dst.exists(),'create-only checker');dst.write_bytes(raw)
 if q.local_baseline:
  profile=json.loads((root/paths['profile']).read_bytes());dest=root/'runtime/current110_query_journal_word_copy'
  for n,p in profile['files'].items():
   target=dest/n
   if not target.exists():
    b=(q.local_baseline/n).read_bytes();need(pin(b)==p,'only exact unchanged local source member');target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b)
   need(pin(target.read_bytes())==p,'all local candidate110 bytes')
 print(json.dumps(dict(checker=pin(raw),path=str(dst),local_source_copy=q.local_baseline is not None),sort_keys=True))
if __name__=='__main__':main()
