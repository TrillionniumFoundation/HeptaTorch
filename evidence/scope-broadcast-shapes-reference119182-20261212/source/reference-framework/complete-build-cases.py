def build_cases():
 rows=[];seen=set()
 def add(sa,sb,ar=None,br=None):
  sa=tuple(sa);sb=tuple(sb);ar=len(sa)if ar is None else ar;br=len(sb)if br is None else br
  need(all(type(x)is int and 0<=x<=MASK for x in sa+sb+(ar,br)),"u64 shape domain")
  key=(sa,sb,ar,br)
  if key not in seen:seen.add(key);rows.append(key)
 for sa,sb in[
  ((),()),((2,3),(1,3)),((2,1),(1,3)),((0,3),(1,3)),((1,3),(0,3)),
  ((0,),(2,)),((2,3),(4,3)),((3,),(2,3)),((2,3),(3,)),((1,),(1,)),
  ((2,),(3,)),((0,),(0,)),((MASK,),(1,)),((1,),(MASK,)),((MASK,),(0,)),
  ((1,)*64,(1,)),((2,)*64,(1,)*64),((1,)*65,()),((),(1,)*65)]:
  add(sa,sb)
 add((),(),MASK,0);add((),(),0,MASK)
 shapes=[s for r in range(5)for s in itertools.product((0,1,2,3),repeat=r)]
 for sa in shapes:
  for sb in shapes:add(sa,sb)
 for rank in(5,6,8,16,31,32,63,64):
  inputs={(1,)*rank,(2,)+(1,)*(rank-1),(1,)*(rank-1)+(3,),(0,)+(1,)*(rank-1),(1,)*(rank-1)+(0,),
          (0,)*rank,(2,)*rank,(1,2,3)+(1,)*(rank-3),(MASK,)+(1,)*(rank-1)}
  for sa in sorted(inputs):
   for sb in sorted(inputs):add(sa,sb)
   for ir in(0,1,rank//2,rank-1):
    for sb in((),(1,)*ir,sa[rank-ir:]if ir else(),(2,)*ir):
     add(sa,sb);add(sb,sa)
  for axis in range(rank):
   sa=[1]*rank;sb=[1]*rank;sa[axis]=2;sb[axis]=3;add(sa,sb)
   sb[axis]=1;add(sa,sb);add(sb,sa)
   sa[axis]=0;add(sa,sb);add(sb,sa)
 return rows
