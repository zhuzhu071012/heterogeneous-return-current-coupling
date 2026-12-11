local app=pf.GetApplication()
function export_one(stem)
 app:NewProject()
 app:OpenFile(stem..'.bof')
 for _,config in ipairs(app.Models[1].Configurations:Items()) do
  for _,obj in ipairs(config.WireCurrents:Items()) do
   assert(obj.DataSetAvailable)
   local d=obj:GetDataSet()
   local out=assert(io.open(stem..'_wire_full.csv','w'))
   out:write('frequency_Hz,mesh_index,local_vertex,current_real_A,current_imag_A,charge_real_C_m,charge_imag_C_m\n')
   local count={}
   for k=1,#d.Axes[2] do
    local mesh=d.Axes[2]:ValueAt(k);count[mesh]=(count[mesh] or 0)+1
    local v=d[1][k]
    out:write(string.format('%.17g,%d,%d,%.17g,%.17g,%.17g,%.17g\n',d.Axes[1]:ValueAt(1),mesh,count[mesh],v.Current.re,v.Current.im,v.Charge.re,v.Charge.im))
   end
   out:close()
  end
  for _,obj in ipairs(config.SurfaceCurrents:Items()) do
   assert(obj.DataSetAvailable)
   local d=obj:GetDataSet()
   local out=assert(io.open(stem..'_surface_full.csv','w'))
   out:write('frequency_Hz,mesh_index,local_vertex,Jx_real_A_m,Jx_imag_A_m,Jy_real_A_m,Jy_imag_A_m,Jz_real_A_m,Jz_imag_A_m,charge_real_C_m2,charge_imag_C_m2\n')
   local count={}
   for k=1,#d.Axes[2] do
    local mesh=d.Axes[2]:ValueAt(k);count[mesh]=(count[mesh] or 0)+1
    local v=d[1][k]
    out:write(string.format('%.17g,%d,%d,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g\n',d.Axes[1]:ValueAt(1),mesh,count[mesh],v.ElectricX.re,v.ElectricX.im,v.ElectricY.re,v.ElectricY.im,v.ElectricZ.re,v.ElectricZ.im,v.Charge.re,v.Charge.im))
   end
   out:close()
  end
 end
end
export_one('field/AA_CM_i030_g3')
export_one('field/AA_CM_i026_g3')
export_one('field/AA_CM_i054_g3')
export_one('field/AA_CM_i027_g3')
export_one('field/AA_CM_i082_g3')
export_one('field/AA_CM_i082_g6')
export_one('field/AA_CM_i026_g6')
export_one('field/AA_CM_i000_g3')
export_one('field/AA_CM_i099_g3')
