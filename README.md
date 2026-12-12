# Image Steganography Tool

Hide, extract and visualize LSB steganography in images. Built with Python, Pillow, NumPy and Streamlit.

## Run
```
pip install -r requirements.txt
streamlit run app.py
```

## Features
- Hide text in PNG or JPG covers (saved as lossless PNG), with optional password encryption
- Extract messages back out
- Bit-plane viewer
- PSNR and changed-pixel quality check
- Two-image comparison with a changed-pixels map

## Notes
- Always save stego images as PNG. JPEG compression destroys the hidden bits.