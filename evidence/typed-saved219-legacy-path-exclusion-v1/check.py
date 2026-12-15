#!/usr/bin/env python3
"""Complete-file verification for four literal Saved219 trigger exclusions."""
import argparse,hashlib,json,pathlib,yaml
def need(ok,msg):
 if not ok:raise AssertionError(msg)
def pin(text):
 raw=text.encode('utf-8')
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def main():
 p=argparse.ArgumentParser();p.add_argument('--review',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 raw=pathlib.Path(a.review).read_bytes();d=json.loads(raw)
 need(d['parent_head']=='8169c2167e59a93cdee255d5ee7d61ec19e91408','fixed current210 head')
 expected={'.github/workflows/native-extensions.yml':2,'.github/workflows/combined2044-native.yml':1,'.github/workflows/transpose2026-native.yml':1}
 ninth="      - '!tests/successor2044_owned_sgd_v1/**'\n";tenth="      - '!tests/typed_saved219_v1/**'\n"
 old_nine=['!tools/current_runtime/typed_autograd217_version_layout_v1/**','!tools/current_runtime/transpose_copy168_bool2044_v1/**','!tests/transpose_copy168_bool2044_v1/**','!tools/current_runtime/typed_view_chain218_v1/**','!tests/successor2044_inherited_v1/**','!tests/successor2044_original35_v1/**','!tests/successor2044_cat4_v1/**','!tests/successor2044_owned_sgd_reference_v1/**','!tests/successor2044_owned_sgd_v1/**']
 need(set(d['files'])==set(expected),'exact three file set')
 results={};count=0
 for name,occ in expected.items():
  f=d['files'][name];before=f['before']['text'];after=f['after']['text']
  for stage,t in [('before',before),('after',after)]:
   need(pin(t)=={k:f[stage][k] for k in ('bytes','sha256','git_blob_sha1')},name+' complete '+stage+' pin')
  need(f['edits']==[dict(before=ninth,after=ninth+tenth,occurrences=occ)],'single whole literal edit')
  need(before.count(ninth)==occ and not before.count(tenth),'exact original anchors')
  need(after==before.replace(ninth,ninth+tenth)and after.replace(tenth,'')==before,'complete forward and inverse')
  need(before[before.index('\njobs:'):]==after[after.index('\njobs:'):],'all original job text identical')
  b=yaml.load(before,Loader=yaml.BaseLoader);z=yaml.load(after,Loader=yaml.BaseLoader)
  events=[]
  for event in ('push','pull_request'):
   if event not in b['on']:continue
   bp=b['on'][event]['paths'];ap=z['on'][event]['paths']
   need(bp[-9:]==old_nine and ap[-10:]==old_nine+['!tests/typed_saved219_v1/**'],'original nine preserved and exact tenth appended')
   need(ap.count('!tests/typed_saved219_v1/**')==1,'one new exclusion per event')
   ap.remove('!tests/typed_saved219_v1/**');need(ap==bp,'all original path entries identical')
   events.append(event)
  need(len(events)==occ and z==b,'full YAML equality after removing only new paths')
  results[name]=dict(before=pin(before),after=pin(after),events=events,literal_edits=occ,whole_jobs_identical=True,complete_forward_inverse=True,full_yaml_semantics_equal_except_new_exclusion=True)
  count+=occ
 need(count==d['expected_occurrences']==4,'four complete edits')
 out=pathlib.Path(a.output);need(not out.exists(),'fresh result path')
 result=dict(schema='native_ops.saved219_tenth_exclusion_complete_check.v1',status='PASS_COMPLETE_FILES_ONLY',review=pin(raw.decode()),parent_head=d['parent_head'],files=results,total_literal_edits=count,H=False,CI=False,refs=False,product_execution=False,old283='OPEN_UNCHANGED')
 with out.open('xb')as f:f.write((json.dumps(result,sort_keys=True,indent=2)+'\n').encode())
 print(out.read_text(),end='')
if __name__=='__main__':main()
