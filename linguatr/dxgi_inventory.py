"""Windows DXGI 1.1 inventory: no subprocess, WMI, or 32-bit VRAM truncation."""
import ctypes as C
import os
import uuid

VENDORS={0x1002:'AMD',0x10de:'NVIDIA',0x8086:'Intel'}


class AdapterDesc(C.Structure):
    _fields_=[('description',C.c_wchar*128),
              ('vendor',C.c_uint32),('device',C.c_uint32),
              ('subsystem',C.c_uint32),('revision',C.c_uint32),
              ('dedicated_video',C.c_size_t),('dedicated_system',C.c_size_t),
              ('shared_system',C.c_size_t),('luid_low',C.c_uint32),
              ('luid_high',C.c_int32),('flags',C.c_uint32)]


def adapter_record(desc):
    # Remote and software adapters are not evidence of a local Vulkan GPU.
    if desc.flags & 3:return None
    return {'vendor':VENDORS.get(desc.vendor,f'0x{desc.vendor:04x}'),
            'device':desc.description.strip() or f'0x{desc.device:04x}',
            'pciDevice':f'0x{desc.device:04x}',
            'vram':int(desc.dedicated_video),'sharedRam':int(desc.shared_system),
            'source':'DXGI'}


def windows_gpus():
    if os.name!='nt':return []
    # IDXGIFactory1::EnumAdapters1 (slot 12), IDXGIAdapter1::GetDesc1
    # (slot 10), IUnknown::Release (slot 2). Windows HRESULT is signed 32-bit.
    from ctypes import wintypes
    pointer=C.c_void_p
    hr=C.c_int32
    def call(obj,index,result,*types):
        table=C.cast(obj,C.POINTER(C.POINTER(pointer))).contents
        return C.WINFUNCTYPE(result,pointer,*types)(table[index])
    def release(obj):
        if obj:call(obj,2,C.c_uint32)(obj)
    factory=pointer()
    try:
        dll=C.WinDLL('dxgi.dll',winmode=0x800)
        create=dll.CreateDXGIFactory1
        create.argtypes=[pointer,C.POINTER(pointer)]
        create.restype=hr
        iid=(C.c_ubyte*16).from_buffer_copy(uuid.UUID('770aae78-f26f-4dba-a829-253c83d1b387').bytes_le)
        if create(C.byref(iid),C.byref(factory))<0:return []
        out=[]
        enumerate_adapter=call(factory,12,hr,C.c_uint32,C.POINTER(pointer))
        for i in range(64):
            adapter=pointer()
            if enumerate_adapter(factory,i,C.byref(adapter))<0:break
            try:
                desc=AdapterDesc()
                if call(adapter,10,hr,C.POINTER(AdapterDesc))(adapter,C.byref(desc))>=0:
                    record=adapter_record(desc)
                    if record:out.append(record)
            finally:release(adapter)
        return out
    except (OSError,AttributeError,ValueError):
        return []
    finally:release(factory)
