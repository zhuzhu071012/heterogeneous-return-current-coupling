local app=pf.GetApplication()
function export_one(stem)
 app:NewProject()
 app:OpenFile(stem..'.bof')
 local out=assert(io.open(stem..'_loads.csv','w'))
 out:write('label,frequency_Hz,voltage_real_V,voltage_imag_V,current_real_A,current_imag_A\n')
 for _,config in ipairs(app.Models[1].Configurations:Items()) do
  for _,load in ipairs(config.Loads:Items()) do
   local d=load:GetDataSet()
   for k=1,#d.Axes['Frequency'] do
    local v=d[k].Voltage
    local i=d[k].Current
    out:write(string.format('%s,%.17g,%.17g,%.17g,%.17g,%.17g\n',load.Label,d.Axes['Frequency']:ValueAt(k),v.re,v.im,i.re,i.im))
   end
  end
  for n,current in ipairs(config.SurfaceCurrents:Items()) do
   current:ExportData(stem..'_surface'..n,pf.Enums.CurrentsExportTypeEnum.Both,2)
  end
 end
 out:close()
end
export_one('field/AC_M1_i081')
export_one('field/AC_M1_i079')
export_one('field/AC_M1_i082')
export_one('field/AC_M1_i083')
export_one('field/AC_M1_i084')
export_one('field/AC_M1_i086')
export_one('field/AC_M1_i085')
export_one('field/AC_M1_i087')
export_one('field/AC_M1_i088')
export_one('field/AC_M1_i089')
export_one('field/AC_M1_i095')
export_one('field/AC_M1_i092')
export_one('field/AC_M1_i091')
export_one('field/AC_M1_i093')
export_one('field/AC_M1_i090')
export_one('field/AC_M1_i094')
