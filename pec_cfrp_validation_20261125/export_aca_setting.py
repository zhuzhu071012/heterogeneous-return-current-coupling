"""Ask installed CADFEKO to generate its own ACA card; no field solve."""
from pathlib import Path
import subprocess,platform,json
assert platform.node().upper()=='DESKTOP-730NDTB'
P=Path(__file__).resolve().parent
lua=r'''local app=cf.GetApplication()
local project=app:OpenFile(FEKO_HOME..[[/shared/Resources/Automation/Dipole_Example.cfx]])
project.SolutionSettings.SolverSettings.MLFMMACASettings.ModelSolutionSolveType=cf.Enums.ModelSolutionSolveTypeEnum.ACA
app:SaveAs([[aca_settings_template.cfx]])
local result=project.Launcher:RunPREFEKO()
print('PREFEKO_SUCCESS',result.Succeeded)
'''
(P/'export_aca_setting.lua').write_text(lua,encoding='ascii')
with (P/'export_aca_setting.launch.log').open('w') as log:
    r=subprocess.run(['E:/software/Altair/2020/feko/bin/cadfeko.exe','--non-interactive','--run-script',str(P/'export_aca_setting.lua')],cwd=P,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
print('CADFEKO RETURN',r.returncode)
path=P/'aca_settings_template.pre'
if path.exists():
    lines=[l for l in path.read_text(errors='replace').splitlines() if l.startswith(('FM','CG','PS'))]
    (P/'native_ACA_cards.json').write_text(json.dumps(lines,indent=2));print(json.dumps(lines))
