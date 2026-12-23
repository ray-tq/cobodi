"""Local paths and OS-bound secrets. Portable backups use separate passphrases."""
import base64
import ctypes
import os
from pathlib import Path
import sys
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


def profile():
    if os.getenv("LOCALAPPDATA"):
        return Path(os.environ["LOCALAPPDATA"])/"CoachBODI"
    if sys.platform=="darwin":
        return Path.home()/"Library"/"Application Support"/"CoachBODI"
    return Path(os.getenv("XDG_DATA_HOME",str(Path.home()/".local/share")))/"CoachBODI"


def vault_name():
    return "coros.keychain" if sys.platform=="darwin" else "coros.dpapi"


def keychain():
    # Select Apple's backend explicitly. Never use a fallback plugin.
    from keyring.backends.macOS import Keyring
    return Keyring()


def apple(data,decrypt):
    service="app.cobodi.local.v1"
    user="vault-master"
    header=b"COBODI-MAC-1"
    if decrypt and not data.startswith(header):
        raise ValueError()
    store=keychain()
    saved=store.get_password(service,user)
    if saved is None:
        if decrypt:
            raise ValueError()
        saved=base64.b64encode(AESGCM.generate_key(bit_length=256)).decode()
        store.set_password(service,user,saved)
        if store.get_password(service,user)!=saved:
            raise ValueError()
    cipher=AESGCM(base64.b64decode(saved,validate=True))
    if decrypt:
        payload=data[len(header):]
        return cipher.decrypt(payload[:12],payload[12:],header)
    nonce=os.urandom(12)
    return header+nonce+cipher.encrypt(nonce,data,header)


class Blob(ctypes.Structure):
    _fields_=[("size",ctypes.c_uint32),("ptr",ctypes.c_void_p)]


def protect(data,decrypt=False):
    if sys.platform=="darwin":
        try:
            return apple(data,decrypt)
        except Exception:
            raise OSError("Keychain unavailable or invalid envelope") from None
    if sys.platform!="win32" or not hasattr(ctypes,"windll"):
        raise OSError("secure storage unavailable")
    buf=ctypes.create_string_buffer(data)
    src=Blob(len(data),ctypes.addressof(buf))
    dst=Blob()
    dll=ctypes.windll.crypt32
    fn=dll.CryptUnprotectData if decrypt else dll.CryptProtectData
    if not fn(ctypes.byref(src),None,None,None,None,1,ctypes.byref(dst)):
        raise OSError("vault unavailable")
    try:
        return ctypes.string_at(dst.ptr,dst.size)
    finally:
        ctypes.windll.kernel32.LocalFree(ctypes.c_void_p(dst.ptr))
