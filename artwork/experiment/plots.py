"""Rebuild the five chapter 6 plots using the CSV files in this directory."""
import csv
from pathlib import Path
import os
import numpy as np
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.font_manager import FontProperties, fontManager
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

DATA = Path(__file__).resolve().parent
OUT = DATA.parents[1] / 'figure'
FONTS = Path(os.environ.get('PAPER_FONTS', 'C:/Windows/Fonts' if os.name=='nt' else '/mnt/c/Windows/Fonts'))
for n in ['times.ttf', 'timesi.ttf', 'timesbd.ttf', 'simsun.ttc']:
    fontManager.addfont(str(FONTS/n))
cn = FontProperties(fname=str(FONTS/'simsun.ttc'),size=9)
mpl.rcParams.update({
    'font.family':'Times New Roman','font.size':9, 'axes.labelsize':9, 'axes.linewidth':.62,
    'xtick.direction':'in','ytick.direction':'in','xtick.major.size':2.7,'ytick.major.size':2.7,
    'xtick.major.width':.6,'ytick.major.width':.6,'xtick.major.pad':3,'ytick.major.pad':3,
    'legend.frameon':False,'legend.handletextpad':.5,'legend.borderpad':0,'pdf.fonttype':42,
    'axes.unicode_minus':True, 'axes.axisbelow':True, 'lines.linewidth':1.15,
    'mathtext.fontset':'stix','hatch.linewidth':.4,'pdf.compression':9,
})
BLUE, RED, BLACK, GRID='#005C94','#BB4616','#15191D','#CECFD2'
NAMES=['混合集','压力集','复测集']

def read(name):
    with (DATA/(name+'.csv')).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))

def finish(f, index):
    f.savefig(OUT/f'fig{index}.pdf',bbox_inches='tight',pad_inches=.03,metadata={'CreationDate':None})
    plt.close(f)

def legend(f,handles,cols,top=1.0,space=1.8):
    f.legend(handles=handles,ncol=cols,loc='upper center',bbox_to_anchor=(.5,top),
             prop=cn,columnspacing=space,handlelength=2.15,borderaxespad=0)

def line(label,c,ls,mark):
    return Line2D([],[],color=c,ls=ls,marker=mark,markersize=3.6,mfc='white',mew=.85,label=label)

def panels(titles,height):
    f,axs=plt.subplots(1,2,figsize=(5.75,height))
    f.subplots_adjust(left=.09,right=.986,top=.80,bottom=.22,wspace=.36)
    for a,t in zip(axs,titles):
        a.set_xlabel(t,fontproperties=cn,labelpad=3)
        a.grid(axis='y',color=GRID,lw=.38)
    return f,axs

def ecdf():
    data=read('ecdf')
    f,axs=panels(['(a) 压力集全部查询','(b) 块 Gap 邻域'],2.13)
    f.subplots_adjust(wspace=.12,left=.10,bottom=.29,top=.84)
    styles=[('fallback','无匹配版',BLACK,'--','s'),('g4','精简匹配版',BLUE,'-','o'),
            ('e32','扩展匹配版',RED,'-.','^')]
    legend(f,[line(*v[1:]) for v in styles],3)
    for a,layer in zip(axs,['all','block']):
        a.set(xlim=(0,60),ylim=(60,101),xticks=np.arange(0,61,10),yticks=[60,70,80,90,100])
        a.axvline(10,color='#65696D',lw=.8,ls=(0,(2,2)))
        for code,_,color,ls,mark in styles:
            rows=[r for r in data if r['method']==code and r['stratum']==layer]
            x=np.array([int(r['abs_error_ps']) for r in rows])
            y=np.array([100*float(r['cdf']) for r in rows])
            a.step(x,y,where='post',color=color,ls=ls,lw=1.15)
            at=np.array([10,30,50])
            a.plot(at,y[np.searchsorted(x,at,side='right')-1],mark,color=color,mfc='white',ms=3.6,mew=.78)
        a.set_xlabel('绝对误差 (ps)\n'+a.get_xlabel(),fontproperties=cn,labelpad=2)
    axs[0].set_ylabel('累计比例 (%)',fontproperties=cn)
    axs[1].tick_params(labelleft=False)
    finish(f,6)

