"""One defined same-basis quadrature check; preserve all existing outputs."""
import sys
from validate_solver import main
if __name__=='__main__':
    sys.argv=[sys.argv[0],'--config','config_quadrature.json','--output','quad_q2']
    main()
