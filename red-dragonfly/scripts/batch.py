"""Local inventory, Photoshop runner and delivery checks. Never writes into the input tree."""
import argparse,json,re,sys,shutil,subprocess,math
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
here=Path(__file__).resolve().parent
sys.path.insert(0,str(next(here.glob("xlrd*.whl"))))
import xlrd
from windows_ps import execute,desktop
default=desktop()/"RED DRAGONFLY/白底详情套版"
heights={sex:[1358,1187,1200,1122,1728,979,967,1678,652,898,1192] for sex in ('女鞋','男鞋')}
def dump(path,obj):
 path.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
def text(x):
 return str(int(x)) if isinstance(x,float) and x.is_integer() else str('' if x is None else x).strip()
def table(root):
 book=xlrd.open_workbook(str(root/'产品信息.xls'),formatting_info=True)
 rows=[]
 for s in book.sheets():
  grid=[list(map(text,s.row_values(i))) for i in range(s.nrows)]
  for a,b,c,d in s.merged_cells:
   if d==c+1:
    for i in range(a+1,b):grid[i][c]=grid[a][c]
  h=next((i for i,x in enumerate(grid) if {'货号','颜色','男女鞋'}<=set(x)),None)
  if h is None:continue
  for line in grid[h+1:]:
   if any(line):rows.append(dict(zip(grid[h],line)))
 if not rows:raise ValueError('没有识别到产品数据。检查货号、男女鞋、颜色三列。')
 return rows
def inventory(root,out):
 items={};issues=[];base=root/'白底图';seen={}
 for r in table(root):
  code=r['货号']
  if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]*',code):
   issues.append('无法确认货号 '+str(r));continue
  p=items.setdefault(code,dict(code=code,sex=r['男女鞋'],data=r,colors=[],issues=[],notes=[],files=[],first={},heel=[],angles={}))
  for k,v in r.items():
   if k=='主色' and v and not p['data'].get(k):p['data'][k]=v
   if k!='颜色' and v and v!=p['data'].get(k):p['issues'].append('字段不一致 '+k)
  for pair in re.split(r'[/／\n、]',r['颜色']):
   pair_s=pair.strip()
   if not pair_s:continue
   match=re.fullmatch(r'(.+?)\s*('+re.escape(code)+r'[A-Za-z0-9_-]+)',pair_s)
   if match:name,sku=match.groups()
   elif not re.search(r'[A-Za-z0-9]',pair_s) and len(re.split(r'[/／\n、]',r['颜色']))==1:
    name,sku=pair_s,code
    p['notes'].append(f'单色款颜色“{name}”直接沿用货号作为SKU({sku})')
   else:p['issues'].append('颜色和SKU待核对 '+pair_s);continue
   if sku in seen or any(i['name']==name for i in p['colors']):p['issues'].append('重复 '+pair_s);continue
   seen[sku]=code;p['colors'].append(dict(name=name,sku=sku,front=None,side=None,rear=None,top=None))
 for path in base.iterdir():
  if path.is_dir() and path.name not in items:issues.append('缺产品记录 '+path.name)
 for code,p in items.items():
  folder=base/code;stage=out/code;stage.mkdir()
  sex_map={'女性':'女鞋','女':'女鞋','女款':'女鞋','男性':'男鞋','男':'男鞋','男款':'男鞋'}
  if p['sex'] in sex_map:
   orig_sex=p['sex'];p['sex']=sex_map[orig_sex];p['data']['男女鞋']=p['sex']
   p['notes'].append(f'表格男女鞋“{orig_sex}”已归一为“{p["sex"]}”')
  if p['sex'] not in heights:p['issues'].append('男女鞋不明确')
  elif (code.upper().startswith('W') and p['sex']=='男鞋') or (code.upper().startswith('M') and p['sex']=='女鞋'):
   p['notes'].append(f'款号前缀与分类({p["sex"]})待人工复核')
  for k in '跟高 鞋面材质 内里材质 鞋垫材质 鞋底材质'.split():
   if not p['data'].get(k):p['issues'].append('缺少'+k)
  for k in ('鞋宽','鞋长'):
   if not p['data'].get(k):p['notes'].append(f'未填{k}，第02图将自动隐藏对应标注')
  if not p['colors']:p['issues'].append('未匹配颜色')
  primary=p['data'].get('主色') or p['data'].get('主推色')
  if not primary and len(p['colors'])>1:p['issues'].append('多色款缺主色')
  if primary:
   if not any(x['name']==primary for x in p['colors']):p['issues'].append('主色与颜色表不符')
   else:p['colors'].sort(key=lambda x:x['name']!=primary)
  if (root/'交付'/p['sex']/code).exists():p['existing']=True
  files=sorted(f for f in folder.rglob('*') if f.suffix.lower() in ('.jpg','.jpeg','.png','.tif','.tiff','.webp') and not f.name.startswith('.'))
  if not files:p['issues'].append('缺少素材')
  for i,f in enumerate(files):
   idx=i%20
   if not idx:sheet=Image.new('RGB',(1200,820),'#e6e9ec');draw=ImageDraw.Draw(sheet)
   p['files'].append(f.resolve().as_posix())
   try:
    with Image.open(f) as im:
     x=idx%5*240;y=idx//5*205
     short=f.name[-14:] if len(f.name)>14 else f.name
     alpha='[透明]' if 'A' in im.getbands() else ''
     draw.text((x+3,y+1),f'#{i} {short} {alpha}',fill='black',font_size=13)
     im.draft('RGB',(220,170));im.thumbnail((236,178));sheet.paste(im,(x,y+22),im.getchannel('A') if 'A' in im.getbands() else None)
   except Exception as ex:p['issues'].append(f'#{i} {ex}')
   if idx==19 or i==len(files)-1:sheet.save(stage/f'sheet{i//20+1}.jpg',quality=92)
  p.update(root=root.as_posix(),combo=None,sole=None,detailTop=None)
  dump(stage/'job.json',p)
  print(code,p['sex'],len(p['colors']),len(files),p.get('existing',False),p['issues'],p['notes'] or '')
 dump(out/'inventory.json',{'codes':list(items),'issues':issues});print(issues)