def sweep():
    r=np.genfromtxt(DATA/'scan.csv',delimiter=',',names=True,dtype=int)
    r=r[(r['dx']>=44)&(r['dx']<=64)]
    x=r['dx']
    f,axs=panels(['(a) 延时重建','(b) 有符号误差'],2.05)
    f.subplots_adjust(wspace=.34,left=.108,bottom=.31,top=.84)
    truth,normal,phase=r['gold'],r['ordinary'],r['residue']
    legend(f,[line('精确最短路',BLACK,'-',None),line('直接位移插值',RED,'--','s'),
              line('余数分组插值',BLUE,'None','o')],3,space=1.4)
    for a in axs:
        a.set(xlim=(43.5,64.5),xticks=[44,48,52,56,60,64])
        for pos in [50,60]:
            a.axvline(pos,color='#929599',lw=.6,ls=(0,(3,2)))
        a.set_xlabel('水平位移 (格)\n'+a.get_xlabel(),fontproperties=cn,labelpad=2)
    a,b=axs
    a.set(ylim=(1090,1520),yticks=[1100,1200,1300,1400,1500])
    b.set(ylim=(-30,82),yticks=[-20,0,20,40,60,80])
    a.set_ylabel('延时 (ps)',fontproperties=cn)
    b.set_ylabel('误差 (ps)',fontproperties=cn)
    a.plot(x,truth,color=BLACK,lw=1.15,zorder=3)
    b.axhline(0,color=BLACK,lw=.65)
    for ax,offset in [(a,0),(b,truth)]:
        ax.plot(x,normal-offset,'--s',color=RED,ms=3.2,mew=.75,mfc='white',zorder=2)
        ax.plot(x,phase-offset,'o',color=BLUE,mfc='white',ms=3.4,mew=1,zorder=4)
    b.annotate('+67 ps',xy=(52,67),xytext=(55,64),color=BLACK,va='center',
               arrowprops=dict(arrowstyle='->',color=BLACK,lw=.6,shrinkB=3))
    finish(f,7)

def dot_axes(height):
    f,a=plt.subplots(figsize=(5.3,height))
    f.subplots_adjust(left=.18,right=.97,bottom=.26,top=.82)
    for side in ('left','right','top'):
        a.spines[side].set_visible(False)
    a.tick_params(axis='y',length=0)
    a.grid(axis='x',color=GRID,lw=.45)
    return f,a

def dual():
    f,a=dot_axes(1.54)
    f.subplots_adjust(left=.235,bottom=.27)
    a.set(xlim=(0,36),ylim=(-.53,2.53),xticks=range(0,36,5),yticks=[])
    data=read('dual')
    legend(f,[Line2D([],[],marker='o',ls='None',color=BLUE,ms=4.8,label='联合选择'),
              Line2D([],[],marker='s',ls='None',color=RED,ms=4.5,mfc='white',label='独立选择')],2,.994)
    for i,k in enumerate(['mixed','stress','repeat']):
        y=2-i
        rows={r['method']:r for r in data if r['set']==k}
        l,r=[float(rows[m]['mae']) for m in ('default','independent')]
        a.plot([l,r],[y,y],c='#79868E',lw=1.25)
        a.text(-6.7,y,NAMES[i],fontproperties=cn,ha='right',va='center')
        a.text(-.75,y,'($n$ = '+format(int(rows['default']['n']),',')+')',ha='right',va='center')
        for v,c,m,sign,ha in [(l,BLUE,'o',-1,'right'),(r,RED,'s',1,'left')]:
            a.plot(v,y,m,ms=4.6,color=c,mfc=c if sign<0 else 'white',mew=1)
            a.text(v+sign*.7,y,f'{v:.2f}',color=c,ha=ha,va='center')
    a.set_xlabel('平均绝对误差 (ps)',fontproperties=cn,labelpad=2)
    finish(f,8)

