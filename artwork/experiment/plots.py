"""Rebuild the chapter 6 plots using the CSV files in this directory."""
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
GREEN, VIOLET, CYAN = '#c7daa3', '#c9bfdc', '#85c8d8'
OLIVE, PURPLE, BLUE = '#536e22', '#6b4f91', '#006987'
ACCENT, BLACK, GRID = '#1766a2', '#121619', '#d1d5d8'
COLORS = [GREEN, VIOLET, CYAN]
CONFIGS = ['无匹配版', '精简匹配版', '扩展匹配版']
METHODS = ['fallback', 'g4', 'e32']
SETS = ['fresh', 'stress25', 'independent_stress25']
small = FontProperties(fname=cn.get_file(),size=8.4)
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
    styles=[('fallback','无匹配版',OLIVE,'--','s'),('g4','精简匹配版',PURPLE,'-','o'),
            ('e32','扩展匹配版',BLUE,'-.','^')]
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
    finish(f,7)

def sweep():
    r=np.genfromtxt(DATA/'scan.csv',delimiter=',',names=True,dtype=int)
    r=r[(r['dx']>=44)&(r['dx']<=64)]
    x=r['dx']
    f,axs=panels(['(a) 延时重建','(b) 有符号误差'],2.05)
    f.subplots_adjust(wspace=.34,left=.108,bottom=.31,top=.84)
    truth,normal,phase=r['gold'],r['ordinary'],r['residue']
    legend(f,[line('精确最短路',BLACK,'-',None),line('直接位移插值',OLIVE,'--','s'),
              line('余数分组插值',PURPLE,'None','o')],3,space=1.4)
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
        ax.plot(x,normal-offset,'--s',color=OLIVE,ms=3.2,mew=.75,mfc='white',zorder=2)
        ax.plot(x,phase-offset,'o',color=PURPLE,mfc='white',ms=3.4,mew=1,zorder=4)
    b.annotate('+67 ps',xy=(52,67),xytext=(55,64),color=BLACK,va='center',
               arrowprops=dict(arrowstyle='->',color=BLACK,lw=.6,shrinkB=3))
    finish(f,8)

def patches(labels=CONFIGS,colors=COLORS):
    return [Patch(facecolor=c, edgecolor=BLACK, lw=.65, label=n) for n,c in zip(labels,colors)]

def values(group,key):
    data=read('overall')
    sets=SETS if group=='block' else SETS+['sealed']
    return np.array([[float(next(r[key] for r in data if r['stratum']==group
                                and r['method']==m and r['dataset']==ds))
                      for m in METHODS] for ds in sets])

def grouped(a,v,labels,limit,ticks,precision):
    a.set(xlim=(-.53,len(v)-.47),ylim=(0,limit),yticks=ticks)
    a.set_xticks(range(len(v)),labels,fontproperties=small)
    a.tick_params(axis='x',length=0,pad=4)
    a.grid(axis='y',color=GRID,lw=.4)
    for j,fill in enumerate(COLORS):
        for k,y in enumerate(v[:,j]):
            x=k+(j-1)*.302
            a.bar(x,y,width=.245,facecolor=fill,edgecolor=BLACK,lw=.67)
            label_x=x+(.024*(j-1) if len(v)==4 and precision and k==3 else 0)
            a.text(label_x,y+limit*.019,f'{y:.{precision}f}',fontsize=7.5 if len(v)==4 and precision else 7.9,
                   ha='center',va='bottom',bbox=dict(fc='white',ec='none',pad=.1))

def accuracy():
    f,axes=panels(['(a) 平均绝对误差','(b) 第 99 百分位绝对误差'],2.35)
    f.set_figwidth(6.45)
    f.subplots_adjust(left=.065,right=.99,wspace=.22,bottom=.245,top=.83)
    legend(f,patches(),3)
    labels=NAMES+['公开封存集']
    grouped(axes[0],values('all','mae_ps'),labels,4.86,[0,1,2,3,4],2)
    grouped(axes[1],values('all','p99ae_ps'),labels,88,[0,20,40,60,80],0)
    axes[0].set_ylabel('MAE (ps)',labelpad=3)
    axes[1].set_ylabel(r'$P_{99}$ (ps)',labelpad=3)
    finish(f,6)