def prep(j,stage,detail):
 import cv2 as cv
 data=j['data'];sex=j['sex'];code=j['code']
 assert re.fullmatch('[A-Za-z0-9_-]+',code) and sex in heights
 assert not j['issues'],j['issues']
 for k in ['跟高','鞋宽','鞋长','内增高']:
  val=str(data.get(k,'')).strip().upper().replace('厘米','').replace('CM','').strip()
  if k=='内增高' and (val in ('','无') or re.fullmatch(r'0+(\.0+)?',val)):val=''
  if val:assert re.fullmatch(r'\d+(\.\d+)?',val),k
  data[k]=val+'CM' if val else ''
 if not data['跟高']:raise ValueError('跟高缺失')
 root=Path(j['root']);template=root/'规范'/'通版'
 out=stage/'交付'/sex/code;tmp=stage/'tmp'
 for dr in ['3-4','1-1','SKU','预览','源文件','白底详情']:(out/dr).mkdir(exist_ok=True,parents=True)
 tmp.mkdir(exist_ok=True);j.update(base=out.as_posix()+'/',tmp=tmp.as_posix()+'/',logo=(here.parent/'assets/logo.png').as_posix(),male=sex=='男鞋',heights=heights[sex],detailOnly=detail,assets={})
 if not j.get('mainOnly'):
  if len(j['heel'])!=2 or not 0<j['heel'][0]<j['heel'][1]<heights[sex][1]:raise ValueError('需要第02切片中外跟的上下端像素坐标')
  if data['内增高'] and not 0<j.get('innerY',0)<j['heel'][0]:raise ValueError('需要内增高上端坐标')
  f=tmp/'template.psd';shutil.copyfile(template/(template.name+'.psd'),f);j['template']=f.as_posix()
 rows=j['colors'];assert rows and all(re.fullmatch('[A-Za-z0-9_-]+',i['sku']) for i in rows)
 ids=[j['combo'],j['sole'],j['detailTop'],rows[0]['front'],rows[0]['rear']]+[i['side'] for i in rows]
 if j.get('mainOnly'):ids=[]
 if not detail:
  ids+=list(j['angles'].values())+[i['front'] for i in rows]
  for i in range(10):
   if str(i+1) not in j['angles']:ids.append(auto(j,i))
 for index in set(ids):
  if type(index)!=int or index<0 or index>=len(j['files']):raise ValueError('缺角度，检查 job.json')
  file=Path(j['files'][index])
  with Image.open(file) as im:
   W,H=im.size;im.draft('RGB',(900,900));im.thumbnail((1600,1600))
   buf=np.array(im.convert('RGBA'));mask=((buf[:,:,:3].min(axis=2)<217)&(buf[:,:,3]>100)).astype('uint8')
   n,_,stats,_=cv.connectedComponentsWithStats(mask)
   valid=stats[1:][stats[1:,4]>max(120,mask.size*.001)]
   if not len(valid):raise ValueError('边界不明 '+str(file))
   l,t=valid[:,:2].min(axis=0);r,b=(valid[:,:2]+valid[:,2:4]).max(axis=0)
   box=[int(round(f)) for f in (l*W/im.width,t*H/im.height,r*W/im.width,b*H/im.height)]
   box=j.get('boxes',{}).get(str(index),box)
   j['assets'][str(index)]=[file.resolve().as_posix(),W,H,*box]
 if not j.get('mainOnly') and not data['内增高']:
  try:
   heel_cm=float(data['跟高'].replace('CM',''));len_cm=float(data['鞋长'].replace('CM','')) if data['鞋长'] else (26.5 if sex=='男鞋' else 23.5)
   fa=j['assets'][str(rows[0]['front'])];bw,bh=fa[5]-fa[3],fa[6]-fa[4]
   px_per_cm=(bw*min(465.0/bw,280.0/bh)*0.94)/len_cm
   exp_px=heel_cm*px_per_cm;act_px=j['heel'][1]-j['heel'][0]
   if heel_cm>=2.0 and act_px<exp_px*0.45:
    print(f'[WARN] {code} 跟高标尺仅 {act_px}px，低于 {heel_cm}cm 视觉比例估算(约 {exp_px:.0f}px)；若为包跟隐形坡跟款请按有效跟高上调 heel[0]',flush=True)
  except Exception:pass
 return j
