"""Read one event series without expanding the full catalogue."""
import argparse
import h5py
import numpy as np
import pandas as pd
from .thirteen import CACHE,DATES,RULES

def extract(source,key,location,product='Station'):
    with h5py.File(CACHE/f'{source}.h5') as f:
        if source=='stations':
            candidates=np.flatnonzero((f['station'][:]==str(location).encode())&(f['product'][:]==product.encode()))
            if len(candidates)!=1:raise ValueError('Specify one valid station ID and product')
            i=int(candidates[0])
            country=f['country'][i].decode()
        else:
            i=int(location)
            if not 0<=i<len(f['lat']):raise IndexError('Land index outside mask')
            country=source
            product='CHELSA'
        g=f[key]
        first,stop=g['offset'][i:i+2]
        t=pd.DataFrame(g['events'][first:stop])
        t['event_id']=[f'{source}-{key}-{j}' for j in range(first,stop)]
        t['lat']=f['lat'][i];t['lon']=f['lon'][i]
    t['location']=location;t['country']=country;t['product']=product;t['event']=key
    t['duration']=t.end-t.start+1
    t['start']=DATES[t.start.values];t['end']=DATES[t.end.values]
    t['year']=t.start.dt.year
    t['season']=np.take(['djf','mam','jja','son'],(t.start.dt.month%12)//3)
    t['winter_label_year']=t.year+(t.start.dt.month==12).astype(int)
    t['gap']=t.gap.mask(t.gap<0).astype('Int64')
    for bit,label in enumerate(['left_open','right_open','inverted','outside']):t[label]=(t['flags']&(1<<bit))!=0
    if RULES[key][0]=='pr':t['total_mm']=t['mean'].astype(float)*t.active
    return t

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',choices=['stations','NLD','CHE'])
    parser.add_argument('key',choices=RULES)
    parser.add_argument('location',help='Station code or zero-based land index')
    parser.add_argument('--product',default='Station')
    args=parser.parse_args()
    print(extract(**vars(args)).to_csv(index=False),end='')