def regular():
    data=read('regular')
    methods=['ordinary_matched_bilinear','ordinary_uniform_bilinear','residue_bilinear','release_dictionary']
    names=['直接插值（原网格）','直接插值（均匀网格）','余数分组插值','余数分组与共享字典']
    colors=['#e5e6e8',GREEN,VIOLET,CYAN]
    f,axs=panels(['(a) 规则图未采样点','(b) 完整图同侧查询'],2.13)
    f.set_figwidth(6.45)
    f.subplots_adjust(left=.078,right=.99,wspace=.12,top=.82,bottom=.235)
    f.legend(handles=patches(names,colors),ncol=4,prop=small,loc='upper center',
             columnspacing=.86,handlelength=1.22,borderaxespad=0,bbox_to_anchor=(.526,1))
    for ax,ds in zip(axs,['common_holdout_uniform_graph','same_side_primary_only']):
        ax.set_yscale('log')
        ax.set(ylim=(.3,275),xlim=(-.55,1.55))
        ax.set_yticks([.5,1,3,10,30,100],['0.5','1','3','10','30','100'])
        ax.minorticks_off()
        ax.set_xticks([0,1],['MAE',r'$P_{99}$'])
        ax.tick_params(axis='x',length=0,pad=3)
        for i,method in enumerate(methods):
            rec=next(row for row in data if row['set']==ds and row['method']==method)
            for j,key in enumerate(['mae','p99']):
                val=float(rec[key])
                x=j+(i-1.5)*.227
                ax.bar(x,val-.3,bottom=.3,width=.197,fc=colors[i],ec=BLACK,lw=.65)
                fmt=f'{val:.2f}' if j==0 or val%1 else f'{val:.0f}'
                ax.text(x,val*1.08,fmt,ha='center',va='bottom',fontsize=7.8)
    axs[0].set_ylabel('绝对误差 (ps)',fontproperties=cn,labelpad=3)
    axs[1].tick_params(labelleft=False)
    finish(f,9)

def matching():
    f,(a,b)=plt.subplots(1,2,figsize=(6.45,2.25),gridspec_kw={'width_ratios':[1,1.04]})
    f.subplots_adjust(left=.069,right=.99,bottom=.24,top=.77,wspace=.30)
    v=values('block','mae_ps')
    grouped(a,v,NAMES,13.1,range(0,13,3),2)
    a.set_ylabel('MAE (ps)',labelpad=2)
    a.set_xlabel('(a) 块 Gap 邻域',fontproperties=cn)
    a.legend(handles=patches(),loc='lower center',bbox_to_anchor=(.5,1.015),ncol=3,
             columnspacing=.8,handlelength=1.15,prop=small)
    # Percent reduction is labeled independently from the left vertical scale.
    gain=(1-v[:,1]/v[:,0])*100
    for x,y in enumerate(gain):
        a.text(x,11.45,f'−{y:.1f}%',ha='center',va='center',color=ACCENT,fontsize=8.9,weight='bold',
               bbox=dict(facecolor='white',edgecolor='none',pad=.2))
    b.set(xlim=(0,37),ylim=(-.55,2.55),xticks=range(0,36,5))
    b.set_yticks([2,1,0],NAMES,fontproperties=small)
    b.tick_params(axis='y',length=0,pad=4)
    b.grid(axis='x',color=GRID,lw=.4)
    b.set_xlabel('(b) 双端枚举请求的 MAE (ps)',fontproperties=cn)
    handles=[Line2D([],[],ls='None',marker=mark,ms=5,mfc=color,mec=BLACK,mew=.72,label=lab)
             for mark,color,lab in [('o',VIOLET,'联合选择'),('s',GREEN,'独立选择')]]
    b.legend(handles=handles,ncol=2,loc='lower center',bbox_to_anchor=(.5,1.015),prop=small,handlelength=1.0)
    data=read('dual')
    for i,k in enumerate(['mixed','stress','repeat']):
        y=2-i
        rows={r['method']:r for r in data if r['set']==k}
        left,right=[float(rows[m]['mae']) for m in ['default','independent']]
        b.plot([left,right],[y,y],color='#61666b',lw=1.1)
        for val,fill,marker,off,align in [(left,VIOLET,'o',-1,'right'),(right,GREEN,'s',1,'left')]:
            b.plot(val,y,marker,mfc=fill,mec=BLACK,ms=5,mew=.72)
            b.text(val+off*.95,y,f'{val:.2f}',ha=align,va='center',fontsize=8.2)
    finish(f,10)

