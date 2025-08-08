import sys
import json
import spacy
from preprocessing import preprocess
from name_map import build_name_map

nlp = spacy.load("output_model")  

def run(text):
    clean_text = preprocess(text)
    doc = nlp(clean_text)
    result = build_name_map(doc)
    return result

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python run_model.py \"Your input text here\"")
        sys.exit(1)
    
    input_text = sys.argv[1]
    output = run(input_text)
    print(json.dumps(output, indent=2))
