import streamlit as st
import random
import fitz  # PyMuPDF for PDF extraction
from gtts import gTTS
from io import BytesIO
import time
import re

# --- Page Config ---
st.set_page_config(page_title="Ultimate Student Exam Helper", page_icon="🎓", layout="wide")

# --- Sidebar ---
st.sidebar.image("https://cdn-icons-png.flaticon.com/512/4149/4149498.png", width=120)
st.sidebar.title("🎓 Student Exam Helper")
st.sidebar.markdown("**Powered by Muhammad Bin Maqsood**")

# --- Subjects ---
subjects = ["Mathematics", "Physics", "Computer Science", "Biology", "Chemistry", "History", "Geography", "English"]
subject = st.sidebar.selectbox("Choose Subject", subjects)
language = st.sidebar.selectbox("Language", ["English", "Urdu"])
exam_mode = st.sidebar.checkbox("Exam Mode (Timer)")

# --- Timer ---
timer_minutes = 15 if exam_mode else 0
start_exam = st.sidebar.button("Start Exam Timer")

if exam_mode and start_exam:
    st.sidebar.success("⏳ Timer started! Focus on your question.")
    for i in range(timer_minutes*60, 0, -1):
        mins, secs = divmod(i, 60)
        st.sidebar.markdown(f"**Time Remaining:** {mins:02d}:{secs:02d}")
        time.sleep(1)
    st.sidebar.info("Time's up!")

# --- Tabs ---
tabs = st.tabs(["Exam Helper", "MCQ Practice", "PDF Notes", "Info"])

# --- Subjects Data ---
subjects_data = {
    "Mathematics": {
        "numbers": "Numbers are symbols used to represent quantity. Example: 1, 2, 3...",
        "algebra": "Algebra involves symbols and letters representing numbers. Example: x + 2 = 5",
        "geometry": "Geometry is the branch of mathematics that deals with shapes, sizes, and properties of space."
    },
    "Physics": {
        "force": "Force is an interaction that changes the motion of an object. Example: Push or pull.",
        "energy": "Energy is the capacity to do work. Example: Kinetic energy of moving objects.",
        "motion": "Motion is the change in position of an object with respect to time."
    },
    "Computer Science": {
        "algorithm": "An algorithm is a step-by-step procedure to solve a problem. Example: Sorting numbers",
        "python": "Python is a high-level programming language used for many applications.",
        "data structures": "Data structures are ways to store and organize data efficiently."
    },
    "Biology": {
        "cell": "Cells are the basic structural units of life.",
        "photosynthesis": "Photosynthesis is the process by which plants make food using sunlight.",
        "plant": "Plants are living organisms that perform photosynthesis. They have roots, stems, leaves, and reproduce through seeds or spores.",
        "animal": "Animals are living organisms that feed on organic matter, typically having specialized sense organs and nervous system."
    },
    "Chemistry": {
        "atom": "An atom is the smallest unit of matter.",
        "molecule": "A molecule is made of two or more atoms bonded together.",
        "element": "An element is a substance that cannot be broken down into simpler substances."
    },
    "History": {
        "mughal": "The Mughal Empire was a prominent empire in India from 1526 to 1857.",
        "ww2": "World War II was a global war that lasted from 1939 to 1945.",
        "independence": "Independence refers to a country's freedom from foreign rule."
    },
    "Geography": {
        "mountain": "A mountain is a large landform that rises above the surrounding land.",
        "river": "A river is a natural flowing watercourse.",
        "climate": "Climate is the long-term pattern of weather conditions in a region."
    },
    "English": {
        "noun": "A noun is a word used to identify people, places, or things.",
        "verb": "A verb expresses action or state of being.",
        "adjective": "An adjective describes a noun or pronoun."
    }
}

