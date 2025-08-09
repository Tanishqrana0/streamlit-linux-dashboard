import streamlit as st
import subprocess
import os
import paramiko
import pywhatkit
import psutil
from twilio.rest import Client
import numpy as np
import cv2
from bs4 import BeautifulSoup
import requests
from fpdf import FPDF
import urllib3
from collections import Counter
from pathlib import Path
import matplotlib.pyplot as plt
import shutil
import gradio as gr
from googlesearch import search
import google.generativeai as genai
import time

# Suppress warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# === Gemini API Configuration ===
GEMINI_API_KEY = "YOUR_API_KEY"
if not GEMINI_API_KEY or GEMINI_API_KEY == "YOUR_GEMINI_API_KEY":
    st.error("❌ Please set your Gemini API key in the code or Streamlit secrets.")
    st.stop()

# Configure Gemini client
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-1.5-flash")

def code_to_story(code, language):
    if not code.strip():
        return "⚠ Please enter some code."
    try:
        prompt = f"""
You are a storyteller who loves explaining code in an engaging and fun way.
Explain the following code as a story in {language}.
Be creative, clear, and preserve the meaning of the code.

Code:
{code}
"""
        response = model.generate_content(prompt)
        return response.text if hasattr(response, "text") else "⚠ No response text received."
    except Exception as e:
        return f"❌ Error: {str(e)}"

# Sidebar Navigation
st.sidebar.title("📂 Menu Navigation")
page = st.sidebar.selectbox("Choose a Category", [
    "WhatsApp Automation",
    "Email Sender",
    "Twilio Call",
    "System RAM Info",
    "Random Art",
    "Web Scraper",
    "Instagram Story",
    "Face Swap",
    "SMS Sender",
    "Google Search",
    "Anonymous WhatsApp Message",
    "Linux Tasks",
    "SSH Remote Executor",
    "Secure File Manager",
    "Code Storyteller"
])

st.title("🔧 Menu Base + Linux Dashboard")

# WhatsApp Automation
if page == "WhatsApp Automation":
    st.header("📲 Send WhatsApp Message")
    phone = st.text_input("Recipient Phone Number", "+91")
    message = st.text_input("Message", "Hello")
    hour = st.number_input("Hour (24H format)", 0, 23, 12)
    minute = st.number_input("Minute", 0, 59, 0)
    if st.button("Send Message"):
        try:
            pywhatkit.sendwhatmsg(phone, message, int(hour), int(minute))
            st.success("Message scheduled!")
        except Exception as e:
            st.error(f"Failed to send message: {e}")

# Email Sender
elif page == "Email Sender":
    st.header("📧 Send Email")
    sender = st.text_input("Sender Email")
    password = st.text_input("Email Password", type="password")
    subject = st.text_input("Subject")
    body = st.text_area("Email Body")
    receiver = st.text_input("Receiver Email")
    if st.button("Send Email"):
        try:
            pywhatkit.send_mail(sender, password, subject, body, receiver)
            st.success("✅ Email sent successfully!")
        except Exception as e:
            st.error(f"❌ Failed to send email: {e}")

# Twilio Call
elif page == "Twilio Call":
    st.header("📞 Make a Call with Twilio")
    sid = st.text_input("TWILIO ACCOUNT SID")
    token = st.text_input("TWILIO ACCOUNT TOKEN", type="password")
    from_num = st.text_input("TWILIO NUMBER")
    to_num = st.text_input("Recipient Number")
    if st.button("Call Now"):
        try:
            client = Client(sid, token)
            call = client.calls.create(
                url="http://demo.twilio.com/docs/classic.mp3",
                from_=from_num,
                to=to_num
            )
            st.success(f"Call placed! SID: {call.sid}")
        except Exception as e:
            st.error(f"Call failed: {e}")

