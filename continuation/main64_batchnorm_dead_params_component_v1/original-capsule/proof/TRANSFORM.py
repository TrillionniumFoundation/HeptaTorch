import re
EDITS=(
("block b13(v148:mutbuf)\n","block b13()\n"),
("block b21(v250:mutbuf)\n","block b21()\n"),
("block b26(v306:mutbuf)\n","block b26()\n"),
("  branch v122 b13(v106) b11(","  branch v122 b13() b11("),
("  branch v147 b13(v123) b14(","  branch v147 b13() b14("),
("  branch v249 b21(v227) b23(","  branch v249 b21() b23("),
("  branch v305 b26(v283) b28(","  branch v305 b26() b28("),
)
def transform(before):
 assert before.startswith("fn batchnorm_eval(") and before.endswith("\nend\n")
 after=before
 for old,new in EDITS:
  assert after.count(old)==1 and after.count(new)==0,(old,new)
  after=after.replace(old,new,1)
 return after
def inverse(after):
 before=after
 for old,new in reversed(EDITS):
  assert before.count(new)==1 and before.count(old)==0,(old,new)
  before=before.replace(new,old,1)
 return before
