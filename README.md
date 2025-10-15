# 🤖 Smart Resume Screener

A web application that uses a Large Language Model (LLM) to intelligently parse resumes, compare them against job descriptions, and provide an instant match score with justifications.


---

## ✨ Features

-   **Intelligent Analysis:** Leverages Google's Gemini Pro model for semantic understanding of resumes and job descriptions.
-   **Automated Scoring:** Provides a match score from 1-10 to quickly identify top candidates.
-   **Clear Justifications:** Generates a brief, AI-powered summary explaining the score.
-   **Skill Extraction:** Automatically identifies and lists key skills from the resume that match the job requirements.
-   **Web-Based Interface:** Simple, clean, and professional UI for uploading files and viewing results.

---

## 🏛️ Architecture

The application follows a simple client-server architecture:

-   **Frontend:** A static web interface built with **HTML, CSS, and vanilla JavaScript**. It handles user input (job description and resume upload) and makes API calls to the backend. It dynamically renders the results without needing a page reload.

-   **Backend:** A REST API built with **Python and Flask**. It exposes two main endpoints:
    -   `/screen`: Accepts the resume (PDF) and job description, extracts text from the PDF using `PyMuPDF`, sends the data to the LLM for analysis, and stores the result.
    -   `/results`: Provides a list of all previously screened candidates.

-   **Database:** A simple **SQLite** database managed by `Flask-SQLAlchemy` to store the screening results for persistence.

-   **LLM Integration:** The core logic is powered by the **Google Gemini API**. A carefully crafted prompt instructs the model to act as an HR specialist and return its analysis in a structured JSON format.

---

## 🧠 LLM Prompt Design

To ensure consistent and reliable JSON output from the AI, the following prompt structure is used. The model is instructed to act as an expert and respond only in the specified format.

## 🛠️ How to Run Locally

1.  **Clone the repository:**
    ```bash
    git clone <your-repo-url>
    cd smart-resume-screener
    ```

2.  **Install dependencies:**
    ```bash
    pip install Flask Flask-SQLAlchemy PyMuPDF google-generativeai python-dotenv
    ```

3.  **Set up environment variables:**
    Create a `.env` file inside the `backend/` folder and add your Google API key:
    ```
    GOOGLE_API_KEY="your_google_api_key_here"
    ```

4.  **Run the backend server:**
    ```bash
    cd backend
    python app.py
    ```

5.  **Open the application:**
    The server will be running on `http://127.0.0.1:5001`. Open this URL in your web browser.
