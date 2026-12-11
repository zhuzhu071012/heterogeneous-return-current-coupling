"""Preserved v2: import direct triangles through native CFM, as CADFEKO does."""
from pathlib import Path
import gzip,json,os,shutil
import campaign as c

def main():
    assert os.environ.get('COMPUTERNAME')=='DESKTOP-730NDTB'
    original=c.P;c.P=original/'attempt2';c.P.mkdir(exist_ok=False)
    for name in ('campaign.py','retry_imported_mesh.py','PROTOCOL.md'):
        shutil.copyfile(original/name,c.P/name)
    old_pre=c.pre
    def imported_pre(f,kind,level,mesh):
        s=old_pre(f,kind,level,mesh)
        if kind=='free':return s
        first=s.index('LA: 500\nME: 0 : 0');last=s.index('FP: 0 : 2',first)
        block='VV:2\n'+s[first:last]
        # CFM import mode accepts DR direct mesh records; ordinary .pre geometry mode does not.
        path=c.P/'field'/f'ground_{level}.cfm'
        if not path.exists():path.write_bytes(gzip.compress(block.encode('ascii'),mtime=0))
        return s[:first]+f'IN   8 1055  "ground_{level}.cfm"\n'+s[last:]
    c.pre=imported_pre
    c.prepare();c.pilot()

if __name__=='__main__':main()
