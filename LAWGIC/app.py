from flask import Flask, render_template, request, redirect, url_for, jsonify, session
import os
import subprocess

app = Flask(__name__)
app.secret_key = 'your_secret_key'  
# Configure upload folders
UPLOAD_FOLDER = 'static/input'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
input_txt_path = os.path.join(app.config['UPLOAD_FOLDER'], 'input.txt')

# Function to extract text from PARA tags and save to input.txt (same as before)
def extract_paragraphs_and_save(xml_file):
    import xml.etree.ElementTree as ET
    try:
        tree = ET.parse(xml_file)
        root = tree.getroot()
        paragraphs = []
        for para in root.findall('.//PARA'):
            para_text = ''.join(para.itertext()).strip()
            if para_text:
                para_text = para_text.encode('utf-8', 'ignore').decode('utf-8')
                paragraphs.append(para_text)
        # Save extracted paragraphs to input.txt
        with open(input_txt_path, 'w') as file:
            if not paragraphs:
                file.write('No PARA tags found in the XML file.\n')
            else:
                for para in paragraphs:
                    file.write(para + '\n')
        return paragraphs
    except ET.ParseError as e:
        print(f"Error parsing XML file: {e}")
        return []

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/categorize', methods=['GET', 'POST'])
def categorize():
    if request.method == 'POST':
        if 'file' not in request.files:
            return 'No file part in the request. Please upload a file.', 400
        file = request.files['file']
        if file.filename == '':
            return 'No selected file. Please choose a file to upload.', 400
        if file and file.filename.endswith('.xml'):
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], 'input.xml')
            file.save(file_path)

            # Extract PARA tags and save to input.txt
            extract_paragraphs_and_save(file_path)

            # Run categorize.py to classify the case
            result = subprocess.run(['python', 'categorize.py'], capture_output=True, text=True)
            case_type = result.stdout.strip()  # Capture the output from categorize.py

            # Store the result in the session
            session['classification_result'] = case_type

            return render_template('index2.html', case_type=case_type)
        else:
            return 'Invalid file format. Please upload an XML file.', 400
    return render_template('index2.html')


@app.route('/get_classification_result', methods=['GET'])
def get_classification_result():
    case_type = session.get('classification_result', 'No classification available')
    return jsonify({'classification': case_type})


@app.route('/summary', methods=['GET', 'POST'])
def summary():
    if request.method == 'POST':
        if 'file' not in request.files:
            return 'No file part in the request. Please upload a file.', 400
        file = request.files['file']
        if file.filename == '':
            return 'No selected file. Please choose a file to upload.', 400
        if file and file.filename.endswith('.xml'):
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], 'input.xml')
            file.save(file_path)

            # Run summary.py to generate the case summary
            result = subprocess.run(['python', 'summary.py'], capture_output=True, text=True)
            case_summary = result.stdout.strip()  # Capture the output from summary.py

            return render_template('index3.html', summary=case_summary)
        else:
            return 'Invalid file format. Please upload an XML file.', 400
    return render_template('index3.html')



if __name__ == '__main__':
    app.run(debug=True)
