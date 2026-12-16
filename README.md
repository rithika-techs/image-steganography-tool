# Image Steganography Tool

Hide and extract messages in images using LSB steganography. Built with Python, Pillow, NumPy and Streamlit.

## Screenshots
![Hide message](Hide.png)
![Extract message](Extract.png)

## Run
```
pip install -r requirements.txt
streamlit run app.py
```

## Features
- Hide text in PNG or JPG covers (saved as lossless PNG), with optional password encryption
- Extract messages back out
- PSNR and changed-pixel quality check

## Notes
- Always save stego images as PNG. JPEG compression destroys the hidden bits.
