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
export_one('field/B3r165_N64_710000000')
export_one('field/B3r165_N64_700000000')
export_one('field/B3r165_N64_780000000')
export_one('field/B3r165_N64_770000000')
export_one('field/B3r165_N64_720000000')
export_one('field/B3r165_N64_760000000')
export_one('field/B3r165_N64_730000000')
export_one('field/B3r165_N64_740000000')
export_one('field/B3r165_N64_790000000')
export_one('field/B3r165_N64_810000000')
export_one('field/B3r165_N64_750000000')
export_one('field/B3r165_N64_830000000')
export_one('field/B3r165_N64_800000000')
export_one('field/B3r165_N64_840000000')
export_one('field/B3r165_N64_500000000')
export_one('field/B3r165_N64_820000000')
export_one('field/B3r165_N64_1500000000')
export_one('field/B3r165_N64_1000000000')
export_one('field/B3r165_N64_250000000')
export_one('field/B3r165_N64_850000000')
export_one('field/B3r165_N64_2000000000')
export_one('field/B3r165_N64_2500000000')
