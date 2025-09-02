# main.py
import os
import json
import argparse
from ocr_utils import process_pdf
from report_utils import generate_excel_report
from file_utils import move_files

def main():
    parser = argparse.ArgumentParser(description='Document Verification System')
    parser.add_argument('--checklist', required=True, help='Checklist name from checklist.json')
    args = parser.parse_args()

    # Load configuration
    with open('checklist.json') as f:
        checklists = json.load(f)
    
    if args.checklist not in checklists:
        raise ValueError(f"Checklist '{args.checklist}' not found in JSON file")
    
    selected_checklist = checklists[args.checklist]
    input_folder = 'input'
    output_data = {}
    
    # Process each PDF file
    for filename in os.listdir(input_folder):
        if filename.lower().endswith('.pdf'):
            filepath = os.path.join(input_folder, filename)
            result = process_pdf(filepath, selected_checklist)
            output_data[filename] = result
    
    # Generate report
    report_path = 'verification_report.xlsx'
    generate_excel_report(output_data, selected_checklist, report_path)
    
    # Move files based on results
    move_files(output_data, selected_checklist)

if __name__ == "__main__":
    main()