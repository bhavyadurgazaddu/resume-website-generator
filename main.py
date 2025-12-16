# for website creation using langchain and streamlit

import streamlit as st 

import langchain 
from langchain_google_genai import ChatGoogleGenerativeAI
import zipfile

import dotenv 
from dotenv import load_dotenv
load_dotenv()

import os 
os.environ["GOOGLE_API_KEY"]=os.getenv("gemini")

st.set_page_config(page_title="AI website creation",page_icon= "😎")

st.title("🤖 AI WEBSITE GENERATOR")

prompt = st.text_area("📝 Describe your website requirements here")

if st.button("generate"):
    message=[("system","""you are an expert in web development mainly on front end.
              
               So create html ,css and javascripts code for creating a front end based website based on the user prompt.
              
               The output should be in the below format:
              
                --html--
                [html code]
                --html--
              
                --css--
                [css code]
                --css--
              
                --js--
                [java script code]
                --js--
                    """)]
    
    message.append(("user",prompt))
    
    model = ChatGoogleGenerativeAI(model="gemini-2.5-flash")

    response = model.invoke(message)
    
    with open("index.html","w") as file:
        file.write(response.content.split("--html--")[1])
    
    with open("style.css","w") as file:
        file.write(response.content.split("--css--")[1])

    with open("script.js","w") as file:
        file.write(response.content.split("--js--")[1])
    
    with zipfile.ZipFile("website.zip","w") as zip:
        zip.write("index.html")
        zip.write("style.css")
        zip.write("script.js")

    st.download_button("click to download",data = open("website.zip","rb"), file_name = "website.zip")
    st.write("success")