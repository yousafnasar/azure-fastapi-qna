from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
import requests
import logging
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
app = FastAPI()

# Logging config
logging.basicConfig(level=logging.INFO)

# Azure QnA Endpoint and Key from environment
AZURE_ENDPOINT = os.getenv("AZURE_ENDPOINT")
PROJECT_NAME = os.getenv("PROJECT_NAME", "yousafQS")
DEPLOYMENT_NAME = os.getenv("DEPLOYMENT_NAME", "production")
API_VERSION = os.getenv("API_VERSION", "2021-10-01")
API_KEY = os.getenv("AZURE_API_KEY")

# HTML template for web UI
HTML_FORM = """
<!DOCTYPE html>
<html>
<head>
    <title> QnA Demo</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; }
        .container { max-width: 800px; margin: 0 auto; }
        .form-group { margin: 20px 0; }
        input[type="text"] { width: 100%; padding: 10px; }
        button { padding: 10px 20px; background: #0078d4; color: white; border: none; }
        .answer { margin-top: 20px; padding: 15px; background: #f0f8ff; border-left: 4px solid #0078d4; }
    </style>
</head>
<body>
    <div class="container">
        <h1>Azure QnA Assistant</h1>
        <form method="get" action="/query">
            <div class="form-group">
                <input type="text" name="question" placeholder="Ask about networking, Azure, or technology..." size="50">
            </div>
            <button type="submit">Get Answer</button>
        </form>
        <div id="answer" class="answer" style="display: none;"></div>
    </div>
    <script>
        const urlParams = new URLSearchParams(window.location.search);
        const question = urlParams.get('question');
        const answerDiv = document.getElementById('answer');
        
        if (question) {
            fetch(`/query?question=${encodeURIComponent(question)}`)
                .then(response => response.json())
                .then(data => {
                    answerDiv.textContent = data.answer || "No answer found.";
                    answerDiv.style.display = 'block';
                });
        }
    </script>
</body>
</html>
"""

@app.get("/", response_class=HTMLResponse)
async def index():
    return HTML_FORM

@app.get("/query")
async def query_azure_qna(request: Request):
    try:
        question = request.query_params.get("question")
        if not question:
            raise HTTPException(status_code=400, detail="Missing 'question' parameter")
        
        url = f"{AZURE_ENDPOINT}/language/:query-knowledgebases?projectName={PROJECT_NAME}&api-version={API_VERSION}&deploymentName={DEPLOYMENT_NAME}"
        
        headers = {
            "Ocp-Apim-Subscription-Key": API_KEY,
            "Content-Type": "application/json"
        }
        
        payload = {
            "top": 3,
            "question": question,
            "includeUnstructuredSources": True,
            "confidenceScoreThreshold": 0.2,
            "answerSpanRequest": {
                "enable": True,
                "topAnswersWithSpan": 1,
                "confidenceScoreThreshold": 0.2
            }
        }
        
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        data = response.json()
        
        if "answers" in data and len(data["answers"]) > 0:
            top_answer = data["answers"][0]["answer"]
            confidence = data["answers"][0].get("confidenceScore", 0)
            logging.info(f"Question: {question} | Answer: {top_answer} | Confidence: {confidence}")
            return {"question": question, "answer": top_answer, "confidence": confidence}
        else:
            return {"question": question, "answer": "No answer found.", "confidence": 0}
    
    except requests.exceptions.RequestException as e:
        logging.error(f"Request failed: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get response from Azure QnA API: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)