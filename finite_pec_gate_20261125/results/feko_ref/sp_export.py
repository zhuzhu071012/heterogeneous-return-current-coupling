from pathlib import Path
import subprocess
P=Path(__file__).resolve().parent
HEADER=r'''local app=pf.GetApplication()
function export_one(stem)
 app:NewProject()
 app:OpenFile(stem..'.bof')
 local out=assert(io.open(stem..'_sp.csv','w'))
 out:write('frequency_Hz,parameter,real,imag\n')
 for _,c in ipairs(app.Models[1].Configurations:Items()) do
  for _,s in ipairs(c.SParameters:Items()) do
   local d=s:GetDataSet()
   for fi=1,#d.Axes[1] do
    for k=1,#d.Axes[2] do
     local v=d[fi][k].SParameter
     out:write(string.format('%.17g,"%s",%.17g,%.17g\n',d.Axes[1]:ValueAt(fi),tostring(d.Axes[2]:ValueAt(k)),v.re,v.im))
    end
   end
  end
 end
 out:close()
end
'''
def export(stems,tag):
    script=P/(tag+'.lua');script.write_text(HEADER+''.join(f"export_one('{s}')\n" for s in stems),encoding='ascii')
    with (P/(tag+'.export.log')).open('w') as h:
        subprocess.run(['E:/software/Altair/2020/feko/bin/postfeko.exe','--non-interactive','--run-script',str(script)],cwd=P,stdout=h,stderr=subprocess.STDOUT,check=True)
if __name__=='__main__':export(['probe_np1/field/AA_SP_probe'],'probe_export')
