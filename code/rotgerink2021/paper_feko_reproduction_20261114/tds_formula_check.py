"""Server-only check of the documented SK single-layer approximation; does not change any FEKO/MTL input."""
from pathlib import Path
import os,cmath,math,json
assert os.environ.get('COMPUTERNAME')=='DESKTOP-730NDTB'
P=Path(__file__).parent
eps0=8.8541878128e-12;mu0=4*math.pi*1e-7;er=2.5;sigma=16500.;d=.0013
fs=json.loads((P/'curve/frequencies.json').read_text());rows=[]
for f in fs:
    w=2*math.pi*f;ee=er*eps0;eps=ee-1j*sigma/w;beta=w*cmath.sqrt(eps*mu0)
    zs=beta/(2j*w*(eps-ee)*cmath.sin(beta*d/2))
    rows.append(dict(f_Hz=f,Zs_real_ohm=zs.real,Zs_imag_ohm=zs.imag,thickness_over_skin_depth=d*math.sqrt(w*mu0*sigma/2)))
result=dict(source='Altair SK isotropic thin dielectric sheet documentation, single-layer expression',
 url='https://2025.help.altair.com/2025/feko/topics/feko/user_guide/appendix/editfeko_cards/control/card_sk_isotropic_feko_r.htm',
 assumptions=dict(er=er,sigma_S_m=sigma,thickness_m=d,mu_r=1,ambient_er=er),
 note='Documented approximation diagnostic only. No data or parameter fitting and no modification to FEKO or MTL. Verify against native OUT losses.',rows=rows)
assert not (P/'tds_formula_check.json').exists()
(P/'tds_formula_check.json').write_text(json.dumps(result,indent=2))
print(json.dumps([r for r in rows if r['Zs_real_ohm']<0]),flush=True)
