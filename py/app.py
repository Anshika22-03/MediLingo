import os
from flask import Flask, render_template, request
from transformers import pipeline
from googletrans import Translator
from PyPDF2 import PdfReader
import docx

# Initialize
summarizer = pipeline("summarization", model="sshleifer/distilbart-cnn-12-6")
translator = Translator()

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'

def extract_text_from_file(filepath):
    if filepath.endswith(".txt"):
        with open(filepath, "r", encoding="utf-8") as f:
            return f.read()
    elif filepath.endswith(".pdf"):
        text = ""
        reader = PdfReader(filepath)
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text
    elif filepath.endswith(".docx"):
        doc = docx.Document(filepath)
        return "\n".join([p.text for p in doc.paragraphs])
    else:
        return ""

@app.route("/", methods=["GET", "POST"])
def index():
    summary_en = summary_hi = summary_pa = ""
    if request.method == "POST":
        if "file" not in request.files:
            return "No file part"
        file = request.files["file"]
        if file.filename == "":
            return "No selected file"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
        file.save(filepath)

        # Extract text
        report = extract_text_from_file(filepath)
        if not report.strip():
            return "Could not read text from file"

        # Summarize (truncate if very long)
        report = report[:2000]  # prevent model from choking
        sum_text = summarizer(report, max_length=80, min_length=20, do_sample=False)
        summary_en = sum_text[0]["summary_text"]

        # Translate
        summary_hi = translator.translate(summary_en, dest='hi').text
        summary_pa = translator.translate(summary_en, dest='pa').text

    return render_template("index.html",
                           summary_en=summary_en,
                           summary_hi=summary_hi,
                           summary_pa=summary_pa)

if __name__ == "__main__":
    app.run(debug=True)
