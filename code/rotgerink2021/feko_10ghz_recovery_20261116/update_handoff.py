"""Prepend evidence-backed closure notes; preserve all existing project history."""
from pathlib import Path
import json,csv
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
s=json.loads((P/'evidence/summary.json').read_text());a=json.loads((P/'archive_verification.json').read_text())
closure=json.loads((P/'evidence/closure.json').read_text());assert not closure['owned_active_processes']
t=next(r for r in s['cases'] if r['name']=='tds_10GHz_box035')
rr=list(csv.DictReader((P/'comparison_10GHz.csv').open(encoding='utf-8-sig'))) if (P/'comparison_10GHz.csv').exists() else []
vals={r['response']:float(r['dB']) for r in rr if r['method']=='FEKO_box035_original_tol'}
outcome=f"默认容差0.003档在3329.82s、63次迭代后完成，末残差0.00296194644；10GHz NEXT/FEXT={vals['NEXT']:.6f}/{vals['FEXT']:.6f} dB，仅为初步端口结果。" if vals else '本轮未取得默认容差档端口结果。'
strict=f"严格1e-6档用时{t['seconds']:.2f}s，末残差{t['last_residual']:.8g}，"+('代数目标达到，仍非空间收敛。' if t['strict_1e6_target_met'] else '未达到严格目标；保留失败，不导出中间迭代为最终响应。')
common=(outcome+strict+'旧900s失败是时限停止，非已证实内存耗尽。扩大MLFMM分组0.23λ→0.35λ改善残差，单改双精度/两档RGMRES未解决；物理参数、网格及MTL未拟合。一次EG几何容差输入错误在迭代前退出，已单独保存排除。'+f"{a['verified_files']}项原生证据哈希通过，所有本轮进程已结束，不自动续跑或扩大频扫。没有空间网格/薄层高频物理验收，不能据此判定MTL失效。")
marker='**2026-11-16：10 GHz有限CFRP板求解恢复已结束。**'
for path in [ROOT/'PROJECT_STATUS.md',ROOT/'HANDOFF.md',ROOT/'AGENTS.md',P.parent/'STATUS.md']:
 text=path.read_text(encoding='utf-8-sig');assert marker not in text,path
 link='nonideal_ground_rotgerink2021/feko_10ghz_recovery_20261116/REPORT.md' if path.parent==ROOT else 'feko_10ghz_recovery_20261116/REPORT.md'
 first,rest=text.split('\n',1)
 path.write_text(first+'\n\n'+marker+' '+common+f' [报告及曲线]({link})。\n'+rest,encoding='utf-8')
(P/'STATUS.md').write_text('# 2026-11-16 10 GHz recovery — CLOSED\n\n'+common+'\n\nServer: `F:/CodexResearch/rotgerink_feko_10ghz_recovery_20261116`。最终原生证据见`evidence/`，图表见`figures/`，逐文件校验见`archive_verification.json`。`progress_snapshot/`及其预览图是运行中快照，最终结论以REPORT为准。\n\n本轮不自动重提，不恢复旧HFSS或E2E，不修改GI/DG/材料追求吻合。\n',encoding='utf-8')
print(common)
