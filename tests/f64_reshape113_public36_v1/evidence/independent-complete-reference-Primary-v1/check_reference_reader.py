#!/usr/bin/env python3
"""Independently replay the complete old/new reference reader inverse."""
from pathlib import Path
import argparse,ast,hashlib,json
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--package',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();old=(a.package/'basis-reference_recover.py').read_bytes();new=(a.package/'reference_recover.py').read_bytes();d=json.loads((a.package/'reference-reader-whole-inverse.json').read_bytes());need(pin(old)==d['original']and pin(new)==d['derived'],'whole fixed source pins');text=old.decode()
 for row in d['changes']:need(text.count(row['before'])==row['count'],'entire forward occurrence count');text=text.replace(row['before'],row['after'])
 need(text.encode()==new,'entire derived source')
 for row in reversed(d['changes']):need(text.count(row['after'])==row['count'],'entire reverse occurrence count');text=text.replace(row['after'],row['before'])
 need(text.encode()==old and len(d['changes'])==17,'entire original reader restored')
 names=('need','pin','safe','read');same=[]
 for name in names:
  ns=[next(n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)and n.name==name)for raw in(old,new)];parts=[ast.get_source_segment(raw.decode(),node).encode()for raw,node in zip((old,new),ns)];need(parts[0]==parts[1]and ast.dump(ns[0],include_attributes=False)==ast.dump(ns[1],include_attributes=False),'complete original source utility '+name);same.append(dict(name=name,**pin(parts[0])))
 manifest_raw=(a.package/'archive-manifest.json').read_bytes();manifest=json.loads(manifest_raw);need(manifest['original_files']==len(manifest['files'])==10 and manifest['unique_blobs']==9 and all(row['identity']['mode']==0o644 and row['identity']['nlink']==1 for row in manifest['files']),'exact actually archived new mode census')
 report=dict(status='PASS_COMPLETE17_REFERENCE_READER_INVERSES_AND_ORIGINAL_UTILITIES',original=pin(old),derived=pin(new),edits=17,whole_unchanged_utilities=same,actual_archive_manifest=pin(manifest_raw),actual_original_files=10,actual_all_original_file_modes=420,Torch_executed=False,native_executed=False)
 with a.output.open('x')as f:f.write(json.dumps(report,sort_keys=True,indent=2)+'\n')
 print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