def auto(j,i):
 c=j['colors'];a=c[0];b=c[min(1,len(c)-1)]
 if len(c)==1 and i>=5:raise ValueError('单色款请用 angles 指定其余实拍角度')
 return [a['front'],a['side'],j['sole'],a['rear'],j['combo'],b['front'],b['side'],b['rear'],a['top'],b['top']][i]
def render(stage,mode):
 j=json.loads((stage/'job.json').read_text(encoding='utf-8-sig'));j['mainOnly']=mode=='main'
 j=prep(j,stage,mode=='detail')
 if mode!='detail':j['order']=[j['angles'][str(i+1)] if str(i+1) in j['angles'] else auto(j,i) for i in range(10)]
 js=stage/'run.jsx';js.write_text('var job='+json.dumps(j,ensure_ascii=True)+';\n'+(here/'produce.jsx').read_text(encoding='utf-8-sig'),encoding='utf-8-sig')
 if sys.platform=='win32':result=execute(js.read_text(encoding='utf-8-sig'))
 elif sys.platform=='darwin':
  script='on run argv\nwith timeout of 1200 seconds\ntell application "Adobe Photoshop 2026" to do javascript file (POSIX file __FILE__)\nend timeout\nend run'
  result=subprocess.check_output(['osascript','-e',script.replace("__FILE__",json.dumps(str(js),ensure_ascii=False))],text=True).strip()
 else:raise OSError('需要 macOS 或 Windows')
 if result!='ok':raise RuntimeError(result)
 print(j['base'])
