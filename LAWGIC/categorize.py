import os
import joblib

# File path for input.txt (static file)
input_txt_path = 'static/input/input.txt'

# Load the classification model (replace with the actual model path)
model_path = r"D:\infocon_internship_activity\final_work\ai_model_final\final_model_for_classifying.pkl"
classification_model = joblib.load(model_path)

# Function to classify the case based on the content of input.txt
def classify_case():
    try:
        # Read the content of input.txt
        with open(input_txt_path, 'r') as file:
            case_text = file.read().strip()

        if not case_text:
            return 'No text found in input.txt.'

        # Preprocess the input text (if required by your model)
        cleaned_text = preprocess_text(case_text)

        # Predict case type using the model
        prediction = classification_model.predict([cleaned_text])

        # Ensure the prediction is a list and return the first result
        if isinstance(prediction, list):
            return prediction[0]
        return prediction

    except Exception as e:
        print(f"Error during classification: {e}")
        return 'Error during classification'

# Example of text preprocessing (modify as per your model's requirements)
def preprocess_text(text):
    # Basic preprocessing: remove unwanted characters, extra spaces, etc.
    return ' '.join(text.split())

# For testing or running as a standalone script
if __name__ == '__main__':
    result = classify_case()
    print(result)
