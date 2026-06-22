import sys
import os
import fitz

def extract_pdf_data(pdf_path, output_path):
    print(f"Reading {pdf_path}...")
    try:
        doc = fitz.open(pdf_path)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(f"# Extracted Text from {os.path.basename(pdf_path)}\n\n")
            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                text = page.get_text()
                f.write(f"## Page {page_num + 1}\n\n")
                f.write(text)
                f.write("\n\n")
        print(f"Successfully extracted text to {output_path}")
    except Exception as e:
        print(f"Error reading {pdf_path}: {e}")

if __name__ == "__main__":
    requirements_dir = r"d:\commission_engine\commission_engine\requirements"
    output_dir = r"d:\commission_engine\commission_engine\requirements\txt"
    
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    for filename in os.listdir(requirements_dir):
        if filename.lower().endswith('.pdf'):
            pdf_path = os.path.join(requirements_dir, filename)
            output_path = os.path.join(output_dir, filename + ".txt")
            extract_pdf_data(pdf_path, output_path)

print("Done.")
