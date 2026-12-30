(function(){
var C=charIDToTypeID,S=stringIDToTypeID,old=app.preferences.rulerUnits,od=app.displayDialogs,base=job.base,tmp=job.tmp,code=job.code,rows=job.colors,info=job.data;

function openCopy(path){
 var f=File(path);
 for(var j=0;j<app.documents.length;j++){var file=null;try{file=app.documents[j].fullName}catch(e){} if(file&&file.fsName==f.fsName)throw Error('文件正在使用 '+path)}
 return app.open(f)
}
app.preferences.rulerUnits=Units.PIXELS;app.displayDialogs=DialogModes.NO;
function box(o){var b=o.bounds;return [b[0].as('px'),b[1].as('px'),b[2].as('px'),b[3].as('px')]}
function center(o,x,y){var b=box(o);o.translate(UnitValue(Math.round(x-(b[0]+b[2])/2),'px'),UnitValue(Math.round(y-(b[1]+b[3])/2),'px'))}
function place(id,x,y,width,label,mul){
var ac=new ActionDescriptor();ac.putPath(C('null'),File(id));ac.putEnumerated(C("FTcs"),C("QCSt"),C("Qcsa"));executeAction(C("Plc "),ac,DialogModes.NO);
var o=app.activeDocument.activeLayer,b=box(o),scale=100*width/(b[2]-b[0]);o.name=label;o.resize(scale,scale,AnchorPosition.MIDDLECENTER);center(o,x,y);if(mul)o.blendMode=BlendMode.MULTIPLY;return o}
function psd(d,path){stripXmp(d);var op=new PhotoshopSaveOptions();op.layers=true;op.embedColorProfile=true;op.maximizeCompatibility=true;d.saveAs(File(path+'.psd'),op,true,Extension.LOWERCASE)}
function jpg(d,path){stripXmp(d);var op=new JPEGSaveOptions();op.quality=12;op.embedColorProfile=true;d.saveAs(File(path+'.jpg'),op,true,Extension.LOWERCASE)}
function stripXmp(d){try{d.xmpMetadata.rawData=''}catch(e){}}
function closeD(d){d.close(SaveOptions.DONOTSAVECHANGES)}
function art(name,x,y,width,height){
var ds=new ActionDescriptor(),ref=new ActionReference();ref.putClass(S('artboardSection'));ds.putReference(C('null'),ref);ds.putString(C('Nm  '),name);
var r=new ActionDescriptor();r.putDouble(C('Top '),y);r.putDouble(C('Left'),x);r.putDouble(C('Btom'),y+height);r.putDouble(C('Rght'),x+width);
ds.putObject(S('artboardRect'),S('classFloatRect'),r);executeAction(C('Mk  '),ds,DialogModes.NO);var g=app.activeDocument.activeLayer;g.name=name;return g}
function rect(g){var ref=new ActionReference();ref.putIdentifier(S('layer'),g.id);var a=executeActionGet(ref).getObjectValue(S('artboard')).getObjectValue(S('artboardRect'));return [a.getDouble(S('left')),a.getDouble(S('top')),a.getDouble(S('right')),a.getDouble(S('bottom'))]}
function prepare(id){
 var a=job.assets[id],d=openCopy(a[0]),W=a[1],H=a[2],x=a[3],y=a[4],r=a[5],b=a[6];
 if(Math.round(d.width.as('px'))!=W||Math.round(d.height.as('px'))!=H)throw Error('旋转方向或素材尺寸已变化 '+id);
 d.flatten();if(d.mode!=DocumentMode.RGB)d.changeMode(ChangeMode.RGB);
 if(d.colorProfileType!=ColorProfile.NONE)d.convertProfile('sRGB IEC61966-2.1',Intent.RELATIVECOLORIMETRIC,true,false);
 var margin=(r-x)*0.18,l=Math.max(0,Math.floor(x-margin)),t=Math.max(0,Math.floor(y-margin)),R=Math.min(W,Math.ceil(r+margin)),B=Math.min(H,Math.ceil(b+margin));
 d.crop([l,t,R,B]);var k=Math.min(1,2400/Math.max(R-l,B-t));
 if(k<1)d.resizeImage(UnitValue(Math.round((R-l)*k),'px'),null,72,ResampleMethod.BICUBICSHARPER);
 d.activeLayer.adjustLevels(0,254,1,0,255);d.activeLayer.applyUnSharpMask(24,0.7,3);
 var op=new PNGSaveOptions();op.compression=3;a.file=tmp+'asset'+id+'.png';d.saveAs(File(a.file),op,true);closeD(d);
 a.ratio=(b-y)/(r-x);a.dx=((R+l)-(r+x))/2/(r-x);a.dy=((B+t)-(b+y))/2/(r-x);a.factor=(R-l)/(r-x)
}
function shoe(id,x,y,maxW,maxH,label,bottom){
 var a=job.assets[id],width=Math.min(maxW,maxH/a.ratio);
 if(bottom)y-=width*a.ratio/2;
 return place(a.file,x+a.dx*width,y+a.dy*width,width*a.factor,label+' · '+File(a[0]).displayName,true)
}
function num(n){return ('0'+n).slice(-2)}
function main(v){
 var h=v?1920:1440,dir=v?'3-4/':'1-1/',cnt=v?10:10+rows.length,title=code+(v?'-3比4主图':'-1比1主图及SKU');
 var labels=['主色斜侧','主色正侧','鞋底组合','主色后视','组合','副色斜侧','副色正侧','副色后视','主色俯拍','副色俯拍'],names=[],files=[],i,d;
 for(i=0;i<cnt;i++){
  var sku=i>=10,tag=sku?rows[i-10].sku:code+'-'+(i<5?num(i+(v?1:6)):['1-1','2-1','4-1','新增1','新增2'][i-5]);
  var width=sku?800:1440,height=sku?800:h;
  names.push(tag);files.push(tmp+dir.substring(0,3)+'_'+i);
  d=app.documents.add(width,height,72,tag,NewDocumentMode.RGB,DocumentFill.WHITE,1,BitsPerChannelType.EIGHT,'sRGB IEC61966-2.1');
  if(sku)shoe(rows[i-10].front,400,400,530,570,rows[i-10].name);
  else{
   place(job.logo,300,104,600,'红蜻蜓',true);
   var bw=v?1080:1000,bh=v?1040:858,y=v?1330:1092;
   var ao=job.assets[job.order[i]],isVert=(ao[6]-ao[4])>(ao[5]-ao[3]);
   if(i==2)bw=v?940:886;
   if(job.layout&&job.layout[dir+i]){var q=job.layout[dir+i];shoe(job.order[i],q[0],q[1],q[2],q[3],labels[i])}
   else if(i>=5&&isVert){shoe(job.order[i],720,v?1005:775,v?865:760,v?1080:930,labels[i])}
   else if(i>=8){shoe(job.order[i],720,v?1478:1142,v?865:750,v?1055:910,labels[i],true)}
   else shoe(job.order[i],720,y,bw,bh,labels[i],true)
  }
  psd(d,files[i]);jpg(d,base+(sku?'SKU/':dir)+tag);closeD(d)
 }
 d=app.documents.add(1440,h,72,title,NewDocumentMode.RGB,DocumentFill.TRANSPARENT,1,BitsPerChannelType.EIGHT,'sRGB IEC61966-2.1');
 var boards=[];
 for(i=0;i<cnt;i++){
  var x=i%5*1540,y=Math.floor(i/5)*(h+100),ww=1440,hh=h;
  if(i>=10){x=(i-10)%5*900;y=2*(h+100)+Math.floor((i-10)/5)*900;ww=hh=800}
  boards[i]=art(names[i],x,y,ww,hh)
 }
 for(i=0;i<cnt;i++){
  var g=boards[i],r=rect(g),src=openCopy(files[i]+'.psd');
var layers=[],coords=[];for(var j=src.layers.length-1;j>=0;j--){var a=src.layers[j];if(a.isBackgroundLayer){a.isBackgroundLayer=false;a.name='白底'}coords.push(box(a));layers.push(a.duplicate(d,ElementPlacement.PLACEATBEGINNING))}
closeD(src);app.activeDocument=d;
for(j=0;j<layers.length;j++){
var o=layers[j];o.move(g,ElementPlacement.INSIDE);var b=coords[j];center(o,r[0]+(b[0]+b[2])/2,r[1]+(b[1]+b[3])/2);
}
}
psd(d,base+'源文件/'+title);closeD(d)
}
function preview(){
var d=app.documents.add(1490,1420,72,code,NewDocumentMode.RGB,DocumentFill.WHITE);
var col=new SolidColor();col.rgb.hexValue="E2E5E8";d.selection.selectAll();d.selection.fill(col);d.selection.deselect();
for(var v=1;v>=0;v--)for(var i=0;i<10;i++){
 var suffix=i<5?num(i+(v?1:6)):['1-1','2-1','4-1','新增1','新增2'][i-5];
 var s=openCopy(base+(v?'3-4/':'1-1/')+code+'-'+suffix+'.jpg');s.resizeImage(UnitValue(282,'px'),null,72,ResampleMethod.BICUBICSHARPER);
 s.activeLayer.duplicate(d,ElementPlacement.PLACEATBEGINNING);closeD(s);d.activeLayer=d.layers[0];
 var y=218+394*Math.floor(i/5);if(!v)y=959+300*Math.floor(i/5);center(d.activeLayer,153+296*(i%5),y);d.flatten()
}
jpg(d,base+'预览/'+code+'-主图总览');closeD(d)
}
function detail(){
 var d=openCopy(job.template),m=job.male,sz=m?'40':'36',r=[code,job.sex,null,rows[0].name,info['鞋宽'],info['鞋长'],info['跟高'],info['鞋面材质'],info['内里材质'],info['鞋垫材质'],info['鞋底材质']];
 stripXmp(d);
 if(d.width.as('px')!=1200||d.height.as('px')!=12961)throw Error('请使用通版 PSD');
 function drop(o){d.activeLayer=o;o.allLocked=false;o.remove()}
 function rep(p,id,x,y,width,height,label){var o=at(p);if(o.kind!=LayerKind.SMARTOBJECT)throw Error(p);d.activeLayer=o;shoe(id,x,y,width,height,label);drop(o)}
function at(p){var a=p.split('.'),o=d;for(var i=0;i<a.length;i++)o=o.layers[Number(a[i])];return o}
function style(t){var s=t.font+' '+t.size;try{if(t.fauxBold)s+=' bold'}catch(e){}return s}
function tx(p,v,x,y){var o=at(p),b=box(o),s=style(o.textItem);if(!app.fonts.getByName(o.textItem.font))throw Error('缺字体 '+s);if(o.textItem.contents!=v)o.textItem.contents=v;
 if(style(o.textItem)!=s)throw Error(p+' style '+s+' vs '+style(o.textItem));
 o.name=v.split('\r')[0];var a=box(o);if(x)center(o,x,y);else o.translate(b[0]-a[0],b[1]-a[1]);}
tx('7.2',at('7.2').textItem.contents.replace(/测量标准为\d+码/,'测量标准为'+sz+'码'));
tx('7.4.1.0',at('7.4.1.0').textItem.contents.replace('女鞋36码',r[1]+sz+'码'));
 var upper=info['鞋面材质'];if(upper.length>14){var cut=upper.lastIndexOf('/',12)+1;if(cut<5)cut=13;upper=upper.substring(0,cut)+'\r'+upper.substring(cut)}

 var sku=rows[0].sku;
 for(var i=1;i<rows.length;i++){var sub=rows[i].sku;sku+='/'+(sub.slice(0,-2)==rows[0].sku.slice(0,-2)?sub.slice(-2):sub)}
 tx('7.5.3',sku);tx('7.5.5',r[10]);tx('7.5.7',r[9]);tx('7.5.9',r[8]);tx('7.5.11',upper);
 if(box(at('7.5.3'))[2]>1080||box(at('7.5.11'))[3]>2796)throw Error('检查货号或材质换行');
if(r[4])tx('7.5.0.0.0','鞋宽'+r[4].toLowerCase(),302,1951);
if(r[5])tx('7.5.0.1.0','鞋长'+r[5].toLowerCase(),600,2262);

 var u=1358+job.heel[0],v=1358+job.heel[1],inner=info['内增高'],iy=inner?1358+job.innerY:u,h='7.5.0.2.',ln=at(h+'1'),b=box(ln);
 ln.resize(100,100*(v-iy)/(b[3]-b[1]),AnchorPosition.TOPCENTER);center(ln,888,(iy+v)/2);center(at(h+'2'),888,v);center(at(h+'3'),888,iy);
 tx(h+'0','跟高'+r[6].toLowerCase(),982,(u+v)/2);
 if(inner){var mark=at(h+'3').duplicate(),it=at(h+'0').duplicate();center(mark,888,u);it.textItem.contents='内增高'+inner.toLowerCase();it.name=it.textItem.contents;center(it,982,(iy+u)/2)}
 rep('7.5.0.3',rows[0].front,600,2010,465,280,r[3]+'测量');
 if(!r[5])drop(at('7.5.0.1'));
 if(!r[4])drop(at('7.5.0.0'));
 var cg=at('7.3.1'),sample=at('7.3.1.1');
 for(i=cg.layers.length-1;i>=0;i--)if(cg.layers[i].id!=sample.id)drop(cg.layers[i]);
 cg.name='颜色展示 '+rows.length+'色';
 if(rows.length>8)throw Error('超过八色需扩展版式');
 var cols=rows.length<=4?rows.length:Math.ceil(rows.length/2);
 for(i=0;i<rows.length;i++){
 var row=Math.floor(i/cols),nc=Math.min(cols,rows.length-row*cols),cell=950/nc,x=603+(i%cols-(nc-1)/2)*cell,y=rows.length<=4?3422:3340+row*165;
 var label=sample.duplicate();label.textItem.contents=rows[i].name;label.name=rows[i].name;center(label,x,y+(rows.length<=4?97:67));d.activeLayer=label;
 shoe(rows[i].side,x,y,Math.min(235,cell-22),rows.length<=4?105:87,rows[i].sku)
 }
 drop(sample);
 rep('8.2',job.combo,600,815,700,470,'首屏组合');rep('6.3.0',job.combo,600,5523,700,430,'正面45°');
 rep('6.2.0',rows[0].rear,600,6160,700,375,'背面45°');rep('6.1.0',job.sole,600,7006,705,644,'侧底');rep('6.0.0',job.detailTop,600,7970,500,630,'顶面');rep('3.1.1.8',job.detailTop,824,12563,262,340,'包装展示');
var del=['7.3.3','7.3.2','7.3.0','2','1','0'];for(var j=0;j<del.length;j++){var obj=at(del[j]);if(!obj.visible){d.activeLayer=obj;obj.allLocked=false;obj.remove()}}
psd(d,base+'源文件/'+code+'-白底详情');
d.flatten();var clean=app.documents.add(1200,12961,72,'export',NewDocumentMode.RGB,DocumentFill.WHITE,1,BitsPerChannelType.EIGHT,'sRGB IEC61966-2.1');app.activeDocument=d;d.activeLayer.duplicate(clean,ElementPlacement.PLACEATBEGINNING);closeD(d);d=clean;app.activeDocument=d;d.flatten();jpg(d,base+'预览/'+code+'-详情长图');
var hs=job.heights,y=0;for(var i=0;i<11;i++){var part=d.duplicate();part.crop([0,y,1200,y+hs[i]]);jpg(part,base+'白底详情/'+code+'_'+('0'+(i+1)).slice(-2));closeD(part);y+=hs[i]}closeD(d);}
try{
 for(var key in job.assets)if(job.assets.hasOwnProperty(key))prepare(key);
 if(!job.detailOnly){main(true);main(false);preview()}
 if(!job.mainOnly)detail();
 return 'ok'
}catch(e){return e+' line '+e.line}
finally{app.preferences.rulerUnits=old;app.displayDialogs=od}
})()
