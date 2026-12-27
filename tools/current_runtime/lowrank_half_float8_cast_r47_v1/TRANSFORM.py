"""Exact whole-function edit application; no numerical interpretation."""
def transform(raw,row):
 b=raw.decode();assert b==row["before_utf8"]
 for e in row["exact_edits"]:
  assert b.count(e["before"])==1
  b=b.replace(e["before"],e["after"],1)
 assert b==row["after_utf8"]
 return b.encode()
def inverse(raw,row):
 a=raw.decode();assert a==row["after_utf8"]
 for e in reversed(row["exact_edits"]):
  assert a.count(e["after"])==1
  a=a.replace(e["after"],e["before"],1)
 assert a==row["before_utf8"]
 return a.encode()
