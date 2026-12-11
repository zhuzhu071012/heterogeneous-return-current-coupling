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
export_one('field/B3r165_N64_783000000')
export_one('field/B3r165_N64_782000000')
export_one('field/B3r165_N64_787000000')
export_one('field/B3r165_N64_788000000')
export_one('field/B3r165_N64_785000000')
export_one('field/B3r165_N64_786000000')
export_one('field/B3r165_N64_784000000')
export_one('field/B3r165_N64_793000000')
export_one('field/B3r165_N64_792000000')
export_one('field/B3r165_N64_789000000')
export_one('field/B3r165_N64_795000000')
export_one('field/B3r165_N64_797000000')
export_one('field/B3r165_N64_796000000')
export_one('field/B3r165_N64_794000000')
export_one('field/B3r165_N64_798000000')
export_one('field/B3r165_N64_791000000')
