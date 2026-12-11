"""Have installed CADFEKO generate native CF syntax; no field solve."""
from pathlib import Path
import subprocess,platform
assert platform.node().upper()=='DESKTOP-730NDTB'
P=Path(__file__).resolve().parent
lua=r'''local app=cf.GetApplication()
local project=app:NewProject()
local function dump(t,prefix)
 for k,v in pairs(t) do
  if type(v)=='table' then dump(v,prefix..'.'..tostring(k)) else print(prefix..'.'..tostring(k),tostring(v)) end
 end
end
local box=project.Geometry:AddCuboid(cf.Point(0,0,0),0.24,0.12,0.0013)
for _,face in ipairs(box.Faces:Items()) do
 local p=face:GetProperties()
 p.IntegralEquation='CombinedField'
 face:SetProperties(p)
 dump(p,'FACE_PROPERTIES')
end
dump(project.SolutionSettings.SolverSettings:GetProperties(),'SOLVER_PROPERTIES')
project.SolutionConfigurations[1].Frequency.Start="1e9"
project.Mesher:Mesh()
app:SaveAs([[cf_native_template.cfx]])
local result=project.Launcher:RunPREFEKO()
print('PREFEKO',result.Succeeded)
'''
(P/'export_cf_native_v2.lua').write_text(lua,encoding='ascii')
with (P/'export_cf_native_v2.launch.log').open('w') as h:
    r=subprocess.run(['E:/software/Altair/2020/feko/bin/cadfeko.exe','--non-interactive','--run-script',str(P/'export_cf_native_v2.lua')],cwd=P,stdout=h,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
print('CADFEKO',r.returncode)
print((P/'export_cf_native_v2.launch.log').read_text(errors='replace')[-18000:])

pre=P/'cf_native_template.pre'
if pre.exists():print('NATIVE CF', [x for x in pre.read_text(errors='replace').splitlines() if x.startswith(('CF','PS'))])
