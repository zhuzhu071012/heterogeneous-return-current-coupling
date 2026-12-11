"""Additional 10 MHz fine-mesh field solves requesting plate currents."""
from pathlib import Path
import json
import platform
import campaign as c

assert platform.node().upper() == 'DESKTOP-730NDTB'
c.ROOT = Path(__file__).resolve().parent / 'currents'
c.FIELD = c.ROOT / 'field'
c.ROOT.mkdir(exist_ok=False)
c.FIELD.mkdir()
original_input = c.input_text

def with_surface_currents(job):
    return original_input(job).replace('OS: 3\n', 'OS: 1\n')

c.input_text = with_surface_currents
results = []
for kind in ('AA', 'CC', 'AC'):
    job = dict(name=f'{kind}_M1_10000000_currents', kind=kind, level='M1', f_Hz=1e7)
    results.append(c.run_one(job))
    c.save(c.ROOT / 'status.json', results)
c.export(results, 'currents')
c.save(c.ROOT / 'results.json', results)
print('CURRENTS COMPLETE', len(results), flush=True)
