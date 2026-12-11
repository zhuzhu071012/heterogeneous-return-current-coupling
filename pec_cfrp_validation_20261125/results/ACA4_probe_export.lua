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
export_one('field/ACA4_PEC_i000')
export_one('field/ACA4_PEC_i013')
export_one('field/ACA4_PEC_i026')
export_one('field/ACA4_PEC_i027')
export_one('field/ACA4_PEC_i030')
export_one('field/ACA4_PEC_i041')
export_one('field/ACA4_PEC_i054')
export_one('field/ACA4_PEC_i058')
export_one('field/ACA4_PEC_i069')
export_one('field/ACA4_PEC_i082')
export_one('field/ACA4_PEC_i086')
export_one('field/ACA4_PEC_i099')
export_one('field/ACA4_CC_i000')
export_one('field/ACA4_CC_i013')
export_one('field/ACA4_CC_i026')
export_one('field/ACA4_CC_i027')
export_one('field/ACA4_CC_i030')
export_one('field/ACA4_CC_i041')
export_one('field/ACA4_CC_i054')
export_one('field/ACA4_CC_i058')
export_one('field/ACA4_CC_i069')
export_one('field/ACA4_CC_i082')
export_one('field/ACA4_CC_i086')
export_one('field/ACA4_CC_i099')
