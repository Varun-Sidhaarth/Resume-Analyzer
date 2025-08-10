import os
import glob
import docx
import PyPDF2
import nltk
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
from sentence_transformers import SentenceTransformer, util
import numpy as np
import re
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext

MODEL = SentenceTransformer('all-mpnet-base-v2')

# Example skill list (expand as needed)
SKILL_KEYWORDS = [
    'python', 'java', 'c++', 'c#', 'sql', 'excel', 'tableau', 'powerbi', 'aws', 'azure', 'gcp',
    'machine learning', 'deep learning', 'nlp', 'data analysis', 'data science', 'pandas', 'numpy',
    'scikit-learn', 'tensorflow', 'keras', 'pytorch', 'matplotlib', 'seaborn', 'statistics',
    'communication', 'leadership', 'project management', 'linux', 'git', 'docker', 'kubernetes',
    'html', 'css', 'javascript', 'react', 'node', 'flask', 'django', 'rest', 'api', 'spark', 'hadoop'
]


SKILL_KEYWORDS = set([s.lower() for s in SKILL_KEYWORDS])

def fallback_word_tokenize(text):
    return text.split()

def extract_text_from_docx(file_path):
    doc = docx.Document(file_path)
    return '\n'.join([para.text for para in doc.paragraphs])

def extract_text_from_pdf(file_path):
    text = ''
    with open(file_path, 'rb') as f:
        reader = PyPDF2.PdfReader(f)
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + '\n'
    return text

def extract_text(file_path):
    ext = os.path.splitext(file_path)[1].lower()
    if ext == '.pdf':
        return extract_text_from_pdf(file_path)
    elif ext == '.docx':
        return extract_text_from_docx(file_path)
    elif ext == '.txt':
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    else:
        raise ValueError('Unsupported file type')

def preprocess_text(text):
    try:
        tokens = nltk.word_tokenize(text.lower())
    except Exception:
        tokens = fallback_word_tokenize(text.lower())
    tokens = [t for t in tokens if t.isalnum() and t not in ENGLISH_STOP_WORDS]
    return ' '.join(tokens)

def extract_skills(text):
    text = text.lower()
    found_skills = set()
    for skill in SKILL_KEYWORDS:
        if ' ' in skill:
            if skill in text:
                found_skills.add(skill)
        else:
            if re.search(r'\b' + re.escape(skill) + r'\b', text):
                found_skills.add(skill)
    return found_skills

def compute_match_score(resume_text, job_desc_text, resume_skills, job_skills, skill_weight=0.5):
    resume_emb = MODEL.encode([resume_text])[0]
    job_emb = MODEL.encode([job_desc_text])[0]
    # emb_score = float(util.cos_sim(resume_emb, job_emb))  # Remove embedding score
    if job_skills:
        skill_score = len(resume_skills & job_skills) / len(job_skills)
    else:
        skill_score = 0.0
    # final_score = skill_weight * skill_score + (1 - skill_weight) * emb_score
    # For now, just use skill_score as the final score
    final_score = skill_score
    return final_score, skill_score

def analyse_resumes(resume_paths, job_desc):
    preprocessed_job = preprocess_text(job_desc)
    job_skills = extract_skills(job_desc)
    results = []
    for path in resume_paths:
        raw_resume = extract_text(path)
        if not raw_resume.strip():
            continue
        preprocessed_resume = preprocess_text(raw_resume)
        resume_skills = extract_skills(raw_resume)
        final_score, skill_score = compute_match_score(
            preprocessed_resume, preprocessed_job, resume_skills, job_skills
        )
        results.append({
            'file': path,
            'final_score': final_score,
            'skill_score': skill_score,
            'resume_skills': resume_skills
        })
    if not results:
        return None, []
    best = max(results, key=lambda x: x['final_score'])
    return best, results

# --- GUI Implementation ---
def run_gui():
    def select_resumes():
        files = filedialog.askopenfilenames(
            title="Select Resume Files",
            filetypes=[("Documents", "*.pdf *.docx *.txt")]
        )
        resume_list.delete(0, tk.END)
        for f in files:
            resume_list.insert(tk.END, f)

    def analyse_action():
        resumes = resume_list.get(0, tk.END)
        job_desc = job_desc_text.get("1.0", tk.END).strip()
        result_text.delete("1.0", tk.END)
        if not resumes or not job_desc:
            messagebox.showerror("Error", "Please select resumes and enter a job description.")
            return
        best, all_results = analyse_resumes(resumes, job_desc)
        if not all_results:
            result_text.insert(tk.END, "No valid resumes found.\n")
            return
        result_text.insert(tk.END, f"Best match: {os.path.basename(best['file'])}\n")
        result_text.insert(tk.END, f"Final Score: {best['final_score']:.3f}\n")
        # result_text.insert(tk.END, f"Embedding Score: {best['emb_score']:.3f}\n")  # Remove embedding score
        result_text.insert(tk.END, f"Skill Match Score: {best['skill_score']:.3f}\n")
        result_text.insert(tk.END, f"Matched Skills: {', '.join(sorted(best['resume_skills']))}\n\n")
        result_text.insert(tk.END, "All results:\n")
        for r in all_results:
            result_text.insert(tk.END, f"{os.path.basename(r['file'])}: Final={r['final_score']:.3f}, Skill={r['skill_score']:.3f}\n")

    root = tk.Tk()
    root.title("Resume Analyser")
    root.geometry("700x700")

    tk.Label(root, text="Select Resumes:").pack(anchor='w', padx=10, pady=(10,0))
    resume_list = tk.Listbox(root, selectmode=tk.MULTIPLE, width=90, height=5)
    resume_list.pack(padx=10, pady=5)
    tk.Button(root, text="Browse", command=select_resumes).pack(padx=10, pady=5)

    tk.Label(root, text="Job Description:").pack(anchor='w', padx=10, pady=(10,0))
    job_desc_text = scrolledtext.ScrolledText(root, width=85, height=8)
    job_desc_text.pack(padx=10, pady=5)

    tk.Button(root, text="Analyse", command=analyse_action).pack(pady=10)

    tk.Label(root, text="Results:").pack(anchor='w', padx=10, pady=(10,0))
    result_text = scrolledtext.ScrolledText(root, width=85, height=18)
    result_text.pack(padx=10, pady=5)

    root.mainloop()

if __name__ == '__main__':
    run_gui()