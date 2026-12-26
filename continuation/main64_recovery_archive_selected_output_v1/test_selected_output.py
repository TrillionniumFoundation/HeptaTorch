#!/usr/bin/env python3
"""UNEXECUTED finite selector/copy fixtures; no production archive or SOURCE."""
import importlib.util
import os
from pathlib import Path
import tempfile
import unittest

HERE=Path(__file__).absolute().parent
spec=importlib.util.spec_from_file_location("archive_selected_output_fixture",HERE/"recover_selected.py")
W=importlib.util.module_from_spec(spec)
spec.loader.exec_module(W)

class SelectedOutputTests(unittest.TestCase):
 def setUp(self):
  W.watch.clear();W.BUDGET=W.WorkerBudget()
 def tearDown(self):
  W.watch.clear();W.BUDGET=None
 def fixture(self,base):
  restored=base/"restored";root=restored/"public/one"
  bodies={"a.txt":b"whole selected A\n","nested/b.py":b"answer = 1\n"}
  expected={};files={};current={}
  for name,raw in bodies.items():
   path=root/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw);path.chmod(0o600)
   key="public/one/"+name;row=W.fact(path);expected[name]=W.pin(raw)
   files[key]=dict(**W.pin(raw),physical=row["physical"])
   current[key]=dict(**W.pin(raw),physical=row["physical"])
  return restored,dict(files=files),current,expected,bodies

 def test_all_six_original_selector_controls(self):
  controls=W.selection_controls()
  self.assertEqual(len(controls),6)
  self.assertEqual([x["status"]for x in controls],
                   ["ACCEPTED","ACCEPTED","REJECTED","REJECTED","REJECTED","REJECTED"])

 def test_selected_group_complete_copy_and_independent_compare(self):
  with tempfile.TemporaryDirectory()as directory:
   base=Path(directory);restored,M,current,expected,bodies=self.fixture(base);dest=base/"selected"
   rows,group=W.select_group(M,current,restored,expected,dest,"source70",True)
   self.assertEqual(group["selected_root"],"public/one")
   self.assertEqual([r["relative_path"]for r in rows],sorted(expected))
   again,readgroup=W.select_group(M,current,restored,expected,dest,"source70",False)
   self.assertEqual(rows,again);self.assertEqual(group,readgroup)
   for name,raw in bodies.items():
    self.assertEqual((dest/name).read_bytes(),raw)
    self.assertEqual((dest/name).stat().st_mode&0o777,0o600)
   W.stable()

 def test_changed_current_body_mode_and_extra_leaf_fail(self):
  for change in("bytes","mode","extra"):
   with self.subTest(change=change),tempfile.TemporaryDirectory()as directory:
    W.watch.clear();base=Path(directory);restored,M,current,expected,bodies=self.fixture(base);dest=base/"selected"
    W.select_group(M,current,restored,expected,dest,"source70",True)
    if change=="bytes":(dest/"a.txt").write_bytes(b"X"*len(bodies["a.txt"]))
    elif change=="mode":(dest/"a.txt").chmod(0o400)
    else:(dest/"extra").write_bytes(b"unexpected")
    with self.assertRaises(AssertionError):
     W.select_group(M,current,restored,expected,dest,"source70",False)

 def test_missing_or_changed_original_still_fails(self):
  for change in("missing","bytes","hardlink"):
   with self.subTest(change=change),tempfile.TemporaryDirectory()as directory:
    W.watch.clear();base=Path(directory);restored,M,current,expected,bodies=self.fixture(base);dest=base/"selected"
    target=restored/"public/one/a.txt"
    if change=="missing":target.unlink()
    elif change=="bytes":target.write_bytes(b"X"*len(bodies["a.txt"]))
    else:os.link(target,base/"alias")
    with self.assertRaises((AssertionError,OSError)):
     W.select_group(M,current,restored,expected,dest,"source70",True)

 def test_tool_uses_full_identity_aliases_and_original755_output(self):
  with tempfile.TemporaryDirectory()as directory:
   base=Path(directory);restored=base/"restored";raw=b"tiny whole tool original"
   e=dict(file="stack-module-compiler",**W.pin(raw));files={};current={}
   for name in("early/different-name.bin","later/stack-module-compiler"):
    path=restored/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw);path.chmod(0o600)
    f=W.fact(path);files[name]=dict(**W.pin(raw),physical=f["physical"]);current[name]=dict(**W.pin(raw),physical=f["physical"])
   dest=base/"tools";rows=W.select_tools(dict(files=files),current,restored,dict(compiler=e),dict(compiler=W.pin(raw)),dest,True)
   self.assertEqual(rows[0]["chosen_original_member"],"early/different-name.bin")
   self.assertEqual(rows[0]["complete_original_aliases"],sorted(files))
   self.assertEqual((dest/e["file"]).stat().st_mode&0o777,0o755)
   self.assertEqual((dest/e["file"]).read_bytes(),raw)
   self.assertEqual(rows,W.select_tools(dict(files=files),current,restored,dict(compiler=e),dict(compiler=W.pin(raw)),dest,False))
   (dest/e["file"]).chmod(0o600)
   with self.assertRaises(AssertionError):
    W.select_tools(dict(files=files),current,restored,dict(compiler=e),dict(compiler=W.pin(raw)),dest,False)

if __name__=="__main__":unittest.main()