# System RAM Info
elif page == "System RAM Info":
    st.header("💻 System Memory Information")
    mem = psutil.virtual_memory()
    st.write(f"Total RAM: {mem.total / (1024 ** 3):.2f} GB")
    st.write(f"Available RAM: {mem.available / (1024 ** 3):.2f} GB")
    st.write(f"Used RAM: {mem.used / (1024 ** 3):.2f} GB")
    st.write(f"RAM Usage: {mem.percent}%")

# Random Art
elif page == "Random Art":
    st.header("🎨 Random Art Generator")
    img = np.zeros((500, 500, 3), dtype=np.uint8)
    for _ in range(100):
        center = np.random.randint(0, 500, size=(2,))
        radius = np.random.randint(10, 50)
        color = np.random.randint(0, 255, size=(3,)).tolist()
        cv2.circle(img, tuple(center), radius, color, -1)
    st.image(img, channels="BGR", caption="Random Circles")

# Web Scraper
elif page == "Web Scraper":
    st.header("🌐 Web Scraper to PDF")
    url = st.text_input("Enter Website URL")
    if st.button("Scrape Website and Generate PDF"):
        if not url:
            st.warning("⚠ Please enter a valid website URL.")
        else:
            try:
                response = requests.get(url, timeout=10)
                soup = BeautifulSoup(response.content, "html.parser")
                title = soup.title.string.strip() if soup.title else "No Title"
                body_text = soup.get_text(separator="\n", strip=True)
                links = [link.get("href") for link in soup.find_all("a", href=True)]
                links_text = "\n".join(links)

                pdf = FPDF()
                pdf.add_page()
                pdf.set_font("Arial", size=12)
                pdf.multi_cell(0, 10, f"Website: {url}\n\nTitle: {title}\n\n--- Page Text ---\n{body_text[:8000]}\n\n--- Links ---\n{links_text[:3000]}")
                pdf_path = f"scraped_{int(time.time())}.pdf"
                pdf.output(pdf_path)

                with open(pdf_path, "rb") as file:
                    st.download_button("📥 Download PDF", file, file_name=pdf_path)
                st.success("✅ Scraped and PDF Generated Successfully!")
            except Exception as e:
                st.error(f"🛑 Error: {e}")

# Instagram Story
elif page == "Instagram Story":
    st.header("📸 Upload Instagram Photo")
    ig_user = st.text_input("Instagram Username")
    ig_pass = st.text_input("Instagram Password", type="password")
    caption = st.text_input("Photo Caption", "Hello from Python!")
    uploaded_file = st.file_uploader("Upload Image", type=["png", "jpg", "jpeg"])
    if st.button("Upload to Instagram"):
        if uploaded_file is not None:
            with open("temp_upload.jpg", "wb") as f:
                f.write(uploaded_file.getbuffer())
            try:
                from instagrapi import Client
                cl = Client()
                cl.login(ig_user, ig_pass)
                cl.photo_upload("temp_upload.jpg", caption)
                st.success("Photo uploaded successfully!")
            except Exception as e:
                st.error(f"Instagram Upload Failed: {e}")
        else:
            st.warning("Please upload an image before uploading.")

