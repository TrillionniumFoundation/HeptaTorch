"""Expand the same frozen240 geometries for two actual public scan operations."""
OPERATIONS=('cumprod','cumsum')
def expand(source):
    base=source['cases']
    if len(base)!=240 or any(c['index']!=i for i,c in enumerate(base)):raise ValueError('complete frozen240 base cases')
    return [dict(c,source_index=c['index'],index=oi*240+c['index'],operation=operation,name=operation+'-'+c['name']) for oi,operation in enumerate(OPERATIONS) for c in base]
