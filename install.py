import os,sys,shutil,subprocess,venv,datetime
from pathlib import Path
base=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(base/'red-dragonfly/scripts'))
from windows_ps import desktop

def install():
    if sys.platform not in ('darwin','win32') or sys.version_info<(3,10):
        raise SystemExit('需要 macOS 或 Windows，Python 3.10 或更高版')
    win=sys.platform=='win32'
    env=(Path(os.environ['LOCALAPPDATA'])/'RedDragonfly' if win else Path.home()/'.red-dragonfly')/'venv'
    exe=env/('Scripts/python.exe' if win else 'bin/python')
    project=desktop()/'RED DRAGONFLY/白底详情套版'
    src=base/'白底详情套版'
    skill=Path(os.environ.get('DSH_HOME') or Path.home()/'.dsh')/'skills/red-dragonfly'
    if not (src/'规范/通版/通版.psd').is_file() or not (base/'red-dragonfly/SKILL.md').is_file():
        raise SystemExit('请完整解压后安装')
    if not exe.exists():venv.create(env,with_pip=True)
    elif subprocess.run([str(exe),'-m','pip','--version']).returncode:subprocess.run([str(exe),'-m','ensurepip','--upgrade'],check=True)
    subprocess.run([str(exe),'-m','pip','install','-r',str(base/'requirements.txt')],check=True)
    if win:subprocess.run([str(exe),'-X','utf8',str(base/'red-dragonfly/scripts/windows_ps.py')],check=True)
    else:subprocess.run(['osascript','-e','tell application "Adobe Photoshop 2026" to do javascript "app.version"'],check=True)
    for f in src.rglob('*'):
        dst=project/f.relative_to(src)
        if f.is_dir():dst.mkdir(parents=True,exist_ok=True)
        elif not dst.exists():
            dst.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(f,dst)
    for d in ('白底图','交付/男鞋','交付/女鞋'):(project/d).mkdir(parents=True,exist_ok=True)
    if skill.exists():
        backup=skill.parent.parent/'rd-backups'/datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
        shutil.copytree(skill,backup)
        print('旧版备份',backup)
    shutil.copytree(base/'red-dragonfly',skill,dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__'))
    agy = Path.home() / '.gemini' / 'config' / 'skills' / 'red-dragonfly'
    if (Path.home() / '.gemini' / 'config').exists():
        shutil.copytree(base/'red-dragonfly', agy, dirs_exist_ok=True, ignore=shutil.ignore_patterns('__pycache__'))
        print('同步安装', agy)
    print('已安装',skill,project,sep='\n')
if __name__=='__main__':install()