#Face Swap
elif page == "Face Swap":
    st.header("🔄 Face Swap Tool")

    uploaded_img1 = st.file_uploader("Upload First Face Image", type=["jpg", "jpeg", "png"])
    uploaded_img2 = st.file_uploader("Upload Second Face Image", type=["jpg", "jpeg", "png"])

    if uploaded_img1 and uploaded_img2:
        # Read both images as arrays
        img1 = cv2.imdecode(np.frombuffer(uploaded_img1.read(), np.uint8), cv2.IMREAD_COLOR)
        img2 = cv2.imdecode(np.frombuffer(uploaded_img2.read(), np.uint8), cv2.IMREAD_COLOR)

        # Load Haar cascade
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

        def detect_face(img):
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5)
            if len(faces) == 0:
                return None, None
            x, y, w, h = faces[0]
            face_region = img[y:y+h, x:x+w]
            return face_region, (x, y, w, h)

        # Detect faces
        face1, coords1 = detect_face(img1)
        face2, coords2 = detect_face(img2)

        if face1 is None or face2 is None:
            st.error("❌ Could not detect face in one or both images.")
        else:
            # Resize faces to match
            face2_resized = cv2.resize(face2, (coords1[2], coords1[3]))
            face1_resized = cv2.resize(face1, (coords2[2], coords2[3]))

            # Swap faces
            img1_result = img1.copy()
            img2_result = img2.copy()

            x1, y1, w1, h1 = coords1
            x2, y2, w2, h2 = coords2

            img1_result[y1:y1+h1, x1:x1+w1] = face2_resized
            img2_result[y2:y2+h2, x2:x2+w2] = face1_resized

            # Show swapped results
            st.image(cv2.cvtColor(img1_result, cv2.COLOR_BGR2RGB), caption="Image 1 with Face 2")
            st.image(cv2.cvtColor(img2_result, cv2.COLOR_BGR2RGB), caption="Image 2 with Face 1")

# Anonymous WhatsApp Message
elif page == "Anonymous WhatsApp Message":
    st.header("📤 Send Anonymous WhatsApp Message")

    acc_sid = st.text_input("TWILIO ACCOUNT SID")
    auth_token = st.text_input("TWILIO AUTH TOKEN", type="password")
    from_whatsapp = st.text_input(
        "Twilio Sandbox WhatsApp Number",
        value="whatsapp:+14155238886"  
    )
    to_whatsapp = st.text_input(
        "Recipient WhatsApp Number",
        value="whatsapp:+91"      )
    msg = st.text_area("Message", "Hello from WhatsApp via Twilio!")

    if st.button("Send WhatsApp Message"):
        if not acc_sid or not auth_token or not from_whatsapp or not to_whatsapp or not msg:
            st.warning("⚠ Please fill in all fields before sending.")
        else:
            try:
                client = Client(acc_sid, auth_token)
                message = client.messages.create(
                    from_=from_whatsapp,
                    body=msg,
                    to=to_whatsapp
                )
                st.success(f"✅ Message sent! SID: {message.sid}")
            except Exception as e:
                st.error(f"❌ Failed to send message: {e}")

# SMS Sender
elif page == "SMS Sender":
    st.header("📩 Send SMS via Twilio")
    sms_sid = st.text_input("TWILIO ACCOUNT SID")
    sms_token = st.text_input("TWILIO ACCOUNT TOKEN", type="password")
    from_sms = st.text_input("Sender Number (Twilio)", value="+16812215243")
    to_sms = st.text_input("Receiver Number", value="+91XXXXXXXXXX")
    sms_body = st.text_area("SMS Message", "Hello from Twilio SMS!")

    if st.button("Send SMS"):
        try:
            sms_client = Client(sms_sid, sms_token)
            sms_msg = sms_client.messages.create(
                body=sms_body,
                from_=from_sms,
                to=to_sms
            )
            st.success(f"✅ SMS sent! SID: {sms_msg.sid}")
        except Exception as e:
            st.error(f"❌ SMS failed: {e}")

# Google Search
elif page == "Google Search":
    st.header("🔍 Google Search Tool")
    query = st.text_input("Enter your search query")
    num_results = st.slider("Number of results", 1, 20, 10)

    if st.button("Search"):
        if not query.strip():
            st.warning("⚠ Please enter a search term.")
        else:
            try:
                results = list(search(query, num_results=num_results))
                if results:
                    st.success(f"Found {len(results)} results:")
                    for i, url in enumerate(results, 1):
                        st.markdown(f"**{i}.** [{url}]({url})")
                else:
                    st.info("No results found.")
            except Exception as e:
                st.error(f"❌ Error: {e}")

