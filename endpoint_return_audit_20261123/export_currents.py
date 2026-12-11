"""Export completed native datasets at full precision, retaining mesh indices."""
from pathlib import Path
import json,subprocess
P=Path(__file__).resolve().parent
jobs=json.loads((P/'field_results.json').read_text());assert len(jobs)==9
HEADER=r'''local app=pf.GetApplication()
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
'''
script=P/'export_full_currents.lua';script.write_text(HEADER+''.join(f"export_one('field/{j['name']}')\n" for j in jobs),encoding='ascii')
with (P/'export_full_currents.log').open('w') as h:
    subprocess.run(['E:/software/Altair/2020/feko/bin/postfeko.exe','--non-interactive','--run-script',str(script)],cwd=P,stdout=h,stderr=subprocess.STDOUT,check=True)
for j in jobs:
    for what in ('wire','surface'):assert (P/'field'/(j['name']+f'_{what}_full.csv')).stat().st_size>1000
print('FULL CURRENT EXPORT COMPLETE',flush=True)
