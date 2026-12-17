"""Signatures for the reference replay: Ed25519 (RFC 8032) and the OpenSSH signature container, standard library alone.

It binds nobody. define.signature of rules-1.toml says what a block must hold; this file does the arithmetic.
check() reads one signature block; sign() makes one for the cases, from a seed, and is used by no reader.
"""
import base64
import hashlib

P = 2 ** 255 - 19
L = 2 ** 252 + 27742317777372353535851937790883648493
D = -121665 * pow(121666, P - 2, P) % P
ROOT = pow(2, (P - 1) // 4, P)
TYPES = ("ssh-ed25519", "sk-ssh-ed25519@openssh.com")


def _x(y, sign):
    if y >= P:
        return None
    x2 = (y * y - 1) * pow(D * y * y + 1, P - 2, P) % P
    if x2 == 0:
        return None if sign else 0
    x = pow(x2, (P + 3) // 8, P)
    if (x * x - x2) % P != 0:
        x = x * ROOT % P
    if (x * x - x2) % P != 0:
        return None
    return P - x if (x & 1) != sign else x


GY = 4 * pow(5, P - 2, P) % P
GX = _x(GY, 0)
G = (GX, GY, 1, GX * GY % P)
ZERO = (0, 1, 1, 0)


def add(a, b):
    x1, y1, z1, t1 = a
    x2, y2, z2, t2 = b
    A, B = (y1 - x1) * (y2 - x2) % P, (y1 + x1) * (y2 + x2) % P
    C, E = 2 * t1 * t2 * D % P, 2 * z1 * z2 % P
    e, f, g, h = B - A, E - C, E + C, B + A
    return (e * f % P, g * h % P, f * g % P, e * h % P)


def mul(s, p):
    q = ZERO
    while s > 0:
        if s & 1:
            q = add(q, p)
        p = add(p, p)
        s >>= 1
    return q


def same(a, b):
    return (a[0] * b[2] - b[0] * a[2]) % P == 0 and (a[1] * b[2] - b[1] * a[2]) % P == 0


def enc(p):
    zi = pow(p[2], P - 2, P)
    x, y = p[0] * zi % P, p[1] * zi % P
    return (y | ((x & 1) << 255)).to_bytes(32, "little")


def dec(b):
    y = int.from_bytes(b, "little")
    x = _x(y & ((1 << 255) - 1), y >> 255)
    return None if x is None else (x, y & ((1 << 255) - 1), 1, x * (y & ((1 << 255) - 1)) % P)


def _secret(seed):
    h = hashlib.sha512(seed).digest()
    return int.from_bytes(h[:32], "little") & ((1 << 254) - 8) | (1 << 254), h[32:]


def public(seed):
    return enc(mul(_secret(seed)[0], G))


def ed_sign(seed, msg):
    a, prefix = _secret(seed)
    A = enc(mul(a, G))
    r = int.from_bytes(hashlib.sha512(prefix + msg).digest(), "little") % L
    R = enc(mul(r, G))
    k = int.from_bytes(hashlib.sha512(R + A + msg).digest(), "little") % L
    return R + ((r + k * a) % L).to_bytes(32, "little")


def ed_verify(pub, msg, sig):
    """Strict: S below the order of the group; the key and R in their one encoding; neither of small order;
    the equation without the cofactor."""
    if len(pub) != 32 or len(sig) != 64:
        return False
    A, R, S = dec(pub), dec(sig[:32]), int.from_bytes(sig[32:], "little")
    if A is None or R is None or S >= L or enc(A) != pub or enc(R) != sig[:32] or same(mul(8, A), ZERO) or same(mul(8, R), ZERO):
        return False
    k = int.from_bytes(hashlib.sha512(sig[:32] + pub + msg).digest(), "little") % L
    return same(mul(S, G), add(R, mul(k, A)))


def s(b):
    return len(b).to_bytes(4, "big") + b


def take(buf):
    n = int.from_bytes(buf[:4], "big")
    if len(buf) < 4 or len(buf) < 4 + n:
        raise ValueError
    return buf[4:4 + n], buf[4 + n:]


def key_text(typ, pub, app=b"ssh:"):
    """The public key as a governing hail writes it."""
    blob = s(typ.encode()) + s(pub) + (s(app) if typ.startswith("sk-") else b"")
    return typ + " " + base64.b64encode(blob).decode()


def key_of(text):
    """(type, 32 key bytes) of a public key as a governing hail writes it: what makes two keys the same key."""
    return full_of(text)[:2]


def full_of(text):
    """(type, 32 key bytes, application) of a public key as a hail writes it; no application for a plain key."""
    typ, _, b64 = text.partition(" ")
    t, rest = take(base64.b64decode(b64))
    pub, rest = take(rest)
    return typ, pub, (take(rest)[0] if typ.startswith("sk-") else None)


def signed_data(namespace, hash_name, frame):
    return b"SSHSIG" + s(namespace) + s(b"") + s(hash_name) + s(hashlib.new(hash_name.decode(), frame).digest())


def sign(seed, namespace, frame, typ="ssh-ed25519", app=b"ssh:", flags=1, counter=7, hash_name=b"sha512", version=1, reserved=b"",
         wrap=70, spoil=None, signed_for=None):
    """The lines of one signature block over the frame. The last arguments make blocks that must not verify;
    signed_for: the namespace the key signs, where the block names another."""
    pub = public(seed)
    data = b"SSHSIG" + s(signed_for or namespace) + s(reserved) + s(hash_name) + s(hashlib.new(hash_name.decode(), frame).digest())
    if typ.startswith("sk-"):
        raw = ed_sign(seed, hashlib.sha256(app).digest() + bytes([flags]) + counter.to_bytes(4, "big") + hashlib.sha256(data).digest())
        key, sig = s(typ.encode()) + s(pub) + s(app), s(typ.encode()) + s(raw) + bytes([flags]) + counter.to_bytes(4, "big")
    else:
        raw = ed_sign(seed, data)
        key, sig = s(typ.encode()) + s(pub), s(typ.encode()) + s(raw)
    if spoil == "small-order-r":                      # R the neutral point, and the number S that then fits the equation
        assert not typ.startswith("sk-")
        a, zero = _secret(seed)[0], enc(ZERO)
        k = int.from_bytes(hashlib.sha512(zero + pub + data).digest(), "little") % L
        sig = s(typ.encode()) + s(zero + (k * a % L).to_bytes(32, "little"))
    if spoil == "s-plus-order":
        big = int.from_bytes(raw[32:], "little") + L
        assert big < 2 ** 256
        sig = sig.replace(raw, raw[:32] + big.to_bytes(32, "little"))
    blob = b"SSHSIG" + version.to_bytes(4, "big") + s(key) + s(namespace) + s(reserved) + s(hash_name) + s(sig)
    if spoil == "trailing":
        blob += b"\x00"
    b64 = base64.b64encode(blob).decode()
    return ["-----BEGIN SSH SIGNATURE-----"] + [b64[i:i + wrap] for i in range(0, len(b64), wrap)] + ["-----END SSH SIGNATURE-----"]


def check(inner, frame):
    """One block's lines between its armor lines, and the bytes of the frame: (type, key bytes, application, namespace)
    where the block holds what define.signature says and its signature is that key's over the frame; else None."""
    try:
        text = "".join(inner)
        blob = base64.b64decode(text, validate=True)
        if base64.b64encode(blob).decode() != text or blob[:6] != b"SSHSIG" or blob[6:10] != (1).to_bytes(4, "big"):
            return None
        key, rest = take(blob[10:])
        namespace, rest = take(rest)
        reserved, rest = take(rest)
        hash_name, rest = take(rest)
        sig, rest = take(rest)
        if rest or reserved or hash_name != b"sha512":
            return None
        typ, k = take(key)
        pub, k = take(k)
        styp, g = take(sig)
        raw, g = take(g)
        if typ.decode("ascii") not in TYPES or styp != typ or len(pub) != 32:
            return None
        data = b"SSHSIG" + s(namespace) + s(reserved) + s(hash_name) + s(hashlib.new(hash_name.decode("ascii"), frame).digest())
        app = None
        if typ.startswith(b"sk-"):
            app, k = take(k)
            if k or len(g) != 5 or not g[0] & 1 or app[:4] != b"ssh:" or not all(0x21 <= c <= 0x7E for c in app[4:]):
                return None
            data = hashlib.sha256(app).digest() + g + hashlib.sha256(data).digest()
        elif k or g:
            return None
        return (typ.decode("ascii"), pub, app, namespace.decode("utf-8")) if ed_verify(pub, data, raw) else None
    except (ValueError, UnicodeDecodeError):
        return None
