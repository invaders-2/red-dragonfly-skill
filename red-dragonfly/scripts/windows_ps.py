import sys, json, tempfile
from pathlib import Path

def desktop():
    if sys.platform=='win32':
        import ctypes
        buf=ctypes.create_unicode_buffer(32768)
        if ctypes.windll.shell32.SHGetFolderPathW(None,16,None,0,buf)==0 and buf.value:
            return Path(buf.value)
    return Path.home()/'Desktop'

def execute(jsx):
    if sys.platform!='win32': raise OSError('Windows 专用 Photoshop 接口。Mac 请使用 Mac 版。')
    import win32com.client
    app=win32com.client.Dispatch('Photoshop.Application')
    print('Photoshop',app.Version,flush=True)
    return str(app.DoJavaScript(jsx)).strip()

def smoke():
    with tempfile.TemporaryDirectory(prefix='rd-test-') as d:
        p=Path(d)/'套版测试 01.psd'
        js="""(function(){
        var d=app.documents.add(UnitValue(64,'px'),UnitValue(64,'px'),72,'RD-test');
        try{
        d.artLayers.add().name='商品测试';
        var op=new PhotoshopSaveOptions();op.layers=true;
        d.saveAs(File(%s),op,true,Extension.LOWERCASE);
        return 'ok'
        }finally{d.close(SaveOptions.DONOTSAVECHANGES)}
        })()""" % json.dumps(p.as_posix(),ensure_ascii=True)
        if execute(js)!='ok' or not p.is_file() or p.read_bytes()[:4]!=b'8BPS':
            raise RuntimeError('未完成中文路径 PSD 写入测试')
        print('PASS: COM / JSX / PSD')
if __name__=='__main__':
    print(desktop())
    smoke()
