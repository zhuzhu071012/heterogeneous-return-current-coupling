"""Final-entry and returned current/charge-array contract; one server case."""
import json,sys
from pathlib import Path
from validate_solver import main
if __name__=='__main__':
    P=Path(__file__).resolve().parent
    cfg=json.loads((P/'config_quadrature.json').read_text());cfg['frequencies_Hz']=[1e8];cfg['boards']=['CC']
    dest=P/'config_api.json'
    if dest.exists():raise RuntimeError('Do not overwrite API run configuration')
    dest.write_text(json.dumps(cfg,indent=2),encoding='utf8')
    sys.argv=[sys.argv[0],'--config','config_api.json','--output','api_final']
    main()
