from pathlib import Path
import subprocess
P=Path(__file__).resolve().parent
old='F:/CodexResearch/heterogeneous_center_grounded_20261123/regular_mesh/field/AA_CM_M2_1MHz.bof'
new=P/'field/AA_CM_i030_g3.bof'
target=str(new) if new.exists() else old
lua=r'''local app=pf.GetApplication()
app:NewProject()
app:OpenFile(TARGET)
for _,config in ipairs(app.Models[1].Configurations:Items()) do
 for _,list in ipairs({config.WireCurrents,config.SurfaceCurrents}) do
  for _,obj in ipairs(list:Items()) do
   print('RESULT',obj.Label,obj.DataSetAvailable)
   local ok,d=pcall(function() return obj:GetDataSet() end)
   print('DATA',ok,tostring(d))
   if ok then
    print('AXIS_COUNT',#d.Axes)
    if #d.Axes>=2 then
     print('AXIS2',#d.Axes[2],tostring(d.Axes[2]:ValueAt(1)))
     local ok2,err=pcall(function()
      local v=d[1][1]
      for _,n in ipairs({'Current','Charge','ElectricX','ElectricY','ElectricZ'}) do
       local yes,value=pcall(function() return v[n] end)
       if yes then print('QUANTITY',n,tostring(value)) end
      end
     end)
     print('FIRST',ok2,err)
    end
   end
  end
 end
end
'''.replace('TARGET',"'"+target.replace('\\','/')+"'")
(P/'inspect_completed.lua').write_text(lua)
with (P/'inspect_completed.log').open('w') as h:r=subprocess.run(['E:/software/Altair/2020/feko/bin/postfeko.exe','--non-interactive','--run-script',str(P/'inspect_completed.lua')],cwd=P,stdout=h,stderr=subprocess.STDOUT)
print((P/'inspect_completed.log').read_text(errors='replace'),flush=True)

