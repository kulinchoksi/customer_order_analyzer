import streamlit as st
import pandas as pd
import os
import tempfile # Import tempfile
from customer_order_analyzer.crew import CustomerOrderAnalyzer

def main():
    st.title("Data Analyzer")
    st.write("Upload a CSV file and provide your analysis context.")

    # File uploader for CSV file
    uploaded_file = st.file_uploader("Upload CSV", type=["csv"])

    # Text area for context input
    context_input = st.text_area(
        "Enter analysis context (e.g., domain, expected output, key insights) (Optional)",
        placeholder="e.g., Analyze customer order trends for Q1 and forecast future growth..."
    )

    if st.button("Run Analysis"):
        if uploaded_file is None:
            st.error("Please upload a CSV file.")
            return

        temp_file_path = None
        try:
            # Create a temporary file to store the uploaded CSV content
            with tempfile.NamedTemporaryFile(delete=False, suffix=".csv", mode='wb') as tmp_file:
                # Write the uploaded file's content to the temporary file
                tmp_file.write(uploaded_file.getvalue())
                temp_file_path = tmp_file.name # Get the path to the temporary file
            
            st.info(f"Uploaded file saved temporarily to: {temp_file_path}") # Optional: Inform user

            # Prepare inputs for your crew, passing the file PATH
            inputs = {
                "data_source": temp_file_path, # Pass the temporary file path
                "user_context": context_input
            }

            # Instantiate and run the crew
            with st.spinner("Running analysis... Please wait."):
                 crew = CustomerOrderAnalyzer().crew()
                 result = crew.kickoff(inputs=inputs)

            # Do not display the raw result in the UI
            # st.subheader("Analysis Result")
            # st.text(result.raw) # Assuming result.raw contains the text output

        except Exception as e:
             st.error(f"An error occurred during analysis: {e}")
        finally:
            # Clean up the temporary file after the crew finishes or if an error occurs
            if temp_file_path and os.path.exists(temp_file_path):
                try:
                    os.remove(temp_file_path)
                    st.info(f"Temporary file {temp_file_path} deleted.") # Optional
                except Exception as e_clean:
                    st.warning(f"Could not delete temporary file {temp_file_path}: {e_clean}")

        # Provide a download link for the generated HTML report
        report_path = "outputs/final_report.html"
        if os.path.exists(report_path):
            with open(report_path, "r") as file:
                report_content = file.read()
            st.subheader("Download Report")
            st.download_button(
                label="Download HTML Report",
                data=report_content,
                file_name="final_report.html",
                mime="text/html"
            )
        else:
            st.error("Report file not found. Please check the app execution.")

if __name__ == "__main__":
    main()
