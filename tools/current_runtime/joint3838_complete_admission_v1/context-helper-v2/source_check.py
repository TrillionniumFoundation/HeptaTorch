"""Private atime-only probe and all nine nonaccess physical refusal controls."""
from pathlib import Path
import hashlib,importlib.util,json,os,sys,types
F=('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and len(sys.argv)==3
 root,out=map(Path,sys.argv[1:]);old=(root/'basis-prepare_context.py').read_bytes();new=(root/'prepare_context.py').read_bytes();d=json.loads((root/'whole-inverse.json').read_bytes());v=old.decode()
 assert pin(old)=={k:d['original'][k]for k in('bytes','sha256')}and pin(new)=={k:d['derived'][k]for k in('bytes','sha256')}
 for e in d['changes']:assert v.count(e['before'])==e['count'];v=v.replace(e['before'],e['after'])
 assert v.encode()==new
 for e in reversed(d['changes']):assert v.count(e['after'])==e['count'];v=v.replace(e['after'],e['before'])
 assert v.encode()==old
 s=importlib.util.spec_from_file_location('explicit_context_identity',root/'prepare_context.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
 out.mkdir(parents=True,exist_ok=False);p=out/'private-read-probe.txt';body=b'complete immutable report read probe\n'
 with p.open('xb')as stream:stream.write(body)
 p.chmod(0o644);initial=p.lstat();os.utime(p,ns=(0,initial.st_mtime_ns));before=p.lstat();assert p.read_bytes()==body;after=p.lstat()
 fields=(*F,'st_atime','st_atime_ns');a={n:getattr(before,n)for n in fields};b={n:getattr(after,n)for n in fields};changed=[n for n in fields if a[n]!=b[n]]
 assert before!=after and changed and set(changed)<={'st_atime','st_atime_ns'}and m.stable_identity(before)==m.stable_identity(after)
 base=types.SimpleNamespace(**b);controls=[]
 for n in F:
  values=dict(b);values[n]+=1;assert m.stable_identity(base)!=m.stable_identity(types.SimpleNamespace(**values));controls.append(dict(field=n,rejected=True))
 values=dict(b);values['st_atime']+=1;values['st_atime_ns']+=1000000000;assert m.stable_identity(base)==m.stable_identity(types.SimpleNamespace(**values))
 assert (root/'prepare_context.py').read_bytes()==new and p.read_bytes()==body
 report=dict(status='PASS_PRIVATE_ATIME_ONLY_REPRODUCTION_AND_ALL9_PHYSICAL_REFUSALS',original=pin(old),derived=pin(new),whole_forward_and_reverse=True,probe=dict(before=a,after=b,changed_fields=changed,body=pin(body)),negative_controls=controls,original_failure_field_was_not_logged=True,source_and_native_originals_untouched=True,producer_executed=False,Torch_executed=False)
 raw=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode()
 with(out/'report.json').open('xb')as stream:stream.write(raw)
 (out/'report.json').chmod(0o644);print(json.dumps(dict(status=report['status'],report=pin(raw),changed_fields=changed,negative_controls=len(controls)),sort_keys=True))
if __name__=='__main__':main()
