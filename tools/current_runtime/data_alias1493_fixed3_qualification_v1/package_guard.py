"""Exact complete immutable package and full original-module inverses."""
import hashlib
import os
import stat
from pathlib import Path
from common import HERE, SOURCE, IMAGE, require, parse, sha, bind_package

def git(raw):
 return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()

def admit(inputs,expected_contract):
 for path in (HERE,*HERE.parents):
  require(not path.is_symlink(),'fixed package has no symlinked ancestor')
 raw=inputs.bind(HERE/'source-contract.json',expected_contract,mode=0o600)
 contract=parse(raw)
 require(contract['schema']=='heptatorch.data-alias1493.fixed3-source-contract.v1'
         and contract['package']==str(HERE)and contract['source_sha256']==SOURCE
         and contract['native_sha256']==IMAGE and contract['functions']==1493
         and contract['cases']==3 and contract['data_aliases']==6 and contract['fills']==12
         and contract['releases']==9 and contract['reference_snapshots']==48 and contract['reference_fields']==672
         and contract['old_numerical_qualification_transferred']is False,'one complete finite3 package contract')
 manifest_raw=inputs.bind(HERE/'source-manifest.json',mode=0o600);manifest=parse(manifest_raw)
 require(set(manifest)=={'schema','files'}and manifest['schema']=='heptatorch.data-alias1493.fixed3-package-manifest.v1',
         'one complete package manifest')
 require(set(manifest['files'])==set(contract['local_inputs'])|{'source-contract.json'},
         'every original local input and the explicit contract, no self-referential pin')
 for name,pin in manifest['files'].items():
  require(set(pin)=={'bytes','sha256','git_blob_sha1','mode'}and pin['mode']==0o600,
          'whole per-file bytes SHA Git mode row')
  if name!='source-contract.json':require(pin==contract['local_inputs'][name],'complete contract-manifest equality')
  else:require(pin==dict(bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw),mode=0o600),'complete own contract pin')
 for path in HERE.rglob('*'):
  st=path.lstat()
  require(not path.is_symlink()and(stat.S_ISDIR(st.st_mode)or(stat.S_ISREG(st.st_mode)and st.st_nlink==1)),
          'only ordinary package directories and single-link regular files')
 require(bind_package(inputs)==sha(manifest_raw),'whole complete package identity')
 derivation=parse(inputs.bind(HERE/'component-derivation.json'))
 require(derivation['schema']=='heptatorch.data-alias1493.fixed3-complete-component-derivation.v1'
         and set(derivation['modules'])=={'owner.py','common.py','native.py','data_alias_owner.py','data_alias_case.py'},
         'five complete declared parent modules')
 proof={}
 for name,record in derivation['modules'].items():
  before=inputs.bind(HERE/'origin'/name,record['before']['sha256'],record['before']['bytes'],0o600)
  after=inputs.bind(HERE/name,record['after']['sha256'],record['after']['bytes'],0o600)
  require(git(before)==record['before']['git_blob_sha1']and git(after)==record['after']['git_blob_sha1'],
          'complete parent/child Git identities '+name)
  restored=before
  for edit in record['edits']:
   old,new=edit['before'].encode(),edit['after'].encode()
   require(old and new and restored.count(old)==1,'one complete forward edit '+name)
   restored=restored.replace(old,new,1)
  require(restored==after,'whole complete forward equality '+name)
  for edit in reversed(record['edits']):
   old,new=edit['before'].encode(),edit['after'].encode()
   require(restored.count(new)==1,'one complete inverse edit '+name)
   restored=restored.replace(new,old,1)
  require(restored==before,'whole original parent inverse '+name)
  proof[name]=dict(before_sha256=sha(before),after_sha256=sha(after),edits=len(record['edits']),
                   whole_forward_and_inverse=True)
 dependencies=parse(inputs.bind(HERE/'physical-inputs.json'))
 require(dependencies['schema']=='heptatorch.data-alias1493.fixed3-physical-input-roles.v1'
         and len(dependencies['fixed_direct_inputs'])==222,'complete declared direct physical input census')
 for path,row in dependencies['fixed_direct_inputs'].items():
  pin=row['pin']
  require(set(pin)<= {'bytes','sha256','mode'}and {'bytes','sha256'}<=set(pin),
          'complete direct physical pin schema')
  inputs.bind(path,pin['sha256'],pin['bytes'],pin.get('mode'))
 return contract,dict(status='PASS_COMPLETE_FROZEN_PACKAGE_AND_FIVE_MODULE_INVERSES',
  source_contract_sha256=sha(raw),source_manifest_sha256=sha(manifest_raw),
  files=len(manifest['files'])+1,modules=proof,no_numerical_qualification_transferred=True)
