"""heat.py : temperature and mains power of the laptop, asked from Windows out of WSL (the same two questions as in the chip test of 24 December). Linux itself does not show them there.
HP_TEMP_CMD / HP_MAINS_CMD can replace the questions (the first prints degrees C, the second 1 or 0). No answer: None, and run.py treats 'no answer' as 'pause' when it was started with --laptop"""
import os,subprocess,re
PS='/mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe'
T='[int](((Get-Counter "\\Thermal Zone Information(*)\\Temperature").CounterSamples.CookedValue | Measure-Object -Maximum).Maximum-273)'
B='$b=Get-CimInstance Win32_Battery|select -First 1; "$($b.BatteryStatus)"'
C='[int](Get-Counter "\\Processor Information(_Total)\\% Processor Performance").CounterSamples[0].CookedValue'
def ask(cmd,ps):
    try: o=subprocess.run(cmd if cmd else [PS,'-NoProfile','-Command',ps],shell=bool(cmd),capture_output=True,text=True,timeout=40).stdout
    except Exception: return None
    m=re.search(r'-?\d+',o); return int(m[0]) if m else None
def temp(): return ask(os.environ.get('HP_TEMP_CMD'),T)
def clock():
    """clock in % of the nominal one while the searches run; None: not known (then only the temperature counts)"""
    return ask(os.environ.get('HP_CLOCK_CMD'),C)
def mains():
    """True on mains power. Windows: battery status 1 = running on battery, 4 = low, 5 = critical; everything else = plugged in"""
    c=os.environ.get('HP_MAINS_CMD'); v=ask(c,B); return None if v is None else bool(v) if c else v not in(1,4,5)
class Watch:
    """asks Windows without a break: one PowerShell stays open and prints 'degrees battery-status clock' about every 2 seconds. now() -> (temperature, on mains, clock %), all None if the last line is older than 15 seconds (run.py then pauses).
    HP_WATCH_CMD replaces the PowerShell (tests): prints lines 'degrees mains(1/0) clock'"""
    def __init__(s,old=15.):
        import threading; s.last=(0.,None,None,None); s.old=old; s.end=False; threading.Thread(target=s.read,daemon=True).start()
    def read(s):
        import time; c=os.environ.get('HP_WATCH_CMD'); L='while($true){ $t='+T+'; $b=Get-CimInstance Win32_Battery|select -First 1; $c='+C+'; "$t $([int]$b.BatteryStatus) $c"; Start-Sleep -Milliseconds 500 }'
        while not s.end:
            try:
                s.p=subprocess.Popen(c if c else [PS,'-NoProfile','-Command',L],shell=bool(c),stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,bufsize=1,start_new_session=True)
                for l in s.p.stdout:
                    m=re.findall(r'-?\d+',l)
                    if len(m)>=2: v=int(m[1]); s.last=(time.time(),int(m[0]),bool(v) if c else v not in(1,4,5),int(m[2]) if len(m)>2 else None)
            except Exception: pass
            time.sleep(2)
    def now(s):
        import time; t=s.last; return t[1:] if time.time()-t[0]<s.old else (None,None,None)
    def stop(s):
        s.end=True
        try: import signal; os.killpg(s.p.pid,signal.SIGKILL)
        except Exception: pass
if __name__=='__main__': print('temperature',temp(),'on mains',mains(),'clock %',clock())