def verify(folder):
 from PIL import ImageChops
 code=folder.name;sex=folder.parent.name;sku=sorted((folder/'SKU').glob('*.jpg'));assert sku
 def check(p,size,max_mb=10):
  assert p.stat().st_size<max_mb*1024*1024,(p,f'{p.stat().st_size/1048576:.2f}MB 超过 {max_mb}MB，疑似含冗余 XMP 元数据')
  with Image.open(p) as im:assert im.size==size,(p,im.size);im.load()
 for dr,h,n in [('3-4',1920,0),('1-1',1440,5)]:
  assert not list((folder/dr).glob('*/**/*.jpg'))
  for suffix in [f'{x+n:02d}' for x in range(1,6)]+['1-1','2-1','4-1','新增1','新增2']:check(folder/dr/(code+'-'+suffix+'.jpg'),(1440,h))
  assert len(list((folder/dr).glob('*.jpg')))==10
  f=next((folder/'源文件').glob('*'+dr.replace('-','比')+'*.psd'))
  a=f.read_bytes();assert a.count(b'8BIMartb')==10+(len(sku) if n else 0)
  del a
  import cv2 as cv
  board=np.asarray(Image.open(f))
  names=[f'{x+n:02d}' for x in range(1,6)]+['1-1','2-1','4-1','新增1','新增2']
  for i,tag in enumerate(names):
   x,y=i%5*1540,i//5*(h+100)
   jpg=Image.open(folder/dr/(code+'-'+tag+'.jpg'))
   crop=board[y:y+h,x:x+1440,:3]
   assert crop.shape==(h,1440,3) and cv.absdiff(crop,np.asarray(jpg)).mean()<2,(dr,tag)
  if n:
   for i in range(len(sku)):
    x,y=i%5*900,2*(h+100)+i//5*900
    crop=board[y:y+800,x:x+800,:3]
    assert crop.shape==(800,800,3)
    best=min(sku,key=lambda p:cv.absdiff(crop,np.asarray(Image.open(p))).mean())
    assert cv.absdiff(crop,np.asarray(Image.open(best))).mean()<2,best
  del board
 for f in sku:check(f,(800,800))
 assert len(list((folder/'源文件').glob('*.psd')))==3
 task=folder.parents[2]/'job.json'
 if task.exists():assert {x['sku'] for x in json.loads(task.read_text(encoding='utf-8-sig'))['colors']}=={x.stem for x in sku}
 assert len(list((folder/'白底详情').glob('*.jpg')))==11
 hs=heights[sex];detail=folder/'源文件'/(code+'-白底详情.psd')
 size='36' if sex=='女鞋' else '40'
 raw=detail.read_bytes()
 for label in ('测量标准为'+size+'码',sex+size+'码人工测量'):
  assert label.encode('utf-16be') in raw,label
 del raw
 with Image.open(detail) as im:assert im.size==(1200,sum(hs))
 big_p=folder/'预览'/(code+'-详情长图.jpg');assert big_p.stat().st_size<15*1024*1024,(big_p,f'{big_p.stat().st_size/1048576:.2f}MB 超过 15MB')
 big=Image.open(big_p);y=0
 assert big.size==(1200,sum(hs))
 max_slice=0
 for i,h in enumerate(hs,1):
  f=folder/'白底详情'/f'{code}_{i:02d}.jpg';check(f,(1200,h),max_mb=5)
  max_slice=max(max_slice,f.stat().st_size)
  assert np.mean(np.array(ImageChops.difference(big.crop((0,y,1200,y+h)),Image.open(f))))<2,f
  y+=h
 total_mb=sum(p.stat().st_size for p in folder.rglob('*') if p.is_file())/1048576
 print(code,'OK',len(sku),'SKU',len(hs),'slices',f'(max slice {max_slice/1048576:.2f}MB, total {total_mb:.1f}MB)')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['scan','main','detail','render','verify']);p.add_argument('path',type=Path);p.add_argument('--root',type=Path,default=default);a=p.parse_args();path=a.path.resolve()
 if a.mode=='scan':path.mkdir(parents=True);inventory(a.root.resolve(),path)
 elif a.mode=='verify':verify(path)
 else:render(path,a.mode)
