import hashlib
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding
_d = hashlib.pbkdf2_hmac('sha1', b'u8DurGE2', b'6BBGizHE', 1000, 32)
KEY, IV = _d[:16], _d[16:]
def dec(b):
    d = Cipher(algorithms.AES(KEY), modes.CBC(IV)).decryptor()
    p = d.update(b) + d.finalize()
    u = padding.PKCS7(128).unpadder(); return u.update(p) + u.finalize()
def enc(b):
    pd = padding.PKCS7(128).padder(); b = pd.update(b) + pd.finalize()
    e = Cipher(algorithms.AES(KEY), modes.CBC(IV)).encryptor(); return e.update(b) + e.finalize()
