
"""Convert the PDF drawing objects to Visio drawing geometry and native text boxes.
The photo display windows and numerical heatmap rasters are picture shapes.
No paths are inferred from pixels. Data for all quantitative figures live in Origin.
"""
from pathlib import Path
import re,sys,zipfile,math,copy,json,collections
from lxml import etree as ET
from xml.sax.saxutils import escape
import fitz
D=Path(__file__).resolve().parent
R=D.parents[1]/'Figure_sources'
ns="http://schemas.microsoft.com/office/visio/2012/main"
rel="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
with zipfile.ZipFile(D/'template.vsdx') as q:
 base={n:q.read(n) for n in q.namelist() if not n.startswith(('visio/media','docProps/thumbnail.'))}
def xml(x):
 return ET.tostring(x,encoding='utf-8',xml_declaration=True,standalone=True)
def cell(n,v):
 return f'<Cell N="{n}" V="{v}"/>'
def rgb(v):
 if len(v)==1:v=v*3
 return '#'+''.join('%02X'%min(255,max(0,round(e*255))) for e in v)
def num(x):
 return f'{x:.10g}'
def shape(name,kind,cx,cy,width,height,angle=0):
 global idd
 idd+=1
 width,height=max(width,.01)/72,max(height,.01)/72
 buf=f'<Shape ID="{idd}" NameU="{name}.{idd}" Name="{name}.{idd}" Type="{kind}" LineStyle="3" TextStyle="3" FillStyle="3">'
 buf+=''.join(cell(n,num(v)) for n,v in (('PinX',cx/72),('PinY',(H-cy)/72),('Width',width),('Height',height)))
 buf+=f'<Cell N="LocPinX" V="{num(width/2)}" F="Width*0.5"/><Cell N="LocPinY" V="{num(height/2)}" F="Height*0.5"/>'
 return buf+cell('Angle',num(angle))+cell('FlipX',0)+cell('FlipY',0)+cell('ResizeMode',0)
def section(ops,fill,line):
 buf=['<Section N="Geometry" IX="0">',cell('NoFill',int(not fill)),cell('NoLine',int(not line)),cell('NoShow',0),cell('NoSnap',0),cell('NoQuickDrag',0)]
 for i,(m,x,y) in enumerate(ops,1):
  buf.append(f'<Row T="Rel{m}To" IX="{i}">'+cell('X',num(x))+cell('Y',num(y))+'</Row>')
 return ''.join(buf)+'</Section>'
def pic(tag,rect,png):
 x,y,x1,y1=rect
 w,h=x1-x,y1-y
 s=shape(tag,'Foreign',x+w/2,y+h/2,w,h)
 key=len(images)+1
 images.append(png)
 s+=f'<Cell N="ImgOffsetX" V="0" F="ImgWidth*0"/><Cell N="ImgOffsetY" V="0" F="ImgHeight*0"/><Cell N="ImgWidth" V="{w/72:.9f}" F="Width*1"/><Cell N="ImgHeight" V="{h/72:.9f}" F="Height*1"/>'
 s+=cell('LinePattern',0)+cell('FillPattern',0)
 s+=section([('Move',0,0),('Line',1,0),('Line',1,1),('Line',0,1),('Line',0,0)],1,1)
 s+=f'<ForeignData ForeignType="Bitmap" CompressionType="PNG" CompressionLevel="1"><Rel r:id="rId{key}"/></ForeignData></Shape>'
 shapes.append(s)
def add_photos(page):
 # Print only the photo Form XObjects, without any text or other vector marks.
 with fitz.open(src) as tmp:
  v=tmp[0]
  ref=tmp.get_new_xref()
  tmp.update_object(ref,'<< >>')
  tmp.update_stream(ref,b' '.join(b'q /fzFrm%d Do Q'%k for k in range(4)))
  v.set_contents(ref)
  for tag,x,y,w,h in [('Bench',1,.8,103.5,182),('C2',111,.8,181,85.1),('C3',111,97.7,181,85.1),('Ferrites',299,.8,202,55.5)]:
   rect=fitz.Rect(x,y,x+w,y+h)
   pic(tag,rect,v.get_pixmap(clip=rect,matrix=fitz.Matrix(6,6)).tobytes('png'))
def add_fields(page):
 masks={z[0]:z[1] for z in page.get_images()}
 for info in page.get_image_info(xrefs=True):
  k=info['xref'];px=fitz.Pixmap(page.parent,k)
  if masks[k]:px=fitz.Pixmap(px,fitz.Pixmap(page.parent,masks[k]))
  if px.colorspace.name!='DeviceRGB':px=fitz.Pixmap(fitz.csRGB,px)
  pic('Field',info['bbox'],px.tobytes('png'))
