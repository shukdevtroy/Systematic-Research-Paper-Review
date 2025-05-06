import gradio as gr
import openai
import fitz  # PyMuPDF
import os

# API Key input and status
def set_api_key(api_key):
    if api_key:
        openai.api_key = api_key
        return "API Key Set"
    return "API Key not set"

# PDF text extraction function
def extract_text_from_pdf(pdf_path):
    try:
        doc = fitz.open(pdf_path)
        text = "\n".join([page.get_text("text") for page in doc])
        doc.close()
        return text
    except Exception as e:
        return f"Error extracting text from {os.path.basename(pdf_path)}: {e}"

# Review generator function
def generate_review(api_key, uploaded_files, review_question, include_tables):
    if not api_key:
        return "Please enter your OpenAI API key.", None
    if not uploaded_files:
        return "Please upload at least one PDF file.", None
    if not review_question:
        return "Please enter a review question.", None
    
    # Ensure uploaded_files is a list of file paths
    if not isinstance(uploaded_files, list):
        uploaded_files = [uploaded_files]
    
    # Validate file types
    for file in uploaded_files:
        if not isinstance(file, str) or not file.lower().endswith('.pdf'):
            return f"Invalid file type detected. Please upload only PDF files. Problematic file: '{file}'", None
    
    system_prompt = """
    You are an expert academic assistant. Create a systematic review in HTML format using <h2>, <h3>, <p>, <ul>, and <table> tags. The Systematic Review must be in great detail. Structure it using these steps:
    Step 1: Identify a Research Field
    The first step in writing a systematic review paper is to identify a research field. This involves selecting a specific area of study that you are interested in and want to explore further.
    Step 2: Generate a Research Question
    Once you have identified your research field, the next step is to generate a research question. This question should be specific, measurable, achievable, relevant, and time-bound (SMART).
    Step 3: Create a Protocol
    After generating your research question, the next step is to create a protocol. A protocol is a detailed plan of how you will conduct your research, including the methods you will use, the data you will collect, and the analysis you will perform.
    Step 4: Evaluate Relevant Literature
    The fourth step is to evaluate relevant literature. This involves searching for and reviewing existing studies related to your research question. You should critically evaluate the quality of these studies and identify any gaps or limitations in the current literature.
    Step 5: Investigate Sources for Answers
    The fifth step is to investigate sources for answers. This involves searching for and accessing relevant data and information that will help you answer your research question. This may include conducting interviews, surveys, or experiments, or analyzing existing data.
    Step 6: Collect Data as per Protocol
    The sixth step is to collect data as per protocol. This involves implementing the methods outlined in your protocol and collecting the data specified. You should ensure that your data collection methods are rigorous and reliable.
    Step 7: Data Extraction
    The seventh step is to extract the data. This involves organizing and analyzing the data you have collected, and extracting the relevant information that will help you answer your research question.
    Step 8: Critical Analysis of Results
    The eighth step is to conduct a critical analysis of your results. This involves interpreting your findings, identifying patterns and trends, and drawing conclusions based on your data.
    Step 9: Interpreting Derivations
    The ninth step is to interpret the derivations. This involves taking the conclusions you have drawn from your data and interpreting them in the context of your research question.
    Step 10: Concluding Statements
    The final step is to make concluding statements. This involves summarizing your findings and drawing conclusions based on your research. You should also provide recommendations for future research and implications for practice.
    By following these steps, you can ensure that your systematic review paper is well-written, well-organized, and provides valuable insights into your research question.
    """

    filenames = [os.path.basename(file) for file in uploaded_files]
    texts = [extract_text_from_pdf(file) for file in uploaded_files]

    # Check for extraction errors
    for i, text in enumerate(texts):
        if text.startswith("Error extracting text"):
            return text, None

    table_note = " Include relevant tables to compare methodologies, results, and limitations." if include_tables else ""
    user_prompt = (
        f"Generate a polished and structured systematic review in HTML using the following papers: {', '.join(filenames)}.\n"
        f"Review Question: {review_question}.{table_note}\n\n"
        + "\n\n".join([f"Paper {i+1}: {filenames[i]}\n{texts[i]}" for i in range(len(texts))])
    )

    try:
        response = openai.ChatCompletion.create(
            model="gpt-4",
            messages=[{"role": "system", "content": system_prompt}, {"role": "user", "content": user_prompt}],
            temperature=0.7,
            top_p=1,
            max_tokens=8192
        )
        review_html = response["choices"][0]["message"]["content"]
        download_button = review_html.encode('utf-8')  # For file download

        return review_html, download_button
    except Exception as e:
        return f"Error generating systematic review: {e}", None

# Gradio Interface
with gr.Blocks(title="Systematic Review Generator for Research Papers") as interface:
    gr.Markdown("# Systematic Review Generator\nUpload PDF research papers to generate a structured systematic review.")
    
    api_key_input = gr.Textbox(label="API Key", type="password", placeholder="Enter OpenAI API Key")
    file_input = gr.File(label="Upload PDF Research Papers", file_count="multiple", file_types=["pdf"])
    review_question_input = gr.Textbox(label="Review Question or Topic", placeholder="E.g., What are the impacts of climate change on agriculture?")
    include_tables_input = gr.Checkbox(label="Include Comparison Tables", default=True)
    
    output_review = gr.HTML(label="Generated Systematic Review")
    output_download = gr.File(label="Download Review as .html")
    
    gr.Button("Generate Review").click(
        fn=generate_review,
        inputs=[api_key_input, file_input, review_question_input, include_tables_input],
        outputs=[output_review, output_download]
    )

interface.launch()