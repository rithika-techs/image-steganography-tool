import numpy as np
from PIL import Image
import stego

rng = np.random.default_rng(1)
x = np.linspace(0, 255, 300)
base = np.stack([np.add.outer(x, x) / 2] * 3, axis=2) + rng.normal(0, 6, (300, 300, 3))
img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))

msg = "Meet at the library at 5"
assert stego.extract(stego.embed(img, msg)) == msg
enc = stego.embed(img, msg, "secret")
assert stego.extract(enc, "secret") == msg
for bad in (None, "wrong"):
    try:
        stego.extract(enc, bad); raise SystemExit("should fail")
    except ValueError as e:
        print("ok:", e)
try:
    stego.extract(img); raise SystemExit("should fail")
except ValueError as e:
    print("ok:", e)
print("PSNR short msg:", round(stego.psnr(img, stego.embed(img, msg)), 1), "dB")
print("all tests passed")