def branches():
    data=read('branches')
    names=['局部查询','主曲面','粗估或提前返回','快速估值或回退','显式扫描']
    groups=[['local_table','local_arcs'],['regular_only'],['coarse_alternate','early_direct'],
            ['no_coverage','shortcut'],['single_scan','dual_scan']]
    fills=['#f3f3f3','#94B6C8','#d2d7db','#676f76',RED]
    patterns=['///','','...','','']
    f,a=dot_axes(1.65)
    f.subplots_adjust(left=.11,right=.88,bottom=.23,top=.79)
    handles=[Patch(facecolor=c,edgecolor='#4f565b',hatch=h,lw=.45,label=n) for n,c,h in zip(names,fills,patterns)]
    f.legend(handles=handles,ncol=5,prop=FontProperties(fname=cn.get_file(),size=8.4),
             loc='upper center',bbox_to_anchor=(.5,.978),columnspacing=.85,handlelength=1.1,borderaxespad=0)
    a.set(xlim=(0,100),ylim=(-.55,2.5),xticks=[0,25,50,75,100],yticks=[])
    for i,k in enumerate(['fresh','stress25','independent_stress25']):
        y=2-i
        sub={r['branch']:float(r['share'])*100 for r in data if r['dataset']==k}
        left=0.
        for j,group in enumerate(groups):
            v=sum(sub[g] for g in group)
            a.barh(y,v,left=left,height=.56,color=fills[j],hatch=patterns[j],edgecolor='#454a4e',linewidth=.4)
            if j==1: a.text(left+v/2,y,f'{v:.1f}%',ha='center',va='center',fontsize=8.6)
            left+=v
        assert abs(left-100)<1e-7
        a.text(-2,y,NAMES[i],ha='right',va='center',fontproperties=cn)
        a.text(102,y,f'{v:.2f}%',ha='left',color=RED,va='center',weight='bold')
    a.set_xlabel('查询占比 (%)',fontproperties=cn,labelpad=1)
    finish(f,9)

def timing():
    f,a=dot_axes(1.35)
    f.subplots_adjust(left=.13,right=.97,bottom=.27,top=.93)
    a.set(xlim=(-.06,.57),ylim=(-.57,1.56),xticks=np.arange(0,.6,.1),yticks=[])
    a.axvline(0,c=BLACK,ls='--',lw=.75)
    data=read('timing')
    for k,y,name in [('ordinary',1,'普通负载'),('pressure',0,'压力负载')]:
        t={(r['method'],int(r['round'])):float(r['route']) for r in data if r['workload']==k}
        diff=np.array([t['no-margin',i]-t['default',i] for i in range(1,7)])
        a.text(-.069,y,name,ha='right',va='center',fontproperties=cn)
        groups=[]
        for v in sorted(diff):
            if groups and v-groups[-1][-1]<.016: groups[-1].append(v)
            else: groups.append([v])
        for g in groups:
            for i,v in enumerate(g):
                a.plot(v,y+(i-(len(g)-1)/2)*.205,'o',mfc='white',mec=BLUE,mew=1,ms=4.55)
        a.plot(diff.mean(),y-.32,'D',mfc=RED,mec=RED,ms=3.7)
        a.text(diff.mean()+(.013 if y else -.013),y-.32,f'{diff.mean():.3f} s',ha='left' if y else 'right',va='center',color=RED)
    a.set_xlabel('每轮节省的估算时间 (s)',fontproperties=cn,labelpad=1)
    finish(f,10)

if __name__=='__main__':
    ecdf()
    sweep()
    dual()
    branches()
    timing()

