"""Plot a captured progress snapshot, explicitly not a completed field result."""
from pathlib import Path
import re,json,hashlib
from datetime import datetime
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent;S=P/'progress_snapshot';O=P/'figures';O.mkdir(exist_ok=True)
old=P.parent/'paper_10ghz_20261115/evidence/field/pilot_tds_10000000000.launch.log'
paths=[old,S/'tds_10GHz_box035.launch.log',S/'tds_10GHz_box035_original_tol.launch.log']
labels=['旧10 GHz计算：默认分组，900 s停止','当前严格档：扩大分组，仍在运行','默认容差输出档：已完成（非严格验收）']
colors=['.5','#0072B2','#D55E00'];manifest={}
plt.rcParams.update({'font.family':'Microsoft YaHei','mathtext.fontset':'stix','axes.unicode_minus':False,'font.size':12,'pdf.fonttype':42})
fig,ax=plt.subplots(figsize=(9.6,5.5))
for p,label,color in zip(paths,labels,colors):
 data=p.read_bytes();rr=[(int(a),float(c)) for a,b,c in re.findall(r'^\s*(\d+) of (\d+)\s+([\d.E+\-]+)',data.decode(errors='replace'),re.M)]
 manifest[str(p)]={'sha256':hashlib.sha256(data).hexdigest(),'last':rr[-1] if rr else None}
 if rr:
  ax.semilogy([x for x,y in rr],[y for x,y in rr],'.-',ms=4,lw=1.5,color=color,label=label)
  ax.annotate(f'{rr[-1][1]:.2e}',rr[-1],xytext=(8,6),textcoords='offset points',color=color,fontsize=10)
ax.axhline(.003,color='.5',ls='--',lw=1,label='原始默认容差 0.003')
ax.axhline(1e-6,color='black',ls=':',lw=1.2,label='本轮严格目标 1e−6')
ax.set_ylim(4e-7,4);ax.set_xlim(left=0,right=max(v['last'][0] for v in manifest.values() if v['last'])+17)
ax.set_xlabel('BiCGSTAB 迭代次数');ax.set_ylabel('归一化方程残差');ax.grid(alpha=.2)
ax.set_title('10 GHz 有限 CFRP 板：实际收敛进程快照')
ax.legend(loc='upper right',fontsize=10)
fig.subplots_adjust(bottom=.23)
fig.text(.5,.035,'几何、材料及网格保持不变；默认容差档已完成，严格档仍在运行。\n这是求解残差图，不是NEXT/FEXT结果图，也不是空间网格收敛证明。',ha='center',fontsize=10,color='.35')
for ext in ['png','pdf','svg']:fig.savefig(O/('solver_progress_snapshot.'+ext),dpi=180,bbox_inches='tight')
(S/'manifest.json').write_text(json.dumps({'captured_local_time':datetime.now().isoformat(),'files':manifest},indent=2),encoding='utf-8')
print(json.dumps(manifest,indent=2))
