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
export_one('field/PEC_B2_i052')
export_one('field/PEC_B2_i053')
export_one('field/PEC_B2_i055')
export_one('field/PEC_B2_i056')
export_one('field/PEC_B2_i057')
export_one('field/PEC_B2_i059')
export_one('field/PEC_B2_i060')
export_one('field/PEC_B2_i061')
export_one('field/PEC_B2_i062')
export_one('field/PEC_B2_i063')
export_one('field/PEC_B2_i064')
export_one('field/PEC_B2_i065')
export_one('field/PEC_B2_i066')
export_one('field/PEC_B2_i067')
export_one('field/PEC_B2_i068')
export_one('field/PEC_B2_i069')
export_one('field/PEC_B2_i070')
export_one('field/PEC_B2_i071')
export_one('field/PEC_B2_i072')
export_one('field/PEC_B2_i073')
export_one('field/PEC_B2_i074')
export_one('field/PEC_B2_i075')
export_one('field/PEC_B2_i076')
export_one('field/PEC_B2_i077')