def selection():
    f,(a,b)=plt.subplots(2,1,figsize=(5.9,3.52),gridspec_kw={'height_ratios':[1.1,1]})
    f.subplots_adjust(left=.14,right=.90,bottom=.136,top=.89,hspace=.61)
    for ax in [a,b]:
        ax.spines[['left','top','right']].set_visible(False)
        ax.grid(axis='x',color=GRID,lw=.4)
        ax.tick_params(axis='y',length=0,pad=6)
    labels=['局部查询','主曲面','粗估或提前返回','快速估值或回退','显式扫描']
    colors=[GREEN,CYAN,'#e6e6e6',VIOLET,ACCENT]
    legend(f,patches(labels,colors),5,space=.83)
    a.set(xlim=(0,100),ylim=(-.55,2.55),xticks=[0,25,50,75,100])
    a.set_yticks([2,1,0],NAMES,fontproperties=cn)
    a.set_xlabel('(a) 各查询路径占比 (%)',fontproperties=cn,labelpad=2)
    data=read('branches')
    groups=[['local_table','local_arcs'],['regular_only'],['coarse_alternate','early_direct'],
            ['no_coverage','shortcut'],['single_scan','dual_scan']]
    for i,k in enumerate(SETS):
        sub={r['branch']:float(r['share'])*100 for r in data if r['dataset']==k}
        start=0
        for j,branch in enumerate(groups):
            v=sum(sub[g] for g in branch)
            a.barh(2-i,v,left=start,height=.60,facecolor=colors[j],edgecolor=BLACK,lw=.5)
            if j==1:
                a.text(start+v/2,2-i,f'{v:.1f}%',ha='center',va='center',fontsize=8.5)
            start+=v
        assert abs(start-100)<1e-7
        a.text(102,2-i,f'{v:.2f}%',ha='left',va='center',color=ACCENT,weight='bold')
    b.set(xlim=(-.06,.57),ylim=(-.6,1.5),xticks=np.arange(0,.6,.1))
    b.set_yticks([1,0],['普通负载','压力负载'],fontproperties=cn)
    b.axvline(0,color=BLACK,ls='--',lw=.7)
    data=read('timing')
    for k,y in [('ordinary',1),('pressure',0)]:
        t={(r['method'],int(r['round'])):float(r['route']) for r in data if r['workload']==k}
        delta=np.array([t['no-margin',i]-t['default',i] for i in range(1,7)])
        groups=[]
        for v in sorted(delta):
            if groups and v-groups[-1][-1]<.018:
                groups[-1].append(v)
            else:
                groups.append([v])
        for g in groups:
            for i,v in enumerate(g):
                b.plot(v,y+(i-(len(g)-1)/2)*.21,'o',mfc=CYAN,mec=BLACK,mew=.7,ms=4.6)
        b.plot(delta.mean(),y-.33,'D',mfc=PURPLE,mec=BLACK,mew=.6,ms=4)
        b.text(delta.mean()+(.012 if y else -.012),y-.33,f'{delta.mean():.3f} s',
               ha='left' if y else 'right',va='center',color=PURPLE)
    b.set_xlabel('(b) 每轮节省的估算时间 (s)',fontproperties=cn,labelpad=2)
    finish(f,11)

def tails():
    data=read('tails')
    f,a=plt.subplots(figsize=(5.8,1.95))
    f.subplots_adjust(left=.138,right=.97,top=.79,bottom=.24)
    a.set(xlim=(-6100,2150),ylim=(-.55,2.55))
    a.set_yticks([2,1,0],CONFIGS,fontproperties=cn)
    a.set_xticks(np.arange(-6000,2001,1000),[f'{abs(n):,}' for n in range(-6000,2001,1000)])
    a.grid(axis='x',color=GRID,lw=.45)
    a.tick_params(axis='y',length=0,pad=5)
    for side in ['left','right','top']:
        a.spines[side].set_visible(False)
    a.axvline(0,lw=1.2,color=BLACK,zorder=4)
    for i,m in enumerate(METHODS):
        r=next(r for r in data if r['method']==m)
        for sign,kind in [(-1,'under'),(1,'over')]:
            total,large=int(r[kind+'50']),int(r[kind+'100'])
            a.barh(2-i,sign*total,height=.60,fc=COLORS[i],ec=BLACK,lw=.65)
            a.barh(2-i,sign*large,height=.60,fc=COLORS[i],ec=BLACK,lw=.65,hatch='//////')
            a.text(sign*(total+96),2-i,f'{total:,}',ha='right' if sign<0 else 'left',va='center',fontsize=8.8)
    a.text(-2740,2.69,'低估',fontproperties=cn,ha='center')
    a.text(980,2.69,'高估',fontproperties=cn,ha='center')
    a.set_xlabel('请求数 (条)',fontproperties=cn,labelpad=2)
    finish(f,12)

if __name__=='__main__':
    accuracy()
    ecdf()
    sweep()
    regular()
    matching()
    selection()
    tails()

