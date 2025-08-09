import os
import xml.etree.ElementTree as ET
from transformers import T5Tokenizer, T5ForConditionalGeneration
import re

# File paths
input_xml_path = 'static/input/input.xml'
output_summary_path = 'static/input/input_summary.txt'

# Paths to load the model and tokenizer
model_save_path = r'D:\infocon_internship_activity\final_work\ai_model_final\summary_model'
tokenizer_save_path = r'D:\infocon_internship_activity\final_work\ai_model_final\summary_model_tokenizer'

# Load the T5 tokenizer and model from local directory
tokenizer = T5Tokenizer.from_pretrained(tokenizer_save_path)
model = T5ForConditionalGeneration.from_pretrained(model_save_path)

def preprocess_paragraphs(paragraphs):
    # Basic text cleaning and preprocessing
    cleaned_paragraphs = []
    for para in paragraphs:
        # Remove excessive whitespace and unwanted characters
        cleaned_para = ' '.join(para.split())
        if cleaned_para:
            cleaned_paragraphs.append(cleaned_para)
    return cleaned_paragraphs

# Function to summarize text
def summarize_text(text, max_length=150, min_length=50):
    inputs = tokenizer.encode("summarize: " + text, return_tensors='pt', max_length=200, truncation=True)
    summary_ids = model.generate(
        inputs,
        max_length=max_length,
        min_length=min_length,
        length_penalty=2.0,
        num_beams=4,
        early_stopping=True
    )
    summary = tokenizer.decode(summary_ids[0], skip_special_tokens=True)
    return summary

# Function to split text into chunks for summarization
def split_text(text, chunk_size=450):
    words = text.split()
    chunks = []
    chunk = []
    current_size = 0

    for word in words:
        if current_size + len(word) + 1 > chunk_size:
            chunks.append(' '.join(chunk))
            chunk = [word]
            current_size = len(word)
        else:
            chunk.append(word)
            current_size += len(word) + 1

    if chunk:
        chunks.append(' '.join(chunk))

    return chunks

# Function to read and preprocess text from XML
def extract_paragraphs(xml_file):
    tree = ET.parse(xml_file)
    root = tree.getroot()
    
    # Extract all <PARA> tags content
    paragraphs = [para.text.strip() for para in root.findall('.//PARA') if para.text]
    return paragraphs

def summarize_case_paragraphs(xml_file):
    # Extract and preprocess paragraphs
    paragraphs = extract_paragraphs(xml_file)
    cleaned_paragraphs = preprocess_paragraphs(paragraphs)
    
    all_text = " ".join(cleaned_paragraphs)
    chunks = split_text(all_text)
    
    summary_parts = []
    for chunk in chunks:
        paragraph_summary = summarize_text(chunk)
        if paragraph_summary and is_meaningful_summary(paragraph_summary):
            summary_parts.append(paragraph_summary)
        if len("\n".join(summary_parts)) >= 4 * 80:  # Roughly 4 lines of text (80 characters per line)
            break
    
    # Join summaries and truncate to ensure it fits within 4 lines
    combined_summary = " ".join(summary_parts)
    return limit_to_four_lines(combined_summary)

def limit_to_four_lines(text):
    lines = text.split('\n')
    if len(lines) <= 4:
        return text
    
    # If more than four lines, combine the excess into the last line
    first_four_lines = lines[:4]
    combined_lines = " ".join(lines[4:])
    
    if len(combined_lines) > 80:  # Adjust the character limit per line as needed
        combined_lines = combined_lines[:80] + "..."  # Trim and add ellipsis

    return "\n".join(first_four_lines + [combined_lines])

def is_meaningful_summary(summary):
    # Check for single letters, excessive punctuation, or empty summaries
    if len(summary) < 10 or re.fullmatch(r'^[\W\s]*$', summary):
        return False
    return True

# Function to extract case details from XML
def extract_case_details(xml_file):
    tree = ET.parse(xml_file)
    root = tree.getroot()
    
    case_name = root.find('.//CASE_NAME').text if root.find('.//CASE_NAME') is not None else "N/A"
    case_number = root.find('.//DOCKET').text if root.find('.//DOCKET') is not None else "N/A"
    court = root.find('.//COURT').text if root.find('.//COURT') is not None else "N/A"
    decision_date = root.find('.//DATES/DATE').text if root.find('.//DATES/DATE') is not None else "N/A"
    
    case_details = {
        "Case Name": case_name,
        "Case Number": case_number,
        "Court": court,
        "Date": decision_date
    }
    
    return case_details

# Main function to generate the summary and save it to a text file
def generate_and_save_summary():
    try:
        # Extract case details from the XML file
        case_details = extract_case_details(input_xml_path)
        
        # Summarize the paragraphs
        full_summary = summarize_case_paragraphs(input_xml_path)
        
        # Format the final output with case details and the summary
        formatted_summary = f"""
        Case Details:
        Case Name: {case_details['Case Name']}
        Case Number: {case_details['Case Number']}
        Court: {case_details['Court']}
        Date: {case_details['Date']}

        Summary:
        {format_summary(full_summary)}
        """
        
        # Save the summary to a file
        with open(output_summary_path, 'w') as file:
            file.write(formatted_summary.strip())
        
        return formatted_summary.strip()
    except Exception as e:
        print(f"Error during summary generation: {e}")
        return 'Error during summary generation'

def format_summary(summary):
    # Format the summary to have a maximum of 4 lines
    lines = summary.split('\n')
    formatted_summary = "\n".join(lines[:4])
    return formatted_summary

# For testing or running as a standalone script
if __name__ == '__main__':
    result = generate_and_save_summary()
    print(result)
