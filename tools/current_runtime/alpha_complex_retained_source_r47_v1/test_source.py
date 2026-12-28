#!/usr/bin/env python3
"""Controls on complete frozen owners; no native behavior is asserted here."""
import copy,importlib.util,json,re,sys,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent
PACKAGES=HERE.parent
def module(name,path):
 spec=importlib.util.spec_from_file_location(name,path);value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value);return value
S=module('composed_source',HERE/'SOURCE.py')
A=PACKAGES/'alpha_block_capacity_source_r47_v1'
R=PACKAGES/'complex_tocopy_retained_gradient_r47_v1'
ALPHA=module('alpha_blocks',A/'original/BLOCK_ALPHA.py')
TRANSFORM=module('alpha_transform',A/'original/BLOCK_TRANSFORM.py')
RETAIN=module('retained_transform',R/'source/TRANSFORM.py')
SPEC=json.loads((R/'source/PATCH_SPEC.json').read_bytes())
EVIDENCE=json.loads((R/'source/SOURCE_EVIDENCE.json').read_bytes())
EXCLUSIONS=set(json.loads((A/'original/EXCLUSIONS.json').read_bytes())['functions'])
BODY=re.compile(rb'(?ms)^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]* entry\([^\n]*\n.*?^end\n')
def compact_owner(raw):
 changed=[]
 def replace(match):
  name=match[1].decode()
  if name in EXCLUSIONS:return match[0]
  result,proof=TRANSFORM.forward(match[0],ALPHA);TRANSFORM.verify_relation(match[0],result,proof,ALPHA)
  if result!=match[0]:changed.append(name)
  return result
 return BODY.sub(replace,raw),changed
class CompositionControls(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.before={n:r['whole_before'].encode('ascii')for n,r in EVIDENCE['owners'].items()}
  cls.before[S.RP]=b''.join(r['whole_before'].encode('ascii')for r in SPEC['functions'])
  cls.capacity=dict(cls.before);cls.changed=[]
  for name in SPEC['owners']:
   cls.capacity[name],names=compact_owner(cls.before[name]);cls.changed.extend(names)
 def test_real_capacity_changes_are_disjoint(self):
  self.assertTrue(self.changed);self.assertTrue({r['name']for r in SPEC['functions']}<=EXCLUSIONS)
  self.assertFalse(set(self.changed)&{r['name']for r in SPEC['functions']})
 def test_two_orders_on_whole_owners_match(self):
  result=S.apply_feature(self.capacity,SPEC)
  for name in SPEC['owners']:
   isolated=RETAIN.forward_owner(name,self.before[name].decode('ascii'),SPEC)
   expected,names=compact_owner(isolated.encode('ascii'));self.assertEqual(result[name],expected);self.assertTrue(names)
  self.assertEqual(S.apply_feature(result,SPEC,reverse=True),self.capacity);self.assertEqual(set(result),set(self.capacity))
 def test_unrelated_members_unchanged(self):
  files=dict(self.capacity);files['unrelated.py']=b"raise RuntimeError('remain exact')\n"
  result=S.apply_feature(files,SPEC);self.assertEqual(result['unrelated.py'],files['unrelated.py']);self.assertEqual(S.apply_feature(result,SPEC,reverse=True),files)
 def test_changed_preimage_rejected(self):
  files=dict(self.capacity);name=SPEC['functions'][0]['owner'];before=SPEC['functions'][0]['whole_before'].encode('ascii')
  files[name]=files[name].replace(before,before.replace(b'retained_enable',b'changed_enable',1))
  with self.assertRaisesRegex(ValueError,'preimage'):S.apply_feature(files,SPEC)
 def test_duplicate_definition_rejected(self):
  files=dict(self.capacity);files[S.RP]+=SPEC['functions'][1]['whole_before'].encode('ascii')
  with self.assertRaisesRegex(ValueError,'preimage'):S.apply_feature(files,SPEC)
 def test_missing_owner_rejected(self):
  files=dict(self.capacity);del files[SPEC['functions'][0]['owner']]
  with self.assertRaisesRegex(ValueError,'owner missing'):S.apply_feature(files,SPEC)
 def test_changed_body_identity_rejected(self):
  spec=copy.deepcopy(SPEC);spec['functions'][2]['whole_after']+='\n'
  with self.assertRaisesRegex(ValueError,'identity'):S.apply_feature(self.capacity,spec)
 def test_missing_import_preimage_rejected(self):
  files=dict(self.capacity);edit=SPEC['owner_exact_edits'][0];files[edit['owner']]=files[edit['owner']].replace(edit['before'].encode(),b'')
  with self.assertRaisesRegex(ValueError,'preimage'):S.apply_feature(files,SPEC)
 def test_mutated_inverse_rejected(self):
  files=S.apply_feature(self.capacity,SPEC);after=SPEC['functions'][0]['whole_after'].encode('ascii')
  files[S.RP]=files[S.RP].replace(after,after.replace(b'retained_enable',b'changed_enable',1))
  with self.assertRaisesRegex(ValueError,'preimage'):S.apply_feature(files,SPEC,reverse=True)
 def test_original_mapping_not_mutated(self):
  saved=dict(self.capacity);S.apply_feature(self.capacity,SPEC);self.assertEqual(self.capacity,saved)
if __name__=='__main__':
 if not(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize):raise SystemExit('use python3 -I -S -B')
 unittest.main()
