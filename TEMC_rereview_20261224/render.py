from pathlib import Path
import re,fitz,markdown,zipfile,hashlib,os
D=Path(__file__).resolve().parent
m=(D/'复审报告.md').read_text(encoding='utf-8-sig')
items=re.split('\n(?=#+ )',m)
assert len(items)==20,len(items)
for f in re.findall(r'\]\(([^)]*)\)',m):
    if not f.startswith('https'):assert (D/f).exists(),f
pages=[('EDITORIAL DECISION','审稿结论',[0,1,2]),('NUMERICAL BENCHMARK','桥位对照',[5]),('FORMULATION','横向电位离散',[6]),('MEASUREMENT  /  01','电阻敏感性',[7]),('MEASUREMENT  /  02','绝对相位与换接',[8]),('CLAIMS & FIGURES','图表和适用范围',[9,10,11,12,13]),('MANUSCRIPT','创新定位与版本',[14,15,16,17]),('VERIFICATION','复核记录与修改顺序',[3,18,19])]
font=fitz.Archive('C:/Windows/Fonts')
doc=fitz.open()
nav=[]
for pn,(sub,lab,inds) in enumerate(pages,1):
    page=doc.new_page(width=595.28,height=841.89)
    page.draw_rect((0,0,595.28,5),fill=(.015,.33,.36),color=None)
    page.insert_text((39,33),'T-EMC     /     TC-DG-MTL      +      REVIEW',fontsize=9,fontname='hebo',color=(.02,.29,.34))
    page.insert_text((557-fitz.get_text_length(sub,fontname='hebo',fontsize=9),33),sub,fontsize=9,fontname='hebo',color=(.16,.36,.4))
    page.draw_line((39,44),(556,44),width=.6,color=(.70,.78,.80))
    page.draw_line((39,800),(556,800),width=.6,color=(.70,.78,.80))
    page.insert_text((39,818),'AUTHOR REVIEW     /     FA478082      /      14-PAGE MANUSCRIPT',fontsize=8,fontname='helv',color=(.29,.38,.43))
    page.insert_text((529,818),'%02d / 08'%pn,fontsize=8,fontname='hebo',color=(.08,.25,.33))
    nav.append([1,lab,pn])
    src='\n\n'.join(items[k] for k in inds)
    src=src.replace('### Major — M','## M').replace('### Minor — N','### N').replace('### Editorial — E','### E')
    if pn==8:src=src.replace('### 审查范围与数据可信度','## 审查范围与数据可信度')
    src=re.sub(r'\[([^\]]+)\]\((?!https)[^)]*\)',r'\1',src)
    src=src.replace('~~~powershell','~~~')
    src=src.replace('FA4780829ACDB017A47507E846B79F14CAEB3255A510BDF6F815D52FE8F945EE','FA4780829ACDB017A47507E846B79F14 CAEB3255A510BDF6F815D52FE8F945EE')
    ht=markdown.markdown(src,extensions=['tables','fenced_code'])
    ht=re.sub(r'<td style="text-align: right;">','<td>',ht)
    ht=re.sub(r'<th style="text-align: right;">','<th>',ht)
    ht=ht.replace('<p><strong>模拟审稿','<p class="decision"><strong>模拟审稿')
    ht=re.sub(r'<p>([^<>]{1,150}\s·\s[^<>]{1,200})</p>',r'<p class="files">\1</p>',ht)
    widths={1:[22,48,30],2:[19,10,14,17,20,20],3:[14,22,22,21,21],4:[26,24,25,25],5:[11,11,11,11,24,32],6:[39,20,20,21],8:[20,80]}
    if pn in widths:
        arr=iter(widths[pn]+[19,21,21,20,19])
        ht=re.sub('<th>',lambda _: '<th style="width:%d%%">'%next(arr),ht)
    size=[11.6,11.6,12.0,11.9,11.4,11.1,11.8,10.6][pn-1]
    css="""
    @font-face {font-family:deng;src:url('Deng.ttf');}
    @font-face {font-family:deng;src:url('Dengb.ttf');font-weight:bold;}
    * {font-family:deng,sans-serif;}
    body {margin:0; color:#192f41; font-size:SIZEpt;line-height:1.5;}
    p {margin:6pt 0 9pt 0; text-align:justify;}
    h1 {color:#143954; font-size:22pt; margin:0 0 7pt 0;}
    h2 {color:#0d4555; font-size:15pt; line-height:1.32; margin:5pt 0 9pt 0;}
    h3 {color:#075f63; font-size:12.4pt;line-height:1.28; margin:9pt 0 4pt 0;}
    strong,b {color:#073e51;font-weight:bold;}
    a {color:#097a77;text-decoration:underline;}
    table {border-collapse:collapse; border-spacing:0; width:100%;margin:8pt 0 11pt 0;}
    th {background-color:#134b5a;color:white;font-weight:bold; font-size:9.6pt;}
    td {background-color:#eff5f6;font-size:9.6pt;}
    th,td {padding:4.5pt 4pt;border:0.65pt solid #ffffff;line-height:1.33;text-align:left;vertical-align:middle;}
    blockquote,.decision {padding:7pt 9pt; background-color:#e6f4f0; margin:8pt 0;border-left:2pt solid #118180;}
    .files {font-size:9pt;color:#196c72;background-color:#f1f5f7;padding:6pt;}
    pre {background-color:#eff5f5; color:#19424d; padding:6pt; font-size:8.7pt;line-height:1.24;}
    li {padding-bottom:5pt;} ol,ul {padding-left:15pt;margin:3pt;}
    """.replace('SIZE',str(size))
    rect=fitz.Rect(39,56,556,789)
    spare,scale=page.insert_htmlbox(rect,ht,css=css,archive=font)
    print('fit',pn,round(spare,2),round(scale,3))
doc.set_toc(nav)
doc.set_metadata({'title':'TC-DG-MTL 稿件复审报告','subject':'T-EMC author-side review | FA478082','author':'Codex'})
doc.subset_fonts()
path=D/'TEMC_复审报告.pdf'
doc.save(path,garbage=4,deflate=True)
doc.close()
p=fitz.open(path)
for i,page in enumerate(p):
    txt=page.get_text()
    print(i+1, len(txt), txt[50:70].replace('\n',' '),txt[-35:].replace('\n',' '))
    page.get_pixmap(matrix=fitz.Matrix(.94,.94)).save(str(D/'checks'/('review_%s.png'%(i+1))))
print('pages',len(p),'size',path.stat().st_size)
with zipfile.ZipFile(D/'TEMC_review_evidence.zip','w',zipfile.ZIP_DEFLATED) as z:
    for f in sorted(D.iterdir()):
        if f.is_file() and f.suffix in {'.md','.py','.pdf','.csv','.log'} and f.name!='render.py':
            z.write(f,'TEMC_rereview_20261224/'+f.name)
with zipfile.ZipFile(D/'TEMC_review_evidence.zip') as z:print('zipped',len(z.namelist()),z.testzip())

