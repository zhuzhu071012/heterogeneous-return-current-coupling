local app=cf.GetApplication()
local project=app:NewProject()
local function dump(t,prefix)
 for k,v in pairs(t) do
  if type(v)=='table' then dump(v,prefix..'.'..tostring(k)) else print(prefix..'.'..tostring(k),tostring(v)) end
 end
end
local box=project.Geometry:AddCuboid(cf.Point(0,0,0),0.24,0.12,0.0013)
for _,face in ipairs(box.Faces:Items()) do
 local p=face:GetProperties()
 dump(p,'FACE_PROPERTIES')
end
dump(project.SolutionSettings.SolverSettings:GetProperties(),'SOLVER_PROPERTIES')
app:SaveAs([[cf_settings_template.cfx]])