def clipline(u,v,b):
 x,y=u;dx,dy=v[0]-x,v[1]-y
 t0,t1=0.,1.
 for p,q in ((-dx,x-b[0]),(dx,b[2]-x),(-dy,y-b[1]),(dy,b[3]-y)):
  if abs(p)<1e-10:
   if q<-.001:return None
  elif p<0:t0=max(t0,q/p)
  else:t1=min(t1,q/p)
  if t1<t0:return None
 return (x+t0*dx,y+t0*dy),(x+t1*dx,y+t1*dy)
def native_path(d,box):
 fill=d.get('fill')
 stroke=d.get('color')
 if not d['items'] or (fill==None and stroke==None):return
 r=d['rect']
 # The PDF pattern is an 8 pt diagonal tile. Expand its repetitions in the clipped CFRP area.
 if no==1 and r.y1<=0 and box is not None and abs(box.x0-72.24375)<.01:
  if stroke is None:
   d={**d,'items':[('re',box,1)]};r=box
  else:
   for j in range(math.ceil((box.x0+box.y0)/8),math.ceil((box.x1+box.y1)/8)):
    pair=clipline((0,8*j),(8*j,0),box)
    if pair:
     a,b=map(fitz.Point,pair)
     native_path({**d,'items':[('l',a,b)],'rect':fitz.Rect(a,b).normalize(),'fill':None,'closePath':False},box)
   return
 if fill and min(fill)>.999 and stroke is None and (r.width>W*.95 or (no==4 and r.height>10)):return
 paths=[]
 for it in d['items']:
  if it[0]=='re':
   a=it[1];paths.append([a.tl,a.tr,a.br,a.bl,a.tl]);continue
  if it[0]=='qu':
   q=it[1];paths.append([q.ul,q.ur,q.lr,q.ll,q.ul]);continue
  start=it[1]
  if not paths or math.dist(paths[-1][-1],start)>1e-4:paths.append([start])
  if it[0]=='l':paths[-1].append(it[2])
  elif it[0]=='c':
   a,b,c,e=it[1:];n=6
   for k in range(1,n+1):
    t=k/n
    paths[-1].append(tuple((1-t)**3*a[j]+3*(1-t)**2*t*b[j]+3*(1-t)*t*t*c[j]+t**3*e[j] for j in (0,1)))
 if d.get('closePath') and paths:paths[-1].append(paths[-1][0])
 if fill is None and box is not None and (r.x0<box.x0-.01 or r.x1>box.x1+.01 or r.y0<box.y0-.01 or r.y1>box.y1+.01):
  new=[]
  for path in paths:
   for u,v in zip(path,path[1:]):
    cut=clipline(u,v,box)
    if not cut:continue
    a,b=cut
    if not new or math.dist(new[-1][-1],a)>1e-4:new.append([a])
    new[-1].append(b)
  paths=new
 pts=[q for path in paths for q in path]
 if len(pts)<2:return
 xs,ys=zip(*pts)
 x0,y0=min(xs),min(ys);w,h=max(xs)-x0,max(ys)-y0
 if max(w,h)<.01:return
 ops=[]
 for path in paths:
  for i,q in enumerate(path):
   ops.append(('Line' if i else 'Move',(q[0]-x0)/w if w>1e-5 else .5,1-(q[1]-y0)/h if h>1e-5 else .5))
 dash=[float(t) for t in re.findall(r'[\d.]+',(d.get('dashes') or '').split(']')[0])]
 style=1 if not dash else 4 if len(dash)>2 else 3 if dash[0]<1.7 else 2
 name='Trace' if len(pts)>25 and max(w,h)>60 else 'Symbol' if max(w,h)<6 else 'Vector'
 s=shape(name,'Shape',x0+w/2,y0+h/2,w,h)
 s+=cell('LinePattern',style if stroke is not None else 0)+cell('FillPattern',int(fill is not None))
 if stroke is not None:
  s+=cell('LineWeight',num((d.get('width') or .35)/72))+cell('LineColor',rgb(stroke))+cell('LineColorTrans',num(1-d.get('stroke_opacity',1)))+cell('LineCap',2)
 if fill is not None:
  s+=cell('FillForegnd',rgb(fill))+cell('FillForegndTrans',num(1-d.get('fill_opacity',1)))
 s+=section(ops,fill is not None,stroke is not None)
 shapes.append(s+'</Shape>')
