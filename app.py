import os
import json
import streamlit as st
from google import genai
from markitdown import MarkItDown
import tempfile
import pypdf

# Configure page
st.set_page_config(page_title="NOTES TO QUIZ GENERATOR", page_icon="📚", layout="centered")

# Initialize Gemini client
@st.cache_resource
def get_gemini_client():
    api_key = "AIzaSyBlpPHVPt9yyE2rh1EYUWTFymosKQdqbVw"
    if not api_key:
        st.error("GEMINI_API_KEY environment variable not found. Please set it to proceed.")
        st.stop()
    return genai.Client(api_key=api_key)

client = get_gemini_client()
md = MarkItDown()

def extract_text_from_pdf_fallback(file_path):
    """Fallback PDF text extraction using pypdf."""
    text = ""
    try:
        with open(file_path, "rb") as f:
            reader = pypdf.PdfReader(f)
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    except Exception as e:
        st.error(f"Fallback PDF extraction failed: {e}")
    return text

st.title("📚 NOTES TO QUIZ GENERATOR")
st.markdown("Upload your class notes or documents (PDF, DOCX, PPTX, XLSX, etc.) to automatically generate important questions and multiple-choice questions (MCQs).")

# Input options: File upload or text area
input_method = st.radio("Choose input method:", ("Upload a File", "Paste Text"))

notes = ""

if input_method == "Upload a File":
    uploaded_file = st.file_uploader("Upload Notes (All supported document types)", type=["pdf", "docx", "pptx", "xlsx", "txt", "html", "md"])
    if uploaded_file is not None:
        try:
            with st.spinner("Processing document..."):
                # MarkItDown typically works best with file paths
                suffix = f".{uploaded_file.name.split('.')[-1]}"
                with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp_file:
                    tmp_file.write(uploaded_file.getvalue())
                    tmp_file_path = tmp_file.name
                
                try:
                    # Try MarkItDown first
                    try:
                        result = md.convert(tmp_file_path)
                        notes = result.text_content
                    except Exception as e:
                        if "MissingDependencyException" in str(e) and suffix.lower() == ".pdf":
                            st.info("MarkItDown PDF support not detected. Using fallback PDF processor...")
                            notes = extract_text_from_pdf_fallback(tmp_file_path)
                        else:
                            raise e
                    
                    if notes:
                        st.success(f"File '{uploaded_file.name}' processed successfully! ({len(notes)} characters extracted)")
                    else:
                        st.error("No text could be extracted from the file.")
                finally:
                    # Clean up temp file
                    if os.path.exists(tmp_file_path):
                        os.remove(tmp_file_path)
        except Exception as e:
            st.error(f"Error reading file: {e}")
elif input_method == "Paste Text":
    notes = st.text_area("Paste your notes here:", height=300)

if st.button("Generate Questions", type="primary"):
    if not notes.strip():
        st.warning("Please provide some notes to generate questions.")
    else:
        with st.spinner("Analyzing notes and generating questions..."):
            try:
                # Read prompt
                prompt_path = "prompt.txt"
                if os.path.exists(prompt_path):
                    with open(prompt_path, "r", encoding="utf-8") as f:
                        prompt = f.read()
                else:
                    # Fallback prompt
                    prompt = "Based on the following class notes, please generate a quiz consisting of exactly 20 Multiple Choice Questions (MCQs) that cover the core concepts.\n\nOutput the result strictly as a valid JSON array of objects. Do not include any other markdown, headers, or text outside the JSON array.\nEach object in the array must have the following keys:\n- \"question\": The question text.\n- \"options\": A list of exactly 4 possible answer strings.\n- \"answer\": The exact string of the correct option from the \"options\" list."

                full_input = prompt + "\n\nClass Notes:\n" + notes

                # Generate content using Gemini
                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=full_input,
                )
                if response and hasattr(response, "text") and response.text:
                    # Parse JSON from response
                    response_text = response.text.strip()
                    if response_text.startswith("```json"):
                        response_text = response_text.replace("```json", "").replace("```", "").strip()
                    elif response_text.startswith("```"):
                        response_text = response_text.replace("```", "").strip()
                    
                    try:
                        quiz_data = json.loads(response_text)
                        st.session_state.quiz_data = quiz_data
                    except json.JSONDecodeError as e:
                        st.error("Failed to parse the quiz format from the AI. Please try generating again.")
                        st.error(f"Error: {e}")
                else:
                    st.error("Received an empty response from the AI.")
            except Exception as e:
                st.error(f"An error occurred during generation: {e}")

if "quiz_data" in st.session_state and st.session_state.quiz_data:
    st.subheader("📝 Interactive Quiz")
    
    with st.form("quiz_form"):
        user_answers = []
        for i, q in enumerate(st.session_state.quiz_data):
            st.markdown(f"**{i+1}. {q.get('question', 'Question text missing')}**")
            options = q.get('options', [])
            user_answer = st.radio(
                "Select an option:",
                options,
                key=f"q_{i}",
                index=None
            )
            user_answers.append(user_answer)
            st.markdown("---")
            
        submitted = st.form_submit_button("Submit Quiz")
        
        if submitted:
            score = 0
            for i, q in enumerate(st.session_state.quiz_data):
                if user_answers[i] == q.get('answer'):
                    score += 1
            
            st.success(f"### Your Score: {score} / {len(st.session_state.quiz_data)}")
            st.metric("Accuracy", f"{(score / max(1, len(st.session_state.quiz_data))) * 100:.2f}%")
            
            # Show correct answers
            with st.expander("Review Answers"):
                for i, q in enumerate(st.session_state.quiz_data):
                    st.markdown(f"**{i+1}. {q.get('question')}**")
                    if user_answers[i] == q.get('answer'):
                        st.success(f"Your answer: {user_answers[i]} (Correct)")
                    else:
                        st.error(f"Your answer: {user_answers[i]} (Incorrect)")
                        st.info(f"Correct answer: {q.get('answer')}")
                    st.markdown("---")
