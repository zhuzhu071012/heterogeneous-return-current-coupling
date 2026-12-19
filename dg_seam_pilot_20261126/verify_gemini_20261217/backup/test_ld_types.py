import subprocess
from pathlib import Path

P = Path(r'F:\CodexResearch\dg_seam_pilot_20261126\campaign_1p5mm_al6061\field_1p5mm_golden_ld50')
P.mkdir(exist_ok=True)
FEKO = r'E:\software\Altair\2020\feko\bin\runfeko.exe'

for name, card in [
    ('ld_1', 'LD: 1 : 1 : : : : 50 : 0 : 0'),
    ('ld_2', 'LD: 1 : 2 : : : : 50 : 0 : 0'),
    ('ld_3', 'LD: 1 : 3 : : : : 50 : 0'),
    ('ld_4', 'LD: 1 : 4 : : : : 50 : 0'),
    ('ld_0_rss', 'LD: 1 : 0 : : : : 5000 : 0'),
    ('lz_0', 'LZ: 1 : 0 : : : : 50 : 0'),
    ('ls_0', 'LS: 1 : 0 : : : : 50 : 0 : 0'),
]:
    pre = P / f'test_{name}.pre'
    pre.write_text(f"""** test {name}
DP: P0 : : : : : 0 : 0 : 0
DP: P1 : : : : : 0.01 : 0 : 0
DP: P2 : : : : : 0.02 : 0 : 0
DP: P3 : : : : : 0.03 : 0 : 0
IP: : : : : : 0.0005 : 1 : 1
LA: 2
BL: P0 : P1
LA: 1
BL: P1 : P2
LA: 2
BL: P2 : P3
EG: 1 : 0 : 0 : : : 1e-6 : : : : : : : 0
PW: 0
{card}
A1: 0 : 1 : 0 : : : 1 : 0
FR: 1 : 0 : : : : 100e6
DA: 0 : 0 : 0 : 0 : 0
OS: 1
EN
""", encoding='ascii')
    p = subprocess.run([FEKO, f'test_{name}', '--execute-prefeko', '-np', '1', '--use-gpu', '0'],
                       cwd=P, capture_output=True, text=True)
    out = (P / f'test_{name}.out').read_text(errors='replace') if (P / f'test_{name}.out').exists() else ''
    print(f'=== {name} (rc={p.returncode}) ===')
    for line in out.splitlines():
        if any(k in line for k in ('RSS=', 'RS =', 'RP =', 'ZS =', 'Zload', 'Impedance in Ohm', 'ERROR', 'RESULTS FOR LOADS', 'Current in A')):
            print('  ', line)
