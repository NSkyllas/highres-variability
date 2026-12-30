"""Illustrate continuous events, seasonal risk and comparison uncertainty."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import matplotlib.dates as mdates
import h5py
import rasterio
import numpy as np
import pandas as pd
from .thirteen import CACHE,OUT,DATES
from .twelve_report import finish,ink,teal,clay,countries

def page(n,title,deck):
    f=plt.figure(figsize=(10,7.4))
    f.text(.065,.935,f'HIGHRES VARIABILITY    /    13    •    EVENT DISTRIBUTIONS                                       1990–2019     /     {n:02d}',color=teal,weight='bold')
    f.text(.065,.85,title,size=21,weight='bold')
    f.text(.065,.785,deck,size=11)
    return f

def panels(f):
    return [f.add_axes([.1+.465*i,.255,.37,.42]) for i in range(2)]

def main():
    scores=pd.read_csv(OUT/'scores.csv').query('product=="CHELSA"')
    keys=['dry','wet','ice','frost','warm','heatwave','heavy']
    labels=['Dry','Wet','Ice','Frost','Warm','Heatwave','Heavy precip.']
    with PdfPages('reports/highres_report_session13_v1_2026-12-22.pdf') as pdf:
        f=page(1,'How many observed spells did CHELSA detect?','An event must overlap an observed spell by at least one day. Each event can match only once.')
        a=f.add_axes([.205,.245,.71,.44])
        for i,(c,name) in enumerate(countries.items()):
            v=scores[scores.country==c].set_index('event').loc[keys].detection*100
            a.barh(np.arange(7)+.37*i,v,.33,color=[teal,clay][i],label=name)
            for j,t in enumerate(v):a.text(t+1,j+.37*i,f'{t:.0f}%',va='center',size=9)
        a.set_yticks(np.arange(7)+.185,labels);a.invert_yaxis();a.set_xlim(0,100)
        a.legend(ncol=2,frameon=False,loc='lower center',bbox_to_anchor=(.5,1))
        finish(pdf,f,'Equal weight per station with observed events. Up to 26 Dutch and 86 Swiss sites qualified.\nOnly 59 Swiss sites recorded a qualifying heatwave. Heavy precipitation starts at 20 mm per day.\nAgreement on dry spells is substantially higher than on heatwaves or heavy precipitation.')
        f=page(2,'Does a dry spell last a second week?','Fraction of spells reaching each duration, conditional on reaching seven days. Every spell has one vote.')
        t=pd.read_csv(OUT/'survival.csv').query('event=="dry" and season=="annual"')
        for a,(c,name) in zip(panels(f),countries.items()):
            for p,col in zip(['Station','CHELSA','ERA5','EOBS'],[ink,teal,clay,'#856baa']):
                r=t[(t.country==c)&(t['product']==p)].iloc[0]
                x=np.arange(7,26)
                a.step(x,[100*r[f'd{i}']/r.d7 for i in x],where='post',color=col,label=p,lw=2)
                a.scatter([14],[100*r.d14/r.d7],color=col,s=22)
            a.set_title(name,weight='bold');a.set_xticks([7,10,14,18,21,25]);a.set_ylim(0,103);a.set_xlabel('Duration (days)');a.set_ylabel('Spells remaining (%)');a.grid(axis='y',alpha=.18)
        a.legend(frameon=False,loc='upper right')
        finish(pdf,f,'Of observed seven-day spells, 26.6% reached day 14 in the Netherlands and 24.3% in Switzerland.\nCHELSA estimates 22.2% and 18.8%. Its paired deficits are 4.4 and 5.5 percentage points.\nThe 95% block intervals for both differences exclude zero. Dry days receive less than 1 mm.')
        f=page(3,'Where does CHELSA show persistent dryness?','Percentage of seven-day dry spells reaching two weeks. Native grid, with at least 20 eligible spells.')
        for j,(c,name) in enumerate(countries.items()):
            a=f.add_axes([.055+.47*j,.27,.42,.42])
            with rasterio.open(CACHE/f'{c}-dry.tif') as r:
                v=r.read(16,masked=True)
                im=a.imshow(np.ma.masked_where(r.read(13)<20,v),vmin=8,vmax=32,aspect=1/np.cos(np.deg2rad((r.bounds.top+r.bounds.bottom)/2)),cmap='YlGnBu',interpolation='nearest')
            a.set_title(name,weight='bold');a.axis('off')
        f.colorbar(im,cax=f.add_axes([.29,.21,.42,.017]),orientation='horizontal',extend='both')
        finish(pdf,f,'Across cells matched on annual temperature and precipitation, the median absolute difference is\n1.4 percentage points in the Netherlands and 2.1 in Switzerland. The maps use different spatial scales.\nThese are product contrasts. Session 15 will examine whether field observations support them.')
        f=page(4,'What changes when the onset must agree?','Percentage of observed events matched by start date. Each tolerance is evaluated independently.')
        for a,(c,name) in zip(panels(f),countries.items()):
            t=scores[scores.country==c].set_index('event')
            for k,label,col in zip(['dry','frost','heatwave','heavy'],['Dry','Frost','Heatwave','Heavy precip.'],[teal,ink,clay,'#856baa']):
                a.plot([0,1,3],100*t.loc[k,['onset_0','onset_1','onset_3']].astype(float),'-o',label=label,color=col)
            a.set_xticks([0,1,3],['Exact','±1 day','±3 days']);a.set_ylim(0,90);a.set_title(name,weight='bold');a.grid(axis='y',alpha=.2)
        f.legend(*a.get_legend_handles_labels(),loc='center',bbox_to_anchor=(.5,.18),ncol=4,frameon=False)
        finish(pdf,f,'A three-day tolerance raises Swiss dry-spell onset agreement from 38% to 80%. Dutch heavy precipitation\nonly moves from 28% to 33%. Timing offsets alone cannot account for most missed heavy events.')
        f=page(5,'What does a dry spell look like on the ground?','Daily spell timelines for June–August 2018. Coloured bars mark consecutive days below 1 mm.')
        with h5py.File(CACHE/'stations.h5') as h:
            g=h['dry']
            for row,(site,title) in enumerate([('260','De Bilt'),('BER','Bern')]):
                a=f.add_axes([.19,.505-.29*row,.72,.185])
                ids=np.where(h['station'][:]==site.encode())[0]
                for i,ix in enumerate(ids):
                    lo,hi=g['offset'][ix:ix+2]
                    e=g['events'][lo:hi]
                    for rec in e[(e['end']>=DATES.get_loc('2018-06-01'))&(e['start']<=DATES.get_loc('2018-08-31'))]:
                        a.barh(i,int(rec['active']),left=mdates.date2num(DATES[rec['start']]),height=.7,color=[ink,teal,clay,'#97733e','#7664a1','#608baf'][i])
                a.set_yticks(range(6),['Station','CHELSA','ERA5','ERA5-Land','AgERA5','E-OBS'],size=8);a.invert_yaxis()
                a.set_xlim(pd.Timestamp('2018-06-01'),pd.Timestamp('2018-09-01'))
                a.xaxis.set_major_locator(mdates.DayLocator(bymonthday=[1,15]));a.xaxis.set_major_formatter(mdates.DateFormatter('%d %b'));a.set_title(title,loc='left',weight='bold')
        finish(pdf,f,'A single wet day can divide one observed spell into two shorter ones in a product. These are illustrative\nsite histories. The full catalogues keep events intact across calendar boundaries.')
        f=page(6,'Does CHELSA improve on ERA5?','Difference in detection rates, in percentage points. Positive values favour CHELSA.')
        t=pd.read_csv(OUT/'contrasts.csv').query('stat=="detection"')
        for j,(c,name) in enumerate(countries.items()):
            a=f.add_axes([.18+.43*j,.245,.32,.43]);a.axvline(0,color='#9faeb5',ls='--')
            for i,k in enumerate(keys):
                r=t[(t.country==c)&(t.event==k)].iloc[0]
                a.plot([100*r.low,100*r.high],[i,i],lw=3,color=[teal,clay][j]);a.scatter(100*r.difference,i,color=ink,zorder=3)
            a.set_title(name,weight='bold');a.set_yticks(range(7),labels);a.invert_yaxis();a.set_xlim(-16,40)
        finish(pdf,f,'Unlike page 1, each observed event has equal weight. Lines give 95% intervals from 1,000 paired\nresamples of three-year and spatial blocks. CHELSA gains on Swiss frost and heatwaves, but misses\nmore Swiss heavy precipitation events than ERA5. Shared inputs limit causal interpretation.')
if __name__=='__main__':main()
