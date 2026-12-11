"""Run only inside a fresh server-side HFSS2025.1 IronPython process."""
import os,json,re,time,traceback,math
import ScriptEnv
ROOT='F:/CodexResearch/rotgerink_hfss_same_case_20261113'
CASE='M0'
FREQ=3018059416.240315
PAD_FRACTION=.25
SURF_DEV='0.04mm'
NORMAL_DEV='45deg'
GAP=.10
VOLUME_MAX=None
DO_SOLVE=True
OUT=ROOT+'/'+CASE
if os.path.exists(OUT):raise RuntimeError('Existing case; do not overwrite')
os.makedirs(OUT)
events=[]

def record(state,**values):
    values.update(state=state,utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),epoch=time.time())
    events.append(values)
    with open(OUT+'/status.json','w') as h:json.dump(events,h,indent=2)

try:
    if os.environ.get('COMPUTERNAME')!='DESKTOP-730NDTB':raise RuntimeError('Server only')
    ScriptEnv.Initialize('Ansoft.ElectronicsDesktop')
    if list(oDesktop.GetProjectList()):raise RuntimeError('Fresh desktop required')
    p=oDesktop.NewProject();p.SaveAs(OUT+'/'+CASE+'.aedt',True)
    p.InsertDesign('HFSS',CASE,'DrivenModal','')
    d=p.SetActiveDesign(CASE);ed=d.SetActiveEditor('3D Modeler')
    ed.SetModelUnits(['NAME:Units Parameter','Units:=','mm','Rescale:=',False])
    for name,eps,sigma in [('Environment25','2.5','0'),('CopperSpecified','1','58100000')]:
        p.GetDefinitionManager().AddMaterial(['NAME:'+name,'CoordinateSystemType:=','Cartesian',
           ['NAME:PhysicsTypes','set:=',['Electromagnetic']],'permittivity:=',eps,'permeability:=','1','conductivity:=',sigma])
    def unit(v):return ('%.16g'%v)+'mm'
    def attrs(name,mat,inside):return ['NAME:Attributes','Name:=',name,'MaterialValue:=','"'+mat+'"','SolveInside:=',inside]
    def box(name,x,y,z,dx,dy,dz,mat,inside):
        ed.CreateBox(['NAME:BoxParameters','XPosition:=',unit(x),'YPosition:=',unit(y),'ZPosition:=',unit(z),
            'XSize:=',unit(dx),'YSize:=',unit(dy),'ZSize:=',unit(dz)],attrs(name,mat,inside))
    def cylinder(name,x,y,z,r,h,axis,mat):
        ed.CreateCylinder(['NAME:CylinderParameters','XCenter:=',unit(x),'YCenter:=',unit(y),'ZCenter:=',unit(z),
            'Radius:=',unit(r),'Height:=',unit(h),'WhichAxis:=',axis,'NumSides:=','0'],attrs(name,mat,False))
    def subtract(blank,tools):
        ed.Subtract(['NAME:Selections','Blank Parts:=',blank,'Tool Parts:=',','.join(tools)],['NAME:SubtractParameters','KeepOriginals:=',True])
    wavelength=299792458./math.sqrt(2.5)/FREQ*1000
    pad=PAD_FRACTION*wavelength; width=11.65+pad; top=4.55+pad
    box('Environment',-width,0,-pad,2*width,top,1800+2*pad,'Environment25',True)
    names=[]
    for i,x in enumerate([-11.1,-8.9,8.9,11.1]):
        name='Wire'+str(i);names.append(name);cylinder(name,x,4,0,.55,1800,'Z','CopperSpecified')
    bridges=[];sheets=[]
    for pair,center in enumerate([-10.,10.]):
        for end,z in enumerate([0.,1800.]):
            index=1+pair*2+end
            minus='Bridge'+str(index)+'Minus';plus='Bridge'+str(index)+'Plus'
            cylinder(minus,center-1.1,4,z,.055,1.1-GAP/2,'X','pec')
            cylinder(plus,center+GAP/2,4,z,.055,1.1-GAP/2,'X','pec')
            subtract(minus,names);subtract(plus,names);bridges += [minus,plus]
            sheet='PortSheet'+str(index);sheets.append(sheet)
            ed.CreateRectangle(['NAME:RectangleParameters','IsCovered:=',True,'XStart:=',unit(center-GAP/2),
                'YStart:=',unit(4-.055),'ZStart:=',unit(z),'Width:=',unit(GAP),'Height:=',unit(.11),'WhichAxis:=','Z'],attrs(sheet,'Environment25',True))
    subtract('Environment',names+bridges)
    def face(x,y,z):return int(ed.GetFaceByPosition(['NAME:FaceParameters','BodyName:=','Environment',
        'XPosition:=',unit(x),'YPosition:=',unit(y),'ZPosition:=',unit(z)]))
    bd=d.GetModule('BoundarySetup')
    floor=face(0,0,900)
    bd.AssignFiniteCond(['NAME:ConductiveGround','Faces:=',[floor],'UseMaterial:=',False,'Conductivity:=','16500',
        'Permeability:=','1','Roughness:=','0um','UseThickness:=',True,'Thickness:=','1.3mm','InfGroundPlane:=',True])
    sides=[face(-width,top/2,900),face(width,top/2,900),face(0,top,900),face(0,top/2,-pad),face(0,top/2,1800+pad)]
    bd.AssignRadiation(['NAME:OpenBoundary','Faces:=',sides,'IsFssReference:=',False,'IsForPML:=',False])
    for pair,center in enumerate([-10.,10.]):
        for end,z in enumerate([0.,1800.]):
            i=1+pair*2+end; sheet='PortSheet'+str(i);fid=int(list(ed.GetFaceIDs(sheet))[0])
            bd.AssignLumpedPort(['NAME:P'+str(i),'Faces:=',[fid],'DoDeembed:=',False,'RenormalizeAllTerminals:=',True,
                ['NAME:Modes',['NAME:Mode1','ModeNum:=',1,'UseIntLine:=',True,
                    ['NAME:IntLine','Coordinate System:=','Global','Start:=',[unit(center-GAP/2),'4mm',unit(z)],
                     'End:=',[unit(center+GAP/2),'4mm',unit(z)]],
                     'AlignmentGroup:=',0,'CharImp:=','Zpi','RenormImp:=','100ohm']],
                'ShowReporterFilter:=',False,'ReporterFilter:=',[True],'Impedance:=','100ohm'])
    excitations=list(bd.GetExcitations())
    if len(excitations)!=8:raise RuntimeError('Expected exactly four differential lumped ports')
    mesh=d.GetModule('MeshSetup')
    mesh.InitialMeshSettings(['NAME:MeshSettings',
       ['NAME:GlobalSurfApproximation','CurvedSurfaceApproxChoice:=','UseSlider','SliderMeshSettings:=',3],
       ['NAME:GlobalCurvilinear','Apply:=',True],
       ['NAME:GlobalModelRes','UseAutoLength:=',False,'DefeatureLength:=','0.0001mm'],
       'MeshMethod:=','AnsoftClassic','UseLegacyFaceterForTAUVolumeMesh:=',False,'DynamicSurfaceResolution:=',False,
       'UseFlexMeshingForTAUvolumeMesh:=',False,'UseAlternativeMeshMethodsAsFallBack:=',False,'AllowPhiForLayeredGeometry:=',False])
    mesh.AssignTrueSurfOp(['NAME:MainCurvature','Objects:=',names+['Environment'],'SurfDevChoice:=',2,
        'SurfDev:=',SURF_DEV,'NormalDevChoice:=',2,'NormalDev:=',NORMAL_DEV,'AspectRatioChoice:=',2,'AspectRatio:=','20'])
    mesh.AssignTrueSurfOp(['NAME:BridgeCurvature','Objects:=',bridges,'SurfDevChoice:=',2,
        'SurfDev:=','0.005mm','NormalDevChoice:=',2,'NormalDev:=','30deg','AspectRatioChoice:=',1])
    mesh.AssignLengthOp(['NAME:PortLocal','Objects:=',sheets,'RefineInside:=',False,'RestrictElem:=',False,
        'RestrictLength:=',True,'MaxLength:=','0.025mm'])
    if VOLUME_MAX is not None:
        mesh.AssignLengthOp(['NAME:PropagationResolution','Objects:=',['Environment'],'RefineInside:=',True,
            'RestrictElem:=',False,'RestrictLength:=',True,'MaxLength:=',unit(VOLUME_MAX)])
    setup=d.GetModule('AnalysisSetup')
    setup.InsertSetup('HfssDriven',['NAME:Setup1','Frequency:=',str(FREQ)+'Hz','MaxDeltaS:=',.002,
        'PortsOnly:=',False,'UseMatrixConv:=',False,'MaximumPasses:=',4,'MinimumPasses:=',2,
        'MinimumConvergedPasses:=',2,'PercentRefinement:=',25,'IsEnabled:=',True,'BasisOrder:=',1,
        'DoLambdaRefine:=',True,'DoMaterialLambda:=',True,'PortAccuracy:=',.001,'UseABCOnPort:=',False,'SaveAnyFields:=',True])
    p.Save(); valid=d.ValidateDesign(OUT+'/validation.log')
    physical=dict(frequency_Hz=FREQ,length_mm=1800,radius_mm=.55,height_mm=4,pair_spacing_mm=2.2,
        copper_sigma=58100000,ground_sigma=16500,ground_thickness_mm=1.3,eps_r=2.5,
        port_gap_mm=GAP,port_Zref_ohm=100,pad_mm=pad,halfwidth_mm=width,top_mm=top,
        ground_skin_depth_mm=1000/math.sqrt(math.pi*FREQ*4e-7*math.pi*16500),
        ground_is_surface_impedance_approximation=True,finite_port_gap_differs_from_FEKO=True)
    with open(OUT+'/physical_inputs.json','w') as h:json.dump(physical,h,indent=2)
    with open(OUT+'/ports.json','w') as h:json.dump(excitations,h,indent=2)
    record('input_ready',validation=valid,version=oDesktop.GetVersion(),**physical)
    if valid!=1:raise RuntimeError('Input validation failed')
    if DO_SOLVE:
        record('initial_meshing');d.GenerateMesh(['Setup1']);p.Save()
        d.ExportMeshStats('Setup1','',OUT+'/initial_mesh.txt');d.ExportProfile('Setup1','',OUT+'/initial_profile.prof')
        with open(OUT+'/initial_mesh.txt') as h: text=h.read()
        match=re.search(r'Total number of mesh elements:\s*(\d+)',text)
        if not match:raise RuntimeError('Cannot verify initial mesh count')
        total=int(match.group(1));record('initial_mesh_ready',elements=total)
        if total>2000000:raise RuntimeError('Initial mesh exceeds resource gate')
        record('solving');d.Analyze('Setup1');p.Save()
        d.ExportConvergence('Setup1','',OUT+'/convergence.txt');d.ExportProfile('Setup1','',OUT+'/profile.prof')
        d.ExportMeshStats('Setup1','',OUT+'/mesh.txt')
        sol=d.GetModule('Solutions')
        sol.ExportNetworkData('',['Setup1:LastAdaptive'],3,OUT+'/network.s4p',['all'],True,100,'S',-1,0,15,True,True,False)
        for number in [1,2,3,4]:
            try:sol.ExportNetworkData('',['Setup1:AdaptivePass'],3,OUT+'/pass_%02d.s4p'%number,['all'],True,100,'S',number,0,15,True,True,False)
            except:record('pass_export_failed',number=number,error=traceback.format_exc())
        with open(OUT+'/messages.json','w') as h:json.dump(list(oDesktop.GetMessages(p.GetName(),d.GetName(),0)),h,indent=2)
        record('completed')
    else:record('built_only')
    p.Save();oDesktop.CloseProject(p.GetName())
except:
    failure=traceback.format_exc()
    try:
        p.Save()
        with open(OUT+'/messages.json','w') as h:json.dump(list(oDesktop.GetMessages(p.GetName(),d.GetName(),0)),h,indent=2)
    except:pass
    record('failed',error=failure)
    raise
