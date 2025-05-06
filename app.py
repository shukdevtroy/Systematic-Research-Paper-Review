import gradio as gr
import tempfile
import os
import base64
from openai import OpenAI

def generate_systematic_review(api_key, pdf_files):
    """
    Generate a systematic review of the uploaded PDF files using OpenAI's API.
    
    Args:
        api_key (str): OpenAI API key provided by the user
        pdf_files (list): List of uploaded PDF files
        
    Returns:
        str: Generated systematic review text
    """
    if not api_key.strip():
        return "Please provide a valid OpenAI API key."
    
    if not pdf_files:
        return "Please upload at least one PDF file."
    
    try:
        # Initialize OpenAI client with the provided API key
        client = OpenAI(api_key=api_key)
        
        # Create a list to hold file inputs for the API
        file_inputs = []
        
        # Process each uploaded PDF file
        for pdf_file in pdf_files:
            file_name = os.path.basename(pdf_file.name)
            
            # Read the file as binary data
            with open(pdf_file.name, "rb") as f:
                binary_data = f.read()
            
            # Encode the binary data to base64
            base64_encoded = base64.b64encode(binary_data).decode('utf-8')
            
            # Create proper data URL with MIME type
            data_url = f"data:application/pdf;base64,{base64_encoded}"
            
            # Add to file inputs
            file_inputs.append({
                "type": "input_file",
                "filename": file_name,
                "file_data": data_url
            })
        
        # System prompt defining systematic review steps
        system_prompt = """Step 1: Identify a Research Field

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
        
        # Make the API call to OpenAI
        response = client.responses.create(
            model="gpt-4.1",
            input=[
                {
                    "role": "system",
                    "content": [
                        {
                            "type": "input_text",
                            "text": system_prompt
                        }
                    ]
                },
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "input_text",
                            "text": "Please generate the systematic review of these papers (include also important new generated tables)"
                        },
                        *file_inputs
                    ]
                }
            ],
            temperature=0.7,
            max_output_tokens=4000,
            top_p=1
        )
        
        # Extract and return the review text from the response
        if hasattr(response, 'content') and len(response.content) > 0:
            result_text = ""
            for item in response.content:
                if hasattr(item, 'text'):
                    result_text += item.text
            
            if result_text:
                return result_text
        
        return "Failed to generate a systematic review. Please try again."
        
    except Exception as e:
        return f"An error occurred: {str(e)}"

# Create the Gradio interface
with gr.Blocks(title="Systematic Review Generator") as app:
    gr.Markdown("# Systematic Review Generator")
    gr.Markdown("Upload PDF files and generate a systematic review using OpenAI's GPT-4.1 model.")
    
    with gr.Row():
        with gr.Column():
            # Input components
            api_key = gr.Textbox(
                label="OpenAI API Key", 
                placeholder="Enter your OpenAI API key...",
                type="password"
            )
            
            pdf_files = gr.File(
                label="Upload PDF Files", 
                file_count="multiple",
                file_types=[".pdf"]
            )
            
            submit_btn = gr.Button("Generate Systematic Review", variant="primary")
            
        with gr.Column():
            # Output component
            output = gr.Markdown(label="Generated Systematic Review")
    
    # Set up the event handler
    submit_btn.click(
        fn=generate_systematic_review,
        inputs=[api_key, pdf_files],
        outputs=output
    )
    
    gr.Markdown("""
    ## How to Use
    
    1. Enter your OpenAI API key
    2. Upload two or more PDF research papers
    3. Click "Generate Systematic Review"
    4. The systematic review will be displayed in the output area
    
    ## Note
    
    This application requires a valid OpenAI API key with access to the GPT-4.1 model. 
    Your API key is not stored and is only used to make the API call to OpenAI.
    
    Please note that large PDF files may cause issues with the API due to size limits.
    """)

if __name__ == "__main__":
    app.launch(share=True)