# --- Expanded MCQ Bank ---
mcq_bank = {
    "Mathematics": [
        {"question": "What is 2+2?", "options": ["3","4","5"], "answer": "4"},
        {"question": "Square root of 16?", "options": ["2","4","8"], "answer": "4"},
        {"question": "5 * 3 = ?", "options": ["15","10","8"], "answer": "15"}
    ],
    "Physics": [
        {"question": "Unit of force?", "options": ["Newton","Watt","Joule"], "answer": "Newton"},
        {"question": "Acceleration due to gravity?", "options": ["9.8 m/s²","10 m/s²","9 m/s²"], "answer": "9.8 m/s²"},
        {"question": "What is velocity?", "options": ["Speed with direction","Just speed","Distance"], "answer": "Speed with direction"}
    ],
    "Biology": [
        {"question": "Basic unit of life?", "options": ["Cell","Tissue","Organ"], "answer": "Cell"},
        {"question": "Process by which plants make food?", "options": ["Respiration","Photosynthesis","Digestion"], "answer": "Photosynthesis"},
        {"question": "Which organism performs photosynthesis?", "options": ["Animals","Plants","Fungi"], "answer": "Plants"}
    ],
    "Chemistry": [
        {"question": "Smallest unit of matter?", "options": ["Atom","Molecule","Element"], "answer": "Atom"},
        {"question": "Water chemical formula?", "options": ["H2O","CO2","O2"], "answer": "H2O"},
        {"question": "Salt is a?", "options": ["Compound","Element","Mixture"], "answer": "Compound"}
    ],
    "History": [
        {"question": "When did World War II start?", "options": ["1939","1914","1945"], "answer": "1939"},
        {"question": "Who was the founder of Pakistan?", "options": ["Jinnah","Iqbal","Allama"], "answer": "Jinnah"},
        {"question": "Mughal Empire ruled India till?", "options": ["1857","1707","1600"], "answer": "1857"}
    ],
    "Geography": [
        {"question": "Largest continent?", "options": ["Asia","Africa","Europe"], "answer": "Asia"},
        {"question": "Longest river?", "options": ["Nile","Amazon","Yangtze"], "answer": "Nile"},
        {"question": "Highest mountain?", "options": ["Everest","K2","Kangchenjunga"], "answer": "Everest"}
    ],
    "English": [
        {"question": "What is a noun?", "options": ["Person, place or thing","Action word","Describing word"], "answer": "Person, place or thing"},
        {"question": "What is a verb?", "options": ["Action word","Describing word","Place"], "answer": "Action word"},
        {"question": "Adjective describes?", "options": ["Noun","Verb","Adverb"], "answer": "Noun"}
    ],
    "Computer Science": [
        {"question": "Python is a?", "options": ["Programming language","Snake","OS"], "answer": "Programming language"},
        {"question": "Algorithm is?", "options": ["Step by step solution","Error","Data"], "answer": "Step by step solution"},
        {"question": "Data Structure used to store data?", "options": ["Array","Loop","Function"], "answer": "Array"}
    ]
}

# --- Helper Functions ---
def classify_question(q):
    q_lower = q.lower()
    if any(word in q_lower for word in ["define", "what is", "what are", "meaning of"]):
        return "definition"
    elif "advantage" in q_lower or "benefit" in q_lower:
        return "advantages"
    elif "disadvantage" in q_lower or "drawback" in q_lower:
        return "disadvantages"
    elif "difference" in q_lower or "vs" in q_lower:
        return "difference"
    elif "explain" in q_lower:
        return "explanation"
    elif "short note" in q_lower or "note" in q_lower:
        return "short_note"
    else:
        return "general"

def generate_long_definition(base_text):
    return base_text + " This is a detailed explanation with examples, context, and additional points suitable for exams."

def generate_notes(answer):
    lines = re.split(r'[.?!]', answer)
    notes = [line.strip() for line in lines if line.strip()]
    if len(notes) > 5:
        notes = notes[:5]
    return "\n- " + "\n- ".join(notes)

def text_to_speech(text, lang='en'):
    tts = gTTS(text=text, lang=lang)
    mp3_fp = BytesIO()
    tts.write_to_fp(mp3_fp)
    mp3_fp.seek(0)
    return mp3_fp

