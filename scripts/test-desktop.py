import os, shutil, subprocess, socket, sys, time
from pathlib import Path
root=str(Path(__file__).resolve().parents[1])
port=int(os.environ.get("JADEMD_PORT", "31337"))
with socket.socket() as check:
    assert check.connect_ex(("127.0.0.1", port)) != 0, "El puerto de prueba ya está ocupado"
electron = str(Path(root) / 'desktop' / 'node_modules' / 'electron' / 'dist' / ('electron.exe' if sys.platform == 'win32' else 'electron'))
smoke = str(Path(root) / 'desktop' / 'smoke.cjs')
if sys.platform == 'win32':
    cmd = [electron, smoke]
elif shutil.which('xvfb-run'):
    cmd = ['xvfb-run', '-a', electron, smoke, '--ozone-platform=x11']
elif os.environ.get('WAYLAND_DISPLAY'):
    cmd = [electron, smoke, '--ozone-platform=wayland']
elif os.environ.get('DISPLAY'):
    cmd = [electron, smoke, '--ozone-platform=x11']
else:
    raise SystemExit('Se requiere xvfb-run, WAYLAND_DISPLAY o DISPLAY para ejecutar la prueba de humo en Linux')
for scenario in ['vaults','crash']:
    env=dict(os.environ, JADEMD_PORT=str(port), JADEMD_SMOKE_SCENARIO=scenario)
    env.pop('ELECTRON_RUN_AS_NODE', None)
    result=subprocess.run(cmd,env=env,cwd=root,timeout=45)
    assert result.returncode in ([0] if scenario != 'crash' else [1, 137, -9]), (scenario,result.returncode)
    for attempt in range(30):
        s=socket.socket(); occupied=s.connect_ex(('127.0.0.1',port))==0; s.close()
        if not occupied: break
        time.sleep(.1)
    assert not occupied, f'{scenario}: port still open'
    print(f'PASS {scenario}: port {port} released',flush=True)
