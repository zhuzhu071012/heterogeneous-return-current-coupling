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
export_one('field/PEC_B2_i025')
export_one('field/PEC_B2_i028')
export_one('field/PEC_B2_i029')
export_one('field/PEC_B2_i031')
export_one('field/PEC_B2_i032')
export_one('field/PEC_B2_i033')
export_one('field/PEC_B2_i034')
export_one('field/PEC_B2_i035')
export_one('field/PEC_B2_i036')
export_one('field/PEC_B2_i037')
export_one('field/PEC_B2_i038')
export_one('field/PEC_B2_i039')
export_one('field/PEC_B2_i040')
export_one('field/PEC_B2_i041')
export_one('field/PEC_B2_i042')
export_one('field/PEC_B2_i043')
export_one('field/PEC_B2_i044')
export_one('field/PEC_B2_i045')
export_one('field/PEC_B2_i046')
export_one('field/PEC_B2_i047')
export_one('field/PEC_B2_i048')
export_one('field/PEC_B2_i049')
export_one('field/PEC_B2_i050')
export_one('field/PEC_B2_i051')
