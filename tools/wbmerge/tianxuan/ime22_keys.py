"""T15, P5 fixed input tests. Require the exact foreground offline window."""
import ctypes as c
import sys
import time
from pathlib import Path

U = c.WinDLL("user32", use_last_error=True)
K = c.WinDLL("kernel32", use_last_error=True)
I = c.WinDLL("imm32", use_last_error=True)
ptr, word, dword = c.c_void_p, c.c_ushort, c.c_uint32
U.GetForegroundWindow.restype = K.OpenProcess.restype = I.ImmGetDefaultIMEWnd.restype = ptr
game = Path(__file__).resolve().parents[3]/'build/tianxuan/01/r19/cleanK/engine/mb_warband_wse2_x64.exe'
hwnd, action, method = sys.argv[1:]
target = int(hwnd)
if not target or method not in ('tap','held','scan','fast'):
    raise ValueError('Invalid trial')
keys = {'g':(71,34),'n':(78,49),'d':(68,32),'p':(80,25),'shift':(160,42),
        'tab':(9,15),'ko':(21,0),'bs':(8,14),'enter':(13,28),'space':(32,57),
        'left':(37,75),'right':(39,77),'f1':(112,59),'f3':(114,61)}
keys.update(home=(36,71),end=(35,79),delete=(46,83),interact=(70,33))
keys.update(r=(82,19),k=(75,37))
cases = {s:[s] for s in keys if s!='shift'}
cases.update(eng_hu=['g','ko','g','n'],hu_eng=['g','n','ko','g'],
             middle=['g','n','left','d'],midword=['g','n','d','P','ko','left','g'],
             middle_hu=['g','n','home','right','ko','g','n'],undo_g=['left','delete'],
             midagain=['left','g','bs'],double_hu=['g','n','g','n'],double_g=['g','g'],
             clear=['end']+['bs']*5,clear_long=['end']+['bs']*15)
cases.update(P=['P'],word=['g','n','d','P'],hu=['g','n'],ye=['d','P'],status=[],pair=['pair'])
cases.update(gak=['r','k','r'],middle_gak=['g','n','left','ko','r','k','r'])
cases.update(insert_d=['left','d'],insert_g=['left','g'],to_g=['ko','g'],to_hu=['ko','g','n'])
cases.update(remove_middle=['end','left','left','delete'],
             back_middle=['end','left','bs'],revert=['end','bs','bs','bs','ko','g','n','d','P'],
             append_many=['g']*18,engword=['ko','g','n','d','P'])
for scenario in ('hu_eng','middle','middle_hu','midword','word','double_hu','engword','append_many'):
    cases['replace_'+scenario]=cases['clear']+cases[scenario]
seq = cases[action]
if 'ko' in seq and method!='held':
    raise ValueError('Use VK_HANGUL')

def guard():
    if U.GetForegroundWindow()!=target:
        raise RuntimeError('Not foreground')
    pid = dword()
    U.GetWindowThreadProcessId(ptr(target),c.byref(pid))
    buf = c.create_unicode_buffer(1024)
    U.GetWindowTextW(ptr(target),buf,len(buf))
    if buf.value!='Mount&Blade Warband WSE2':
        raise RuntimeError('Unexpected title')
    h = K.OpenProcess(0x1000,0,pid)
    if not h:
        raise c.WinError(c.get_last_error())
    try:
        if not K.QueryFullProcessImageNameW(ptr(h),0,buf,c.byref(dword(len(buf)))):
            raise c.WinError(c.get_last_error())
        if Path(buf.value)!=game or game.resolve()!=game:
            raise RuntimeError('Different engine')
    finally:
        K.CloseHandle(ptr(h))
    return pid.value

class Input(c.Structure):
    _fields_ = [('kind',dword),('pad',dword),('vk',word),('scan',word),
                ('flags',dword),('time',dword),('info',ptr),('tail',c.c_uint64)]

def event(k,up):
    vk,sc = keys[k]
    return Input(1,0,0 if method=='scan' else vk,sc,8*(method=='scan')+2*up+int(k in ('left','right','home','end','delete')))

def emit(events):
    if U.SendInput(len(events),(Input*len(events))(*events),c.sizeof(Input))!=len(events):
        raise c.WinError(c.get_last_error())

if c.sizeof(Input)!=40:
    raise RuntimeError('x64 only')
pid = guard()
ime = I.ImmGetDefaultIMEWnd(ptr(target))
def query(which):
    val=c.c_size_t()
    if ime and U.SendMessageTimeoutW(ptr(ime),0x283,which,0,2,250,c.byref(val)):
        return val.value
print(pid,action,method,'IME open / mode',query(5),query(1))
for ch in seq:
    down = ['shift','p'] if ch=='P' else ['g','n'] if ch=='pair' else [ch]
    if guard()!=pid:
        raise RuntimeError('PID changed')
    release = [event(k,True) for k in reversed(down)]
    try:
        emit([event(k,False) for k in down]+(release if method=='tap' else []))
        if method=='tap':
            release=[]
        else:
            time.sleep(.035 if method=='fast' else .15)
    finally:
        if release:
            emit(release)
    time.sleep(.025 if method=='fast' else .08)
    if ch=='ko' and len(seq)>1:
        print('switch',query(5),query(1))
if action=='ko':
    print('after',query(5),query(1))
