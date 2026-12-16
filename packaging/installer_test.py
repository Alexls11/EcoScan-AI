"""Drive only the freshly launched EcoScan AI installer. Capture its actual window."""
from ctypes import *
from ctypes.wintypes import *
from pathlib import Path
import time, subprocess, os, winreg, sys, json
from PIL import Image

root=Path(__file__).resolve().parents[1]
target=root/'build/instalada'
setup=root/'release/EcoScan_AI_Setup.exe'
report=root/'evidencias/pruebas/instalacion.json'
user=windll.user32
gdi=windll.gdi32
user.SetProcessDPIAware()
user.GetWindowDC.restype=gdi.CreateCompatibleDC.restype=gdi.CreateCompatibleBitmap.restype=gdi.SelectObject.restype=HANDLE
gdi.CreateCompatibleBitmap.argtypes=[HANDLE,c_int,c_int]
gdi.CreateCompatibleDC.argtypes=[HANDLE]
gdi.SelectObject.argtypes=[HANDLE,HANDLE]
gdi.GetBitmapBits.argtypes=[HANDLE,c_long,c_void_p]
callback=WINFUNCTYPE(BOOL,HWND,LPARAM)
def title(h):
    buf=create_unicode_buffer(1024)
    user.GetWindowTextW(h,buf,1024)
    return buf.value

def windows(parent=0):
    result=[]
    @callback
    def enum(h,_):
        if user.IsWindowVisible(h):
            buf=create_unicode_buffer(128)
            user.GetClassNameW(h,buf,128)
            result.append((h,buf.value,title(h)))
        return True
    if parent:user.EnumChildWindows(parent,enum,0)
    else:user.EnumWindows(enum,0)
    return result

def capture(h):
    rect=RECT()
    user.GetWindowRect(h,byref(rect))
    w=rect.right-rect.left
    height=rect.bottom-rect.top
    src=user.GetWindowDC(h)
    dest=gdi.CreateCompatibleDC(src)
    bmp=gdi.CreateCompatibleBitmap(src,w,height)
    gdi.SelectObject(dest,bmp)
    assert user.PrintWindow(h,HANDLE(dest),2)
    data=create_string_buffer(4*w*height)
    assert gdi.GetBitmapBits(bmp,len(data),data)
    im=Image.frombytes('RGB',(w,height),data.raw,'raw','BGRX')
    im.save(root/'evidencias/capturas/08_instalador.png')
    gdi.DeleteDC(HANDLE(dest))
    gdi.DeleteObject(HANDLE(bmp))
    user.ReleaseDC(h,HANDLE(src))

def installer():
    assert not target.exists()
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,r'Software\Microsoft\Windows\CurrentVersion\Uninstall\EcoScanAI2026_is1'):
            raise RuntimeError('Ya existe una instalación')
    except FileNotFoundError:pass
    proc=subprocess.Popen([setup,'/NORESTART','/DIR='+str(target),'/LOG='+str(root/'build/instalar.log')])
    history=[]
    for i in range(240):
        time.sleep(1)
        if proc.poll() is not None:break
        forms=[h for h,c,t in windows() if c=='TWizardForm' and 'EcoScan AI' in t]
        if len(forms)!=1:continue
        h=forms[0]
        buttons=[(child,text.replace('&','').strip()) for child,c,text in windows(h)
                 if c in ['TNewButton','TButton'] and user.IsWindowEnabled(child)]
        if not history:
            time.sleep(.5)
            capture(h)
        if i%10==0:print(buttons,flush=True)
        for child,text in buttons:
            if text.startswith(('Siguiente','Instalar','Finalizar')):
                history.append(text)
                print(text,flush=True)
                user.PostMessageW(child,0xF5,0,0)
                break
    assert proc.wait(timeout=10)==0
    assert (target/'EcoScan_AI.exe').is_file()
    report.write_text(json.dumps(dict(steps=history,setup_exit=proc.returncode,installed=True),indent=2),'utf8')

if __name__=='__main__': installer()
