#!/usr/bin/env python3
"""Reproducible draft HIA generator edits. No Torch or HIA execution."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
parent=ROOT.parent/'hia2073-source'
old=(parent/'build-numerics.js').read_text()
helpers=(ROOT/'helper-generation.js.txt').read_text()
edits=[]
def edit(before,after):
 global old
 assert old.count(before)==1,(before[:100],old.count(before))
 edits.append({'before':before,'after':after})
 old=old.replace(before,after)
edit(' checked("tad218_backward",',helpers+' checked("tad218_backward",')
edit('''   h.branch(h.cmp("eq",h.word(h.env.root,8),h.c(0)),"commit",Object.values(h.env),"strides",Object.values(h.env));
   h.block("strides",[U("s","mutbuf"),U("root"),U("seed"),U("floor"),U("leaf"),U("contribution")]);
''','''   h.bind("policy",h.call("tad218_gradient_policy",h.env.s,h.env.root,h.env.leaf));
   requireOp(h,h.cmp("ne",h.env.policy,h.c(0)));
   h.branch(h.cmp("eq",h.env.policy,h.c(3)),"strides",Object.values(h.env),"commit",Object.values(h.env));
   h.block("strides",[U("s","mutbuf"),U("root"),U("seed"),U("floor"),U("leaf"),U("contribution"),U("policy")]);
''')
edit('''   h.block("commit",[U("s","mutbuf"),U("root"),U("seed"),U("floor"),U("leaf"),U("contribution")]);
   h.put(h.env.contribution,200,h.c(1));
   ok(h,"bump_version",h.env.s,h.env.contribution);
   ok(h,"typed_autograd217_accumulate",h.env.s,h.env.leaf,h.env.contribution);
''','''   h.block("commit",[U("s","mutbuf"),U("root"),U("seed"),U("floor"),U("leaf"),U("contribution"),U("policy")]);
   h.put(h.env.contribution,200,h.c(1));
   const commitArgs=[h.env.s,h.env.root,h.env.seed,h.env.floor,h.env.leaf,h.env.contribution];
   h.branch(h.cmp("eq",h.env.policy,h.c(1)),"accumulate",commitArgs,"bump",commitArgs);
   h.block("bump",[U("s","mutbuf"),U("root"),U("seed"),U("floor"),U("leaf"),U("contribution")]);
   ok(h,"bump_version",h.env.s,h.env.contribution);
   h.jump("accumulate",Object.values(h.env));
   h.block("accumulate",[U("s","mutbuf"),U("root"),U("seed"),U("floor"),U("leaf"),U("contribution")]);
   ok(h,"typed_autograd217_accumulate",h.env.s,h.env.leaf,h.env.contribution);
''')
original=(parent/'build-numerics.js').read_text()
inverse=old
for e in reversed(edits):
 assert inverse.count(e['after'])==1
 inverse=inverse.replace(e['after'],e['before'])
assert inverse==original
for name,text in {'build-numerics.js':old,'parent-build-core.js':(parent/'build-core.js').read_text(),'typed-ssa-check.js':(parent/'typed-ssa-check.js').read_text(),'generator-inverse.json':json.dumps({'before':original,'after':old,'edits':edits},indent=2)+'\n'}.items():
 p=ROOT/name
 with p.open('x') as f:f.write(text)
print(json.dumps({'status':'DRAFT_GENERATOR_ONLY','edits':len(edits),'bytes':len(old.encode()),'sha256':hashlib.sha256(old.encode()).hexdigest()}))
