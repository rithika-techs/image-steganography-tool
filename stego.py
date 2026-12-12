"""LSB image steganography: embed, extract, PSNR and changed-pixel percentage."""
import base64
import hashlib
import os

import numpy as np
from PIL import Image
from cryptography.fernet import Fernet, InvalidToken

MAGIC = b"STG1"          # marks an image that holds our payload
HEADER_BYTES = 8         # 4 bytes magic + 4 bytes payload length


def _key(password: str, salt: bytes) -> bytes:
    raw = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200_000)
    return base64.urlsafe_b64encode(raw)


def _stream(n: int, password: str | None) -> np.ndarray:
    """Pseudo-random bits that scramble the payload before embedding.

    Scrambled bits look like random noise, so the hidden data shows no
    visible structure.
    """
    seed = int.from_bytes(hashlib.sha256((password or "").encode()).digest()[:8], "big")
    return np.random.default_rng(seed).integers(0, 2, n, dtype=np.uint8)


def _pack(message: str, password: str | None) -> bytes:
    data = message.encode("utf-8")
    if password:
        salt = os.urandom(16)
        data = b"\x01" + salt + Fernet(_key(password, salt)).encrypt(data)
    else:
        data = b"\x00" + data
    return MAGIC + len(data).to_bytes(4, "big") + data


def capacity_bytes(img: Image.Image) -> int:
    """Max payload bytes (before the small header and optional encryption overhead)."""
    w, h = img.size
    return (w * h * 3) // 8 - HEADER_BYTES - 1  # 1 byte for the encryption flag


def embed(img: Image.Image, message: str, password: str | None = None) -> Image.Image:
    """Hide a message in the least significant bit of every RGB value."""
    arr = np.array(img.convert("RGB"), dtype=np.uint8)
    flat = arr.flatten()
    bits = np.unpackbits(np.frombuffer(_pack(message, password), dtype=np.uint8))
    if bits.size > flat.size:
        raise ValueError("Message is too long for this image. Use a bigger image.")
    bits = bits ^ _stream(bits.size, password)
    flat[: bits.size] = (flat[: bits.size] & 0xFE) | bits
    return Image.fromarray(flat.reshape(arr.shape), "RGB")


def extract(img: Image.Image, password: str | None = None) -> str:
    """Read the hidden message back out of an image."""
    flat = np.array(img.convert("RGB"), dtype=np.uint8).flatten()
    key = _stream(flat.size, password)
    header = np.packbits((flat[: HEADER_BYTES * 8] & 1) ^ key[: HEADER_BYTES * 8]).tobytes()
    if header[:4] != MAGIC:
        raise ValueError("No hidden message found, or the password is wrong.")
    length = int.from_bytes(header[4:8], "big")
    end = (HEADER_BYTES + length) * 8
    if length == 0 or end > flat.size:
        raise ValueError("Hidden data looks corrupted.")
    payload = np.packbits(
        (flat[HEADER_BYTES * 8 : end] & 1) ^ key[HEADER_BYTES * 8 : end]
    ).tobytes()
    flag, body = payload[0], payload[1:]
    if flag == 1:
        if not password:
            raise ValueError("This message is password protected.")  # not reached: key mismatch hides it
        try:
            return Fernet(_key(password, body[:16])).decrypt(body[16:]).decode("utf-8")
        except InvalidToken:
            raise ValueError("Wrong password.")
    return body.decode("utf-8")


def psnr(a: Image.Image, b: Image.Image) -> float:
    """Peak signal-to-noise ratio in dB. Above about 50 dB the change is invisible."""
    x = np.array(a.convert("RGB"), dtype=np.float64)
    y = np.array(b.convert("RGB"), dtype=np.float64)
    mse = np.mean((x - y) ** 2)
    return float("inf") if mse == 0 else 10 * np.log10(255**2 / mse)


def pixels_changed_pct(a: Image.Image, b: Image.Image) -> float:
    x = np.array(a.convert("RGB"))
    y = np.array(b.convert("RGB"))
    return float(np.mean(x != y) * 100)