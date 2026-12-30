import os, sys, shutil, subprocess, venv, datetime, urllib.request
from pathlib import Path

base = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(base / 'red-dragonfly/scripts'))
from windows_ps import desktop

PSD_URL = 'https://github.com/invaders-2/red-dragonfly-skill/releases/download/v1.0.0/tongban-template.psd'

def ensure_template(psd_path: Path):
    if psd_path.is_file() and psd_path.stat().st_size > 10 * 1024 * 1024:
        return
    psd_path.parent.mkdir(parents=True, exist_ok=True)
    print(f'未检测到本地通版.psd，正在自动从 GitHub Release 下载（约 145 MB）...\n{PSD_URL}', flush=True)
    tmp = psd_path.with_suffix('.psd.part')
    try:
        urllib.request.urlretrieve(PSD_URL, tmp)
        tmp.replace(psd_path)
    except Exception as ex:
        if tmp.exists():
            tmp.unlink()
        raise SystemExit(f'自动下载通版.psd 失败：{ex}\n请手动从 Release v1.0.0 下载 tongban-template.psd 并重命名为 {psd_path}')
    print('通版.psd 下载完成', flush=True)

def sync_skill(src_skill: Path, dst_skill: Path):
    if dst_skill.exists():
        backup = dst_skill.parent.parent / 'rd-backups' / datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
        shutil.copytree(dst_skill, backup, dirs_exist_ok=True)
        print('旧版备份', backup)
    shutil.copytree(src_skill, dst_skill, dirs_exist_ok=True, ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
    print('已安装技能', dst_skill)

def install():
    if sys.platform not in ('darwin', 'win32') or sys.version_info < (3, 10):
        raise SystemExit('需要 macOS 或 Windows，Python 3.10 或更高版')
    win = sys.platform == 'win32'
    env = (Path(os.environ['LOCALAPPDATA']) / 'RedDragonfly' if win else Path.home() / '.red-dragonfly') / 'venv'
    exe = env / ('Scripts/python.exe' if win else 'bin/python')
    project = desktop() / 'RED DRAGONFLY/白底详情套版'
    src = base / '白底详情套版'
    src_skill = base / 'red-dragonfly'
    if not (src_skill / 'SKILL.md').is_file():
        raise SystemExit('请完整解压或克隆仓库后安装（缺少 red-dragonfly/SKILL.md）')
    ensure_template(src / '规范/通版/通版.psd')

    if not exe.exists():
        venv.create(env, with_pip=True)
    elif subprocess.run([str(exe), '-m', 'pip', '--version']).returncode:
        subprocess.run([str(exe), '-m', 'ensurepip', '--upgrade'], check=True)
    subprocess.run([str(exe), '-m', 'pip', 'install', '-r', str(base / 'requirements.txt')], check=True)

    if win:
        subprocess.run([str(exe), '-X', 'utf8', str(src_skill / 'scripts/windows_ps.py')], check=True)
    else:
        subprocess.run(['osascript', '-e', 'tell application "Adobe Photoshop 2026" to do javascript "app.version"'], check=True)

    for f in src.rglob('*'):
        dst = project / f.relative_to(src)
        if f.is_dir():
            dst.mkdir(parents=True, exist_ok=True)
        elif not dst.exists():
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, dst)
    for d in ('白底图', '交付/男鞋', '交付/女鞋'):
        (project / d).mkdir(parents=True, exist_ok=True)

    # Install to Codex, DeepSeek Harness, and Antigravity automatically
    targets = [
        Path(os.environ.get('CODEX_HOME') or Path.home() / '.codex') / 'skills/red-dragonfly',
        Path(os.environ.get('DSH_HOME') or Path.home() / '.dsh') / 'skills/red-dragonfly',
    ]
    if (Path.home() / '.gemini/config').exists():
        targets.append(Path.home() / '.gemini/config/skills/red-dragonfly')
    for t in targets:
        sync_skill(src_skill, t)
    print('项目目录就绪', project)

if __name__ == '__main__':
    install()