def characters(span,angle):
 txt=span['text']
 if not txt.strip():return
 x,y,x1,y1=span['bbox']
 size=span['size'];f=span['flags']
 width=(x1-x) if abs(angle)<.1 else (y1-y)
 height=size*1.45
 dx,dy=math.cos(angle),-math.sin(angle)
 # Recenter on glyph advance, allowing a small blank margin on both sides.
 cx,cy=(x+x1)/2,(y+y1)/2
 s=shape('Label','Shape',cx,cy,width*1.16+size*.6,height,angle)
 s+=''.join(cell(n,v) for n,v in (('LinePattern',0),('FillPattern',0),('VerticalAlign',1),('LeftMargin',0),('RightMargin',0),('TopMargin',0),('BottomMargin',0)))
 s+='<Section N="Character"><Row IX="0">'+cell('Font','Times New Roman')+cell('Color','#%06X'%span['color'])+cell('Style',int(bool(f&16))+2*bool(f&2))+f'<Cell N="Size" V="{num(size/72)}" U="PT"/></Row></Section>'
 s+='<Section N="Paragraph"><Row IX="0">'+cell('HorzAlign',1)+cell('SpBefore',0)+cell('SpAfter',0)+'</Row></Section>'
 s+=section([('Move',0,0),('Line',1,0),('Line',1,1),('Line',0,1),('Line',0,0)],False,False)
 s+='<Text><cp IX="0"/><pp IX="0"/>'+escape(txt)+'\n</Text></Shape>'
 shapes.append(s)
def build(i):
 global H,W,shapes,images,src,idd,no
 no=i;idd=0
 tag=f'Fig{i:02}'
 src=R/tag/(tag+'.pdf')
 doc=fitz.open(src);p=doc[0];W=p.rect.width;H=p.rect.height
 shapes=[];images=[]
 if i==8:add_photos(p)
 if i==4:add_fields(p)
 clips={}
 for d in p.get_drawings(extended=True):
  lev=d.get('level',0)
  clips={k:v for k,v in clips.items() if k<lev}
  if d['type']=='clip':clips[lev]=d['scissor'];continue
  if d['type']=='group':continue
  native_path(d,clips[max(clips)] if clips else p.rect)
 nv=len(shapes)
 for block in p.get_text('dict',flags=0)['blocks']:
  for line in block.get('lines',[]):
   angle=math.atan2(-line['dir'][1],line['dir'][0])
   for span in line['spans']:characters(span,angle)
 data=dict(base)
 contenttype='[Content_Types].xml'
 data[contenttype]=data[contenttype].replace(b'</Types>',b'<Default Extension="png" ContentType="image/png"/></Types>')
 for name in ('visio/pages/pages.xml','visio/windows.xml'):
  t=ET.fromstring(data[name])
  for obj in t.iter():
   if obj.get('ViewCenterX'):
    obj.set('ViewCenterX',num(W/144));obj.set('ViewCenterY',num(H/144));obj.set('ViewScale','-1')
   if obj.tag.endswith('}Page'):obj.set('Name',tag);obj.set('NameU',tag)
   if obj.get('N') in ('PageWidth','PageHeight'):obj.set('V',num((W if obj.get('N')=='PageWidth' else H)/72))
  data[name]=xml(t)
 data['_rels/.rels']=re.sub(b'<Relationship [^>]*metadata/thumbnail[^>]*/>',b'',data['_rels/.rels'])
 data['visio/pages/page1.xml']=(f'<PageContents xmlns="{ns}" xmlns:r="{rel}" xml:space="preserve"><Shapes>'+''.join(shapes)+'</Shapes></PageContents>').encode()
 ET.fromstring(data['visio/pages/page1.xml'])
 rels=''
 for j,im in enumerate(images,1):
  rels+=f'<Relationship Id="rId{j}" Type="{rel}/image" Target="../media/image{j}.png"/>'
  data[f'visio/media/image{j}.png']=im
 data['visio/pages/_rels/page1.xml.rels']=('<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'+rels+'</Relationships>').encode()
 with zipfile.ZipFile(R/tag/(tag+'.vsdx'),'w',compression=zipfile.ZIP_DEFLATED) as out:
  for n,v in data.items():out.writestr(n,v)
 print(tag,len(shapes),'shapes incl',len(shapes)-nv,'labels',len(images),'picture objects',flush=True)
 doc.close()
for i in map(int,sys.argv[1:] or range(1,10)):build(i)

