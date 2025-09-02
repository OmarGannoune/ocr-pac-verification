# ocr_utils.py
import os
import cv2
import numpy as np
from pdf2image import convert_from_path
from paddleocr import PaddleOCR

def pdf_to_images(pdf_path):
    images = convert_from_path(pdf_path)
    return [np.array(image) for image in images]

ocr = PaddleOCR(
    use_doc_orientation_classify=False, 
    use_doc_unwarping=False, 
    use_textline_orientation=False)

def ocr_image(image):
    result = ocr.predict(image)
    # result[0]['rec_texts'] is a list of recognized text strings
    if result and isinstance(result[0], dict) and 'rec_texts' in result[0]:
        text = ' '.join(result[0]['rec_texts'])
    else:
        text = ''
    return text.lower()

def process_pdf(pdf_path, checklist):
    images = pdf_to_images(pdf_path)
    results = {doc: 0 for doc in checklist}
    
    for image in images:
        page_text = ocr_image(image)
        print(f"OCR Result for {pdf_path}: {page_text}")
        for doc in checklist:
            if doc.lower() in page_text:
                results[doc] += 1
                
    return results