def make_milestones(spec):
    if spec['kind']=='mapping':
        return {scalar(k):scalar(v)for k,v in spec['items']}
    values=[scalar(v)for v in spec['items']]
    if spec['kind']=='list':return values
    if spec['kind']=='tuple':return tuple(values)
    if spec['kind']=='generator':return (v for v in values)
    raise ValueError('unrecognized fixed milestone container')
