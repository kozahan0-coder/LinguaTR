"""Conservative hardware inventory and opt-in CPU/GPU CLI parameters."""
import os, platform, shutil
from pathlib import Path
from .dxgi_inventory import windows_gpus

def ram_bytes():
    try:
        if os.name=='nt':
            import ctypes
            class Status(ctypes.Structure):
                _fields_=[('length',ctypes.c_ulong),('load',ctypes.c_ulong)]+[(n,ctypes.c_ulonglong) for n in ('total','available','page','available_page','virtual','available_virtual','extended')]
            s=Status();s.length=ctypes.sizeof(s)
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(s)):return int(s.total),int(s.available)
        elif Path('/proc/meminfo').is_file():
            fields={line.split(':')[0]:int(line.split()[1])*1024 for line in Path('/proc/meminfo').read_text().splitlines() if len(line.split())>=2 and line.split()[1].isdigit()}
            return fields.get('MemTotal',0),fields.get('MemAvailable',0)
    except (OSError,ValueError,AttributeError):pass
    return 0,0

def inventory(root):
    total,available=ram_bytes();threads=os.cpu_count() or 1
    try:threads=len(os.sched_getaffinity(0)) or threads
    except (AttributeError,OSError):pass
    gpus=windows_gpus() if os.name=='nt' else []
    seen=set()
    for p in sorted(Path('/sys/class/drm').glob('card*/device')):
        if os.name=='nt':break
        try:
            resolved=p.resolve(strict=True)
            if resolved in seen:continue
            seen.add(resolved)
            vendor=(p/'vendor').read_text().strip();device=(p/'device').read_text().strip()
            vram=p/'mem_info_vram_total';gpus.append({'vendor':{'0x1002':'AMD','0x10de':'NVIDIA','0x8086':'Intel'}.get(vendor,vendor),'device':device,'vram':int(vram.read_text()) if vram.is_file() else 0,'source':'DRM'})
        except (OSError,ValueError):continue
    free=shutil.disk_usage(root).free
    vulkan_loader=has_vulkan_loader()
    return {'platform':platform.system(),'threads':threads,'ram':total,'available':available,'disk':free,'gpus':gpus,'vulkanTool':bool(shutil.which('vulkaninfo')),'vulkanLoader':vulkan_loader,'recommendedThreads':max(1,min(8,threads//2 or 1)),'recommendedModel':'3' if available>=8*1024**3 else '1.5'}

def has_vulkan_loader():
    # Loader availability is not proof of a working GPU/ICD.
    try:
        import ctypes
        if os.name=='nt':ctypes.WinDLL('vulkan-1.dll',winmode=0x800)
        else:ctypes.CDLL('libvulkan.so.1')
        return True
    except (OSError,AttributeError):return False


def cli_settings(threads=4,context=4096,gpu_layers=0):
    if type(threads) is not int or not 1<=threads<=128 or type(context) is not int or context not in (2048,4096,8192) or type(gpu_layers) is not int or not 0<=gpu_layers<=99:raise ValueError('Geçersiz AI çalışma ayarı.')
    return ['-t',str(threads),'-c',str(context),'-ngl',str(gpu_layers)]

def apply_cli(args,settings):
    result=list(args); i=result.index('-c');del result[i:i+2]
    return result+cli_settings(*settings)


def amd_profile(hardware):
    """Conservative starting values for the packaged Qwen Q4 models, adjustable in the UI."""
    vram=max((gpu['vram'] for gpu in hardware['gpus'] if gpu['vendor']=='AMD'),default=0)
    gib=1024**3
    layers=36 if vram>=6*gib else 12 if vram>=3*gib else 0
    # Existing callers without an explicit loader probe retain prior behavior.
    if hardware.get('vulkanLoader') is False:layers=0
    context=4096 if hardware.get('available',0)>=6*gib else 2048
    return hardware['recommendedThreads'],context,layers


def retry_on_cpu(args,available,cancelled,failed):
    """Return one fresh CPU argument vector; never mutate the original."""
    if not available or cancelled or not failed:return None
    result=list(args)
    i=result.index('-ngl')+1
    if result[i]=='0':return None
    result[i]='0'
    return result
