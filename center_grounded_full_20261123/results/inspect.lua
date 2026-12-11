local app=pf.GetApplication()
app:NewProject()
app:OpenFile('probe_np1/field/AA_SP_probe.bof')
for _,n in ipairs({'FrequencyUnitEnum','NetworkParameterTypeEnum','NetworkParameterFormatEnum'}) do
 print('ENUM '..n)
 for k,v in pairs(pf.Enums[n]) do print(k,v) end
end
for _,c in ipairs(app.Models[1].Configurations:Items()) do
 for _,s in ipairs(c.SParameters:Items()) do
  print('SP',s.Label)
  local d=s:GetDataSet()
  print(tostring(d))
  local ok,err=pcall(function() s:ExportData('probe_np1/exported',0,0,0,50,1) end)
  print('EXPORT',ok,err)
 end
end
