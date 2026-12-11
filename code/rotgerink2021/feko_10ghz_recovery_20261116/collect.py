"""Archive completed solver controls; failed residuals never become port values."""
from pathlib import Path
import csv,json,hashlib,re,shutil,zipfile
P=Path(__file__).resolve().parent
OLD=Path('F:/CodexResearch/rotgerink_paper_10ghz_20261115')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def wr(p,v):p.write_text(json.dumps(v,indent=2),encoding='utf-8')
records=[];rows=[]
for mode in ('double','box035','gmres','gmres_box035','box035_default','box035_original_tol'):
 j=json.loads((P/(mode+'_done.json')).read_text());stem=P/'field'/j['name']
 log=Path(str(stem)+'.launch.log').read_text(errors='replace')
 out=Path(str(stem)+'.out').read_text(errors='replace') if Path(str(stem)+'.out').exists() else ''
 it=[{'iteration':int(a),'residual':float(c)} for a,b,c in re.findall(r'^\s*(\d+) of (\d+)\s+([\d.E+\-]+)',log,re.M)]
 j['residual_history']=it;j['last_residual']=it[-1]['residual'] if it else None
 pre=Path(str(stem)+'.pre').read_text()
 original=(OLD/'field/pilot_tds_10000000000.pre').read_text()
 eg=next(l for l in pre.splitlines() if l.startswith('EG:'))
 old_eg=next(l for l in original.splitlines() if l.startswith('EG:'))
 j['geometry_tolerance_unchanged_verified']=eg.rsplit(':',1)[0]==old_eg.rsplit(':',1)[0]
 j['interpretation']='setup error before iteration; excluded' if not j['geometry_tolerance_unchanged_verified'] else 'physical input retained'
 if (P/(mode+'_stop_request.json')).exists():j['stop_audit']=json.loads((P/(mode+'_stop_request.json')).read_text())
 if (P/(mode+'_extension.json')).exists():j['budget_extension']=json.loads((P/(mode+'_extension.json')).read_text())
 j['solver_equation_target_met']=bool(j['geometry_tolerance_unchanged_verified'] and j['finished'] and j['returncode']==0 and it and it[-1]['residual']<=j['residual_requested'])
 j['strict_1e6_target_met']=bool(j['solver_equation_target_met'] and it[-1]['residual']<=1e-6)
 j['native_peak_memory'] = re.findall(r'peak memory usage of ([\d.]+) (\w+) so far',out)
 records.append(j)
 if not j['solver_equation_target_met']:continue
 raw=sorted(csv.DictReader(Path(str(stem)+'_loads.csv').open()),key=lambda r:int(re.search(r'(\d+)$',r['label']).group(1)))
 assert len(raw)==4 and all(float(r['frequency_Hz'])==1e10 for r in raw)
 ii=[complex(float(r['current_real_A']),float(r['current_imag_A'])) for r in raw]
 vv=[complex(float(r['voltage_real_V']),float(r['voltage_imag_V'])) for r in raw]
 assert all(abs(v-100*i)<1e-12 for v,i in zip(vv,ii))
 drive=1-vv[0];r={'case':mode,'f_Hz':1e10,'seconds':j['seconds'],'last_residual':j['last_residual'],'residual_requested':j['residual_requested'],'strict_1e6_target_met':j['strict_1e6_target_met']}
 for k,z in [('NEXT',-vv[2]/drive),('FEXT',-vv[3]/drive),('drive_V',drive),('Zin_ohm',drive/ii[0])]+[(f'I{k+1}_A',v) for k,v in enumerate(ii)]:
  r[k+'_real']=z.real;r[k+'_imag']=z.imag
 rows.append(r)
wr(P/'summary.json',{'cases':records,'completed_at_requested_tolerance':len(rows),'strict_1e6_completed':sum(r['strict_1e6_target_met'] for r in records),'field_spatial_convergence_tested':False})
if rows:
 with (P/'responses.csv').open('w',newline='') as h:
  w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
shutil.copytree(OLD/'mtl',P/'mtl',dirs_exist_ok=True)
files=[p for p in P.rglob('*') if p.is_file() and p.suffix in {'.json','.csv','.py','.ps1','.lua','.log','.pre','.cfm','.fek','.bof','.out','.npz','.str'}
 and p.name not in {'evidence_manifest.json','collection.log'} and '__pycache__' not in p.parts]
wr(P/'evidence_manifest.json',{p.relative_to(P).as_posix():sha(p) for p in files})
with zipfile.ZipFile(P/'evidence.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in files+[P/'evidence_manifest.json']:z.write(p,p.relative_to(P).as_posix())
print(json.dumps({'files':len(files),'successful':len(rows),'archive_bytes':(P/'evidence.zip').stat().st_size,'archive_sha256':sha(P/'evidence.zip')}),flush=True)
