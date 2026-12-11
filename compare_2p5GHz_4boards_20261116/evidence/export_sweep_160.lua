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
export_one('field/CC_M1_i048')
export_one('field/CC_M1_i050')
export_one('field/CC_M1_i051')
export_one('field/CC_M1_i052')
export_one('field/CC_M1_i053')
export_one('field/CC_M1_i054')
export_one('field/CC_M1_i055')
export_one('field/CC_M1_i056')
export_one('field/CC_M1_i058')
export_one('field/CC_M1_i061')
export_one('field/CC_M1_i059')
export_one('field/CC_M1_i057')
export_one('field/CC_M1_i060')
export_one('field/CC_M1_i062')
export_one('field/CC_M1_i063')
export_one('field/CC_M1_i064')
