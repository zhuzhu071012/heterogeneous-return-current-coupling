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
export_one('field/CA_M1_i015')
export_one('field/CA_M1_i014')
export_one('field/CA_M1_i016')
export_one('field/CA_M1_i017')
export_one('field/CA_M1_i018')
export_one('field/CA_M1_i020')
export_one('field/CA_M1_i019')
export_one('field/CA_M1_i021')
export_one('field/CA_M1_i022')
export_one('field/CA_M1_i023')
export_one('field/CA_M1_i024')
export_one('field/CA_M1_i025')
export_one('field/CA_M1_i027')
export_one('field/CA_M1_i028')
export_one('field/CA_M1_i026')
export_one('field/CA_M1_i029')
