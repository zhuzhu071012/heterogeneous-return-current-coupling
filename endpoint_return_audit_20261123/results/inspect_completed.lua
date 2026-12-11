local app=pf.GetApplication()
app:NewProject()
app:OpenFile('F:/CodexResearch/heterogeneous_endpoint_return_audit_20261123/field/AA_CM_i030_g3.bof')
for _,config in ipairs(app.Models[1].Configurations:Items()) do
 for _,list in ipairs({config.WireCurrents,config.SurfaceCurrents}) do
  for _,obj in ipairs(list:Items()) do
   print('RESULT',obj.Label,obj.DataSetAvailable)
   local ok,d=pcall(function() return obj:GetDataSet() end)
   print('DATA',ok,tostring(d))
   if ok then
    print('AXIS_COUNT',#d.Axes)
    if #d.Axes>=2 then
     print('AXIS2',#d.Axes[2],tostring(d.Axes[2]:ValueAt(1)))
     local ok2,err=pcall(function()
      local v=d[1][1]
      for _,n in ipairs({'Current','Charge','ElectricX','ElectricY','ElectricZ'}) do
       local yes,value=pcall(function() return v[n] end)
       if yes then print('QUANTITY',n,tostring(value)) end
      end
     end)
     print('FIRST',ok2,err)
    end
   end
  end
 end
end
