from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import PyPDF2
import google.generativeai as genai
import os

app = Flask(__name__)
CORS(app)

# Replace with your actual Gemini API Key
GOOGLE_API_KEY = "YOUR_API_KEY_HERE"
genai.configure(api_key= "AIzaSyDolcNTSV9OC9jMjEgCbJioyxB5T_yaECY")

# Using Gemini 1.5 Flash for fast, accurate text analysis
model = genai.GenerativeModel('gemini-2.5-flash')

def extract_text_from_pdf(pdf_file):
    text = ""
    try:
        reader = PyPDF2.PdfReader(pdf_file)
        for page in reader.pages:
            text += page.extract_text() + "\n"
    except Exception as e:
        return None
    return text

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analyze-resume', methods=['POST'])
def analyze_resume():
    if 'resume' not in request.files:
        return jsonify({"error": "No file part"}), 400

    file = request.files['resume']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400

    if file and file.filename.endswith('.pdf'):
        resume_text = extract_text_from_pdf(file)

        if not resume_text or len(resume_text.strip()) < 50:
            return jsonify({"error": "Could not read text from the PDF. Is it an image-based PDF?"}), 400

        # The AI Prompt determining the logic
        prompt = f"""
        You are an expert tech recruiter and salary estimator with access to the latest market data.
        I am going to provide you with text extracted from a document.

        Task 1: Determine if this text is a resume/CV. If it is clearly a grocery list, a random article, or gibberish, you MUST reply with EXACTLY the phrase: "REJECTED: Not a valid resume."
        Task 2: If it IS a resume, analyze the candidate's skills, experience level, and inferred job title.
        Task 3: Based on current industry standards in the Indian job market, provide an estimated realistic salary range in Indian Rupees (INR).

        Format your response clearly:
        - Job Title Inferred:
        - Experience Level:
        - Key Skills Found:
        - Estimated Salary Range:

        Here is the document text:
        ---
        {resume_text}
        """

        try:
            response = model.generate_content(prompt)
            result_text = response.text

            # Handle the rejection condition
            if "REJECTED" in result_text:
                return jsonify({"status": "rejected", "message": "The uploaded document does not appear to be a resume. Please upload a valid CV."})

            return jsonify({"status": "success", "data": result_text})

        except Exception as e:
            return jsonify({"error": str(e)}), 500
    else:
        return jsonify({"error": "Only PDF files are supported right now."}), 400

if __name__ == '__main__':
    app.run(debug=True, port=5000)