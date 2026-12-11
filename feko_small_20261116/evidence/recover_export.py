"""Retry result export with the installed API's minimum sample count."""
from pathlib import Path
import json
import platform
import campaign as c

assert platform.node().upper() == 'DESKTOP-730NDTB'
c.ROOT = Path(__file__).resolve().parent / 'currents'
c.FIELD = c.ROOT / 'field'
c.LUA_HEADER = c.LUA_HEADER.replace('CurrentsExportTypeEnum.Both,1)', 'CurrentsExportTypeEnum.Both,2)')
results = json.loads((c.ROOT/'status.json').read_text())
assert len(results) == 3 and all(row['finished'] and row['returncode']==0 for row in results)
c.export(results, 'currents_retry')
c.save(c.ROOT/'results.json', results)
print('EXPORT RECOVERED',len(results),flush=True)
