import streamlit as st
import requests
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="Azure QnA Assistant",
    page_icon="🧠",
    layout="centered",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem !important;
        color: #0078d4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .answer-box {
        background-color: #f0f8ff;
        border-left: 5px solid #0078d4;
        padding: 1.5rem;
        border-radius: 0.5rem;
        margin-top: 1.5rem;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .question-input {
        padding: 1rem !important;
        border-radius: 0.5rem !important;
        border: 2px solid #0078d4 !important;
        font-size: 1.1rem !important;
    }
    .example-btn {
        background-color: #e3f2fd !important;
        color: #0078d4 !important;
        border: 1px solid #0078d4 !important;
        border-radius: 20px !important;
        padding: 0.5rem 1rem !important;
        margin: 0.25rem !important;
    }
    .confidence-score {
        font-size: 0.9rem;
        color: #666;
        margin-top: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown("<h1 class='main-header'>🧠 Azure QnA Assistant</h1>", unsafe_allow_html=True)
st.markdown("Ask questions about networking, Azure, or technology!")

# API configuration
API_URL = os.getenv("FASTAPI_URL", "http://127.0.0.1:8000/query")
API_KEY = os.getenv("AZURE_API_KEY")

# Sidebar with examples
st.sidebar.markdown("### 💡 Example Questions")
example_questions = [
    "What is MPLS in networking?",
    "How does GPON technology work?",
    "What are the main components of a telecom network?",
    "Explain the difference between MSAN and OLT",
    "What is the purpose of BRAS in broadband networks?",
    "How does IPRAN work in mobile networks?"
]

for question in example_questions:
    st.sidebar.button(question, key=f"sidebar_{question}", 
                     on_click=lambda q=question: st.session_state.update(question_input=q))

# Main input section
st.markdown("### Ask Your Question")
question = st.text_input(
    "Enter your question:",
    placeholder="What is MPLS in networking?",
    key="question_input",
    label_visibility="collapsed"
)

# Ask button
if st.button("Get Answer", key="ask_button", use_container_width=True):
    if question:
        with st.spinner("Thinking..."):
            try:
                # Make request to FastAPI backend
                params = {"question": question}
                headers = {"Ocp-Apim-Subscription-Key": API_KEY} if API_KEY else {}
                response = requests.get(API_URL, params=params, headers=headers)
                
                if response.status_code == 200:
                    data = response.json()
                    answer = data.get("answer", "No answer found.")
                    confidence = data.get("confidence", 0)
                    
                    # Display answer
                    st.markdown(f"""
                    <div class="answer-box">
                        <h4>Answer:</h4>
                        <p>{answer}</p>
                        <div class="confidence-score">Confidence: {confidence:.1%}</div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Add to history
                    if "history" not in st.session_state:
                        st.session_state.history = []
                    st.session_state.history.append({"question": question, "answer": answer})
                    
                else:
                    st.error(f"Error: {response.status_code} - {response.text}")
                    
            except Exception as e:
                st.error(f"An error occurred: {str(e)}")
    else:
        st.warning("Please enter a question first!")

# History section
if "history" in st.session_state and st.session_state.history:
    st.markdown("### 📝 Question History")
    for i, item in enumerate(reversed(st.session_state.history[-5:])):
        with st.expander(f"Q: {item['question']}"):
            st.markdown(f"**A:** {item['answer']}")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666;'>
    Built with Streamlit + FastAPI + Azure Cognitive Services<br>
    <a href='https://github.com/yourusername/project' target='_blank'>GitHub</a> | 
    <a href='https://linkedin.com/in/yourprofile' target='_blank'>LinkedIn</a>
</div>
""", unsafe_allow_html=True)