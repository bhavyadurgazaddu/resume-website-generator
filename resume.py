# -------------------------------------------------
# Resume to Professional Website Generator
# LangChain + Gemini + Streamlit
# -------------------------------------------------

import streamlit as st
import zipfile
import os
import re

from dotenv import load_dotenv
from pypdf import PdfReader
from langchain_google_genai import ChatGoogleGenerativeAI
import streamlit.components.v1 as components

# -------------------------------------------------
# Load environment variables
# -------------------------------------------------
load_dotenv()
os.environ["GOOGLE_API_KEY"] = os.getenv("gemini")

# -------------------------------------------------
# Streamlit UI
# -------------------------------------------------
st.set_page_config(
    page_title="AI Resume Website Generator",
    page_icon="🌐",
    layout="wide"
)

st.title("📄➡️🌐 AI Resume to Website Generator")
st.caption("Upload your resume PDF and get a professional portfolio website instantly")

uploaded_file = st.file_uploader(
    "Upload Resume (PDF only)",
    type=["pdf"]
)

theme = st.selectbox(
    "🎨 Choose Theme Style",
    ["Professional", "Colorful", "Dark"]
)

generate_btn = st.button("🚀 Generate Website")

# -------------------------------------------------
# PDF Text Extraction
# -------------------------------------------------
def extract_pdf_text(pdf_file):
    reader = PdfReader(pdf_file)
    text = ""
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text
    return text

# -------------------------------------------------
# Extract AI Sections Safely
# -------------------------------------------------
def extract_section(content, tag):
    pattern = rf"--{tag}--(.*?)--{tag}--"
    match = re.search(pattern, content, re.DOTALL)
    return match.group(1).strip() if match else ""

# -------------------------------------------------
# Main Logic
# -------------------------------------------------
if generate_btn:

    if not uploaded_file:
        st.warning("⚠️ Please upload a resume PDF")
        st.stop()

    with st.spinner("📄 Reading resume..."):
        resume_text = extract_pdf_text(uploaded_file)

    # -------------------------------------------------
    # STRONG DESIGN PROMPT
    # -------------------------------------------------
    system_prompt = f"""
You are a SENIOR FRONTEND ENGINEER and UI DESIGNER.

Build a HIGH-END, PROFESSIONAL, COLORFUL personal portfolio website
using the resume content.

THEME: {theme}

DESIGN SYSTEM (STRICT):
- Modern premium UI
- Indigo/Purple gradient accents
- Clean neutral background
- Professional typography (Inter / Poppins / system-ui)
- 8px spacing system
- Rounded cards with soft shadows
- Subtle hover animations

LAYOUT RULES:
- Hero section with gradient background
- Large name + role
- CTA button (Contact / Hire Me)
- Skills as colorful pill badges
- Experience & projects in cards or timeline
- Contact section with icons

TECHNICAL RULES:
- HTML must contain ONLY BODY content
- DO NOT include <html>, <head>, <body>
- CSS must be production-ready
- JS optional (light animations)
- Fully responsive (mobile-first)
- Use Flexbox/Grid

MANDATORY SECTIONS:
1. Hero
2. About
3. Skills
4. Experience
5. Projects (if available)
6. Contact

OUTPUT FORMAT ONLY (NO EXTRA TEXT):

--html--
[HTML BODY CONTENT ONLY]
--html--

--css--
[PROFESSIONAL CSS]
--css--

--js--
[OPTIONAL JS]
--js--
"""

    messages = [
        ("system", system_prompt),
        ("user", resume_text)
    ]

    model = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        temperature=0.35
    )

    with st.spinner("🤖 Generating professional website..."):
        response = model.invoke(messages)

    content = response.content

    html = extract_section(content, "html")
    css = extract_section(content, "css")
    js = extract_section(content, "js")

    if not html or not css:
        st.error("❌ AI output formatting issue. Please try again.")
        st.stop()

    # -------------------------------------------------
    # Save Production Files
    # -------------------------------------------------
    final_html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Portfolio</title>
<link rel="stylesheet" href="style.css">
</head>
<body>
{html}
<script src="script.js"></script>
</body>
</html>
"""

    with open("index.html", "w", encoding="utf-8") as f:
        f.write(final_html)

    with open("style.css", "w", encoding="utf-8") as f:
        f.write(css)

    with open("script.js", "w", encoding="utf-8") as f:
        f.write(js)

    # -------------------------------------------------
    # ZIP Export
    # -------------------------------------------------
    with zipfile.ZipFile("website.zip", "w") as zipf:
        zipf.write("index.html")
        zipf.write("style.css")
        zipf.write("script.js")

    st.success("✅ Website generated successfully!")

    st.download_button(
        "⬇️ Download Website ZIP",
        data=open("website.zip", "rb"),
        file_name="resume_portfolio_website.zip"
    )

    # -------------------------------------------------
    # LIVE PREVIEW
    # -------------------------------------------------
    st.subheader("🌐 Live Website Preview")

    preview_html = f"""
<!DOCTYPE html>
<html>
<head>
<style>
{css}
</style>
</head>
<body>
{html}
<script>
{js}
</script>
</body>
</html>
"""

    components.html(preview_html, height=900, scrolling=True)
