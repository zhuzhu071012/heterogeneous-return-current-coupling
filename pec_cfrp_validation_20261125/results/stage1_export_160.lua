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
export_one('field/PEC_n108_g9_i069')
export_one('field/PEC_n108_g9_i070')
export_one('field/PEC_n108_g9_i071')
export_one('field/PEC_n108_g9_i072')
export_one('field/PEC_n108_g9_i073')
export_one('field/PEC_n108_g9_i074')
export_one('field/PEC_n108_g9_i075')
export_one('field/PEC_n108_g9_i076')
export_one('field/PEC_n108_g9_i077')
export_one('field/PEC_n108_g9_i078')
export_one('field/PEC_n108_g9_i079')
export_one('field/PEC_n108_g9_i080')
export_one('field/PEC_n108_g9_i081')
export_one('field/PEC_n108_g9_i082')
export_one('field/PEC_n108_g9_i083')
export_one('field/PEC_n108_g9_i084')
export_one('field/PEC_n108_g9_i085')
export_one('field/PEC_n108_g9_i086')
export_one('field/PEC_n108_g9_i087')
export_one('field/PEC_n108_g9_i088')
export_one('field/PEC_n108_g9_i089')
export_one('field/PEC_n108_g9_i090')
export_one('field/PEC_n108_g9_i091')
export_one('field/PEC_n108_g9_i092')
export_one('field/PEC_n108_g9_i093')
export_one('field/PEC_n108_g9_i094')
export_one('field/PEC_n108_g9_i095')
export_one('field/PEC_n108_g9_i096')
export_one('field/PEC_n108_g9_i097')
export_one('field/PEC_n108_g9_i098')
export_one('field/PEC_n108_g9_i099')
