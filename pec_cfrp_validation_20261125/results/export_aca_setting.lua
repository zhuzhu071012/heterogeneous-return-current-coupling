local app=cf.GetApplication()
local project=app:OpenFile(FEKO_HOME..[[/shared/Resources/Automation/Dipole_Example.cfx]])
project.SolutionSettings.SolverSettings.MLFMMACASettings.ModelSolutionSolveType=cf.Enums.ModelSolutionSolveTypeEnum.ACA
app:SaveAs([[aca_settings_template.cfx]])
local result=project.Launcher:RunPREFEKO()
print('PREFEKO_SUCCESS',result.Succeeded)