def generate_answer(q, subject, language="English", pdf_text=""):
    q_lower = q.lower()
    base_answer = ""
    # Match keywords
    for key, value in subjects_data.get(subject, {}).items():
        if key in q_lower or any(word in q_lower for word in key.split()):
            base_answer = value
            break
    # PDF text
    if pdf_text:
        for line in pdf_text.split("\n"):
            if any(word in line.lower() for word in q_lower.split()):
                base_answer += "\n\nFrom PDF: " + line
    # Default templates
    if not base_answer:
        q_type = classify_question(q)
        templates = {
            "definition": "Start with a clear definition. Explain briefly in 2–3 lines. Give an example.",
            "advantages": "List 3–5 advantages. Explain each in 1–2 lines.",
            "disadvantages": "List 3–5 disadvantages. Explain causes or effects.",
            "difference": "Make a table or points comparing two things. Include at least 3 differences.",
            "explanation": "Write an introduction, main explanation, and conclusion. Give examples if possible.",
            "short_note": "Write a concise note, 3 key points, and an example.",
            "general": "Write an introduction, 3 main points, and finish with a conclusion. Add examples if possible."
        }
        base_answer = templates[q_type]
    # Long definition
    if "define" in q_lower or "what is" in q_lower:
        base_answer = generate_long_definition(base_answer)
    # Urdu translation
    if language == "Urdu":
        base_answer = base_answer.replace("Start with","شروع کریں").replace("Explain","وضاحت کریں")\
            .replace("List","فہرست بنائیں").replace("Include","شامل کریں").replace("Give an example","مثال دیں")
    return base_answer

# --- Tab 1: Exam Helper ---
with tabs[0]:
    st.header("📚 Exam Helper")
    question = st.text_area("Enter your exam question:", height=150)
    pdf_text = ""
    if st.button("Get Answer"):
        if question.strip():
            answer = generate_answer(question, subject, language, pdf_text)
            notes = generate_notes(answer)
            st.subheader("📝 Suggested Answer")
            st.success(answer)
            st.subheader("🗒️ Notes")
            st.info(notes)
            # Voice
            if st.button("🔊 Read Answer Aloud"):
                lang_code = 'ur' if language=='Urdu' else 'en'
                audio_fp = text_to_speech(answer, lang=lang_code)
                st.audio(audio_fp, format="audio/mp3")
        else:
            st.warning("Please enter a question first.")

# --- Tab 2: MCQ Practice ---
with tabs[1]:
    st.header("📝 MCQ Practice")
    mcqs = mcq_bank.get(subject, [])
    if mcqs:
        mcq = random.choice(mcqs)
        st.markdown(f"**Question:** {mcq['question']}")
        choice = st.radio("Choose an answer:", mcq["options"])
        if st.button("Check Answer"):
            if choice == mcq["answer"]:
                st.success("✅ Correct!")
            else:
                st.error(f"❌ Wrong! Correct answer: {mcq['answer']}")
    else:
        st.info("No MCQs available for this subject yet.")

# --- Tab 3: PDF Notes ---
with tabs[2]:
    st.header("📄 PDF Notes")
    pdf_file = st.file_uploader("Upload PDF file", type=["pdf"])
    if pdf_file:
        doc = fitz.open(stream=pdf_file.read(), filetype="pdf")
        pdf_text = ""
        for page in doc:
            pdf_text += page.get_text()
        st.success("PDF text extracted! You can now ask questions based on it.")
        st.text_area("PDF Extracted Text:", pdf_text, height=300)
        if st.button("Generate MCQs from PDF"):
            lines = pdf_text.split("\n")
            generated_mcqs = []
            for line in lines:
                if len(line.split()) > 3:
                    question_text = f"What is: {line[:50]}...?"
                    options = ["Option 1","Option 2","Option 3"]
                    generated_mcqs.append({"question": question_text, "options": options, "answer": "Option 1"})
            st.success(f"{len(generated_mcqs)} MCQs generated!")

# --- Tab 4: Info Section ---
with tabs[3]:
    st.header("ℹ️ About the Developer")
    st.image("https://cdn-icons-png.flaticon.com/512/4149/4149498.png", width=150)
    st.markdown("""
**Name:** Muhammad Bin Maqsood  
**Age:** 11  
**Class:** 7  
**Father's Name:** Maqsood  
**Country:** Pakistan  
**City:** Lahore  

**Professional Skills:**  
- Python  
- Machine Learning  
- Artificial Intelligence  
- Data Science  

💡 Passionate about building smart tools for students and education.
""")

st.markdown("---")