# Linux Tasks
elif page == "Linux Tasks":
    st.title("✏️ Linux Tasks")

    def linkedin_button(url, text):
        st.markdown(f"""
        <a href="{url}" target="_blank">
            <button style="
                background-color:#0A66C2;
                color:white;
                padding:8px 16px;
                border:none;
                border-radius:4px;
                font-size:14px;
                cursor:pointer;
                margin-top:5px;
            ">
            🔗 {text}
            </button>
        </a>
        """, unsafe_allow_html=True)

    st.markdown("**1. Blog: Companies Using Linux**")
    linkedin_button("https://www.linkedin.com/posts/tanishq-rana-931425295_linux-opensource-technology-activity-7359660199453818881-E3in", "View Post on LinkedIn")

    st.markdown("**2. Linux GUI Programs & Underlying Commands**")
    linkedin_button("https://www.linkedin.com/posts/tanishq-rana-931425295_linux-opensource-terminal-activity-7359667263194525697-zRnN", "View Post on LinkedIn")

    st.markdown("**3. Change the Logo or Icon of Any Program in Linux**")
    linkedin_button("https://www.linkedin.com/posts/tanishq-rana-931425295_linux-customization-opensource-activity-7359680517786472448-L0-a", "View Post on LinkedIn")

    st.markdown("**4. Send Email, WhatsApp, Tweet, SMS from Linux Terminal**")
    linkedin_button("https://www.linkedin.com/posts/tanishq-rana-931425295_automate-messaging-from-your-linux-terminal-activity-7349010762025033731-fJbU", "View Post on LinkedIn")

    st.markdown("**5. Add More Terminals and GUI Interfaces in Linux**")
    linkedin_button("https://www.linkedin.com/posts/tanishq-rana-931425295_linux-filemanager-nautilus-activity-7348280680830631937-3H_K", "View Post on LinkedIn")

# SSH Remote Executor
elif page == "SSH Remote Executor":
    st.header("🔑 SSH Remote Command Executor")
    ssh_host = st.text_input("Host (IP or domain)")
    ssh_user = st.text_input("Username")
    ssh_pass = st.text_input("Password", type="password")
    ssh_command = st.text_area("Command to Execute", "ls -l")
    if st.button("Execute Command"):
        if not all([ssh_host, ssh_user, ssh_pass, ssh_command]):
            st.warning("⚠ Please fill all fields.")
        else:
            try:
                client = paramiko.SSHClient()
                client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
                client.connect(ssh_host, username=ssh_user, password=ssh_pass)
                stdin, stdout, stderr = client.exec_command(ssh_command)
                st.code(stdout.read().decode())
                error_output = stderr.read().decode()
                if error_output:
                    st.error(error_output)
                client.close()
            except Exception as e:
                st.error(f"❌ SSH Connection Failed: {e}")

# Secure File Manager
elif page == "Secure File Manager":
    st.header("📂 Secure File Manager")
    uploaded_file = st.file_uploader("Upload a File")
    if uploaded_file:
        save_path = Path("secure_files") / uploaded_file.name
        save_path.parent.mkdir(exist_ok=True)
        with open(save_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        st.success(f"✅ File saved to {save_path}")

    base_dir = Path("secure_files")
    if base_dir.exists():
        files = list(base_dir.iterdir())
        if files:
            selected_file = st.selectbox("Select a file", files)
            if st.button("Download File"):
                with open(selected_file, "rb") as f:
                    st.download_button(
                        label="📥 Download",
                        data=f,
                        file_name=selected_file.name
                    )
            if st.button("Delete File"):
                selected_file.unlink()
                st.success("🗑 File deleted successfully!")
        else:
            st.info("📂 No files found.")
    else:
        st.info("📂 No secure file directory yet.")

# Code Storyteller
elif page == "Code Storyteller":
    st.header("📖 Code Storyteller with Gemini AI")
    code_input = st.text_area("Paste your code here")
    language = st.text_input("Language for Storytelling (e.g., English, Hindi)", "English")
    if st.button("Generate Story"):
        story = code_to_story(code_input, language)
        st.write(story)
