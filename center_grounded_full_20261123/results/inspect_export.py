from pathlib import Path
import subprocess
P=Path(__file__).resolve().parent
lua=r'''local app=pf.GetApplication()
app:NewProject()
app:OpenFile('probe_np1/field/AA_SP_probe.bof')
for _,n in ipairs({'FrequencyUnitEnum','NetworkParameterTypeEnum','NetworkParameterFormatEnum'}) do
 print('ENUM '..n)
 for k,v in pairs(pf.Enums[n]) do print(k,v) end
end
for _,c in ipairs(app.Models[1].Configurations:Items()) do
 for _,s in ipairs(c.SParameters:Items()) do
  print('SP',s.Label)
  local d=s:GetDataSet()
  print(tostring(d))
  local ok,err=pcall(function() s:ExportData('probe_np1/exported',0,0,0,50,1) end)
  print('EXPORT',ok,err)
 end
end
'''
(P/'inspect.lua').write_text(lua)
with (P/'inspect.log').open('w') as h:r=subprocess.run(['E:/software/Altair/2020/feko/bin/postfeko.exe','--non-interactive','--run-script',str(P/'inspect.lua')],cwd=P,stdout=h,stderr=subprocess.STDOUT)
print((P/'inspect.log').read_text(errors='replace'),flush=True)
