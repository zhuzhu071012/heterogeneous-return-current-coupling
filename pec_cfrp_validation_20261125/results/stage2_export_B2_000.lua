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
export_one('field/PEC_B2_i001')
export_one('field/PEC_B2_i002')
export_one('field/PEC_B2_i003')
export_one('field/PEC_B2_i004')
export_one('field/PEC_B2_i005')
export_one('field/PEC_B2_i006')
export_one('field/PEC_B2_i007')
export_one('field/PEC_B2_i008')
export_one('field/PEC_B2_i009')
export_one('field/PEC_B2_i010')
export_one('field/PEC_B2_i011')
export_one('field/PEC_B2_i012')
export_one('field/PEC_B2_i013')
export_one('field/PEC_B2_i014')
export_one('field/PEC_B2_i015')
export_one('field/PEC_B2_i016')
export_one('field/PEC_B2_i017')
export_one('field/PEC_B2_i018')
export_one('field/PEC_B2_i019')
export_one('field/PEC_B2_i020')
export_one('field/PEC_B2_i021')
export_one('field/PEC_B2_i022')
export_one('field/PEC_B2_i023')
export_one('field/PEC_B2_i024')
