OCR Text Scanner

A simple GUI-based OCR (Optical Character Recognition) application that extracts text from images using PyTesseract and Tkinter.

⭐ Features

Load images from file

Select a Region of Interest (ROI) for targeted OCR

Extract text using Tesseract OCR

Visual overlay showing detected text regions

Copy extracted text to clipboard

Real-time text statistics

📌 Requirements

Python 3.7+

Tesseract OCR installed

Python packages:

pillow

pytesseract

📥 Installation
1. Install Tesseract OCR

Windows:
Download from: github.com/UB-Mannheim/tesseract/wiki

macOS:

brew install tesseract


Linux:

sudo apt-get install tesseract-ocr

2. Install Python Packages
pip install pillow pytesseract

3. Configure Tesseract Path (if needed)

Edit ocr_scanner.py (around line 11) to point to your Tesseract installation path.

▶️ Usage

Run the application:

python ocr_scanner.py


Click Load Image to choose an image

(Optional) Drag to select a Region of Interest

Click Run OCR to extract text

View the extracted text and copy it as needed

🛠️ Built With

Tkinter — GUI framework

Pillow — Image processing

PyTesseract — OCR engine