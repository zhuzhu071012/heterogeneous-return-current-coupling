from pathlib import Path
import shutil,json
C=Path('../campaign_1p5mm_al6061')
n='run_same_length_benchmark.py'
s=(Path('backup')/n).read_text(encoding='utf-8')
s=s.replace('block_diag_Ly=False):','block_diag_Ly=False, outer_subdivisions=1):').replace('        pts = [0.0]','''        if int(outer_subdivisions) != outer_subdivisions or outer_subdivisions < 1:
            raise ValueError("outer_subdivisions must be a positive integer")
        pts = [0.0]''').replace('pts.append(x_wL)','pts.extend(np.linspace(x_wL, win_L, int(outer_subdivisions)+1)[:-1])').replace('pts.append(x_wR)','pts.extend(np.linspace(win_R, x_wR, int(outer_subdivisions)+1)[1:])')
s=s.replace('static_Ly_blk_MB=round(tc48_blk.Ly_mb / tc48_blk.n_nodes, 2),','static_Ly_blk_MB=round(tc48_blk.Ly_mb, 2),\n                             packed_estimate_MiB=round(tc48_blk.Ly_mb / tc48_blk.n_nodes, 2),')
s=s.replace('out = dict(host=platform.node(),','out = dict(matrix_storage_unit="MiB", host=platform.node(),')
compile(s,n,'exec')
(C/n).write_text(s,encoding='utf8')
n='peec_same_length_benchmark.json'
if not (Path('backup')/n).exists():shutil.copy2(C/n,Path('backup')/n)
j=json.loads((Path('backup')/n).read_text())
j['matrix_storage_unit']='MiB'
a=j['base_024_ng48']
b=a['tc48_block_diag']
b['packed_estimate_MiB']=b['static_Ly_blk_MB']
b['static_Ly_blk_MB']=a['tc48']['static_Ly_MB']
(C/n).write_text(json.dumps(j,indent=2))
