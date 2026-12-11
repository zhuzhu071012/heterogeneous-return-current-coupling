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
export_one('field/AA_M1_i004')
export_one('field/AA_M1_i001')
export_one('field/AA_M1_i002')
export_one('field/AA_M1_i006')
export_one('field/AA_M1_i003')
export_one('field/AA_M1_i009')
export_one('field/AA_M1_i007')
export_one('field/AA_M1_i005')
export_one('field/AA_M1_i011')
export_one('field/AA_M1_i008')
export_one('field/AA_M1_i014')
export_one('field/AA_M1_i012')
export_one('field/AA_M1_i013')
export_one('field/AA_M1_i010')
export_one('field/AA_M1_i015')
export_one('field/AA_M1_i016')
