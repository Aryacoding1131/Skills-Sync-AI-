# Skills Sync AI

#### Description 

This project is made up of using python and Gen AI by using LLM Groq and model is openAI-12b. It takes the resume and JD from the user and then it will analyzes by giving out the job match percentage and ATS score. As a feedback it will provide the career recommendations and areas which are needed to be improved as well. This application is designed by using Streamlit UI for fronend.

#### Steps 

1. create a virtual environment `python -m venv venv`
2. navigate and activate the virtual environment `cd venv` and then go scripts and activate it.
3. install the requirements.txt ie `pip install -r requirements.txt`
4. we create the 4 files
   
  1. resume_parser.py - In this file it allows the user to upload the resume. mainly supports docx and pdf formats and we extract the text by using PyPDF2 Reader.
  2. ai_anaylyzer.py - this will analyze provides the output for the resume like the areas needed to improved etc we take role of system and we provide prompt
     then we also add the ATS score checker as wwell
  3. report_generator.py - This will generate the report of the Analyzed resume in the form of .pdf file
  4. app.py - creates interactive frontend using streamlit.

#### Output

1. virtual environment

   <img width="1572" height="412" alt="image" src="https://github.com/user-attachments/assets/bfc29ed7-b1aa-4e0f-b0b5-ebc4f2bc22f4" />

2. interactive frontend

   <img width="1788" height="856" alt="image" src="https://github.com/user-attachments/assets/77199136-031d-4e07-98d7-424ec848a533" />
   
3. Resume Analyzer

   <img width="1431" height="806" alt="image" src="https://github.com/user-attachments/assets/141007c3-3809-4b62-a4f1-df5cd9d69b26" />

4. Outcome of resume analyzer

   <img width="1461" height="701" alt="image" src="https://github.com/user-attachments/assets/5bd58a8f-2a3e-41ac-8850-2998114ddd25" />
   <img width="1456" height="612" alt="image" src="https://github.com/user-attachments/assets/3820c914-84cc-4a87-b6e4-7c358ff0e33c" />


5. ATS checker

   <img width="1440" height="557" alt="image" src="https://github.com/user-attachments/assets/ef0ef241-d23c-4acf-8daa-5da258d72aed" />
   <img width="1460" height="767" alt="image" src="https://github.com/user-attachments/assets/4de298ae-ade0-4ff4-b0a5-1631ba7eb32d" />
   <img width="1442" height="597" alt="image" src="https://github.com/user-attachments/assets/5593f5eb-9e79-4258-8426-eb54b9bbafd7" />





