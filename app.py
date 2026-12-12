import io

import streamlit as st
from PIL import Image

import stego

st.set_page_config(page_title="Stego Tool", layout="centered")
st.title("Image Steganography Tool")
st.caption("Hide and reveal messages in the least significant bits of an image.")

tab_hide, tab_extract = st.tabs(["Hide", "Extract"])

with tab_hide:
    cover_file = st.file_uploader("Cover image", type=["png", "jpg", "jpeg"], key="cover")
    message = st.text_area("Secret message", placeholder="Meet at the library at 5")
    password = st.text_input("Password", type="password", key="pw_hide")
    if cover_file:
        cover = Image.open(cover_file)
        cap = stego.capacity_bytes(cover)
        st.caption(f"Capacity: {len(message.encode()):,} of about {cap:,} bytes used")
        if st.button("Hide message") and message:
            try:
                result = stego.embed(cover, message, password or None)
                st.session_state["stego"] = (cover, result)
            except ValueError as e:
                st.error(str(e))
    if "stego" in st.session_state:
        cover, result = st.session_state["stego"]
        c1, c2 = st.columns(2)
        c1.image(cover, caption="Original")
        c2.image(result, caption="With hidden message")
        m1, m2 = st.columns(2)
        m1.metric("PSNR", f"{stego.psnr(cover, result):.1f} dB")
        m2.metric("Pixels changed", f"{stego.pixels_changed_pct(cover, result):.2f}%")
        buf = io.BytesIO()
        result.save(buf, format="PNG")  # PNG is lossless. JPEG would destroy the data.
        st.download_button("Download PNG", buf.getvalue(), "stego.png", "image/png")

with tab_extract:
    stego_file = st.file_uploader("Stego image", type=["png"], key="stego_in")
    pw = st.text_input("Password", type="password", key="pw_extract")
    if stego_file and st.button("Reveal message"):
        try:
            st.success(stego.extract(Image.open(stego_file), pw or None))
        except ValueError as e:
            st.error(str(e))