local app=pf.GetApplication()
function export_one(stem)
 app:NewProject()
 app:OpenFile(stem..'.bof')
 local out=assert(io.open(stem..'_sp.csv','w'))
 out:write('frequency_Hz,parameter,real,imag\n')
 for _,c in ipairs(app.Models[1].Configurations:Items()) do
  for _,s in ipairs(c.SParameters:Items()) do
   local d=s:GetDataSet()
   for fi=1,#d.Axes[1] do
    for k=1,#d.Axes[2] do
     local v=d[fi][k].SParameter
     out:write(string.format('%.17g,"%s",%.17g,%.17g\n',d.Axes[1]:ValueAt(fi),tostring(d.Axes[2]:ValueAt(k)),v.re,v.im))
    end
   end
  end
 end
 out:close()
end
export_one('field/PEC_isolate_M2fixedW_i0')
export_one('field/PEC_isolate_M2fixedW_i1')
export_one('field/PEC_isolate_M2fixedW_i2')
export_one('field/PEC_isolate_M2fixedW_i3')
export_one('field/PEC_isolate_M3fineW_i0')
export_one('field/PEC_isolate_M3fineW_i1')
export_one('field/PEC_isolate_M3fineW_i2')
export_one('field/PEC_isolate_M3fineW_i3')
