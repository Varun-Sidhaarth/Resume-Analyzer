# Resume Analyser

## Overview
Resume Analyser is a Python-based tool that allows users to compare multiple resumes against a job description to find the best match. It uses skill keyword matching to score and rank resumes, providing a simple GUI for easy interaction.

## Features
- Supports PDF, DOCX, and TXT resume formats
- Extracts and matches skills from resumes and job descriptions
- Ranks resumes based on skill match score
- User-friendly GUI for selecting resumes and entering job descriptions
- Displays best match and detailed results for all resumes

## Requirements
- Python 3.8+
- Required packages (install via `pip install -r requirements.txt`):
  - docx
  - PyPDF2
  - nltk
  - scikit-learn
  - sentence-transformers
  - numpy
  - tkinter (usually included with Python)

## Setup
1. Clone or download this repository.
2. (Optional) Create and activate a virtual environment.
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Download NLTK data if running for the first time:
   ```python
   import nltk
   nltk.download('punkt')
   ```

## Usage
1. Run the application:
   ```bash
   python resume_batch_analyser.py
   ```
2. Use the GUI to:
   - Select one or more resume files (PDF, DOCX, or TXT)
   - Paste or type the job description
   - Click 'Analyse' to see the best match and all results

## Output
- The application will display the best matching resume, its score, and a list of matched skills.
- All resumes are scored and listed for comparison.

## Output Screenshots

_Add your output screenshots below this line:_

---

![Screenshot 1](path/to/screenshot1.png)

![Screenshot 2](path/to/screenshot2.png)

---

## Notes
- You can expand the skill list in the code to better fit your domain or requirements.
- For best results, ensure resumes and job descriptions are clear and well-formatted.

## License
This project is for educational and demonstration purposes. 