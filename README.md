\# AI Document Processing System



An AI-powered invoice processing platform that automates invoice data extraction, validation, duplicate detection, and human review.



\## Overview



The system helps businesses reduce manual invoice data entry, detect potential duplicate invoices, and identify invoices that require human attention.



It combines a Python backend, a React frontend, PostgreSQL database, and n8n workflow automation.



\## Key Features



\- \*\*PDF Invoice Processing:\*\* Extracts text from PDF invoices using PyMuPDF and OCR capabilities powered by RapidOCR.

\- \*\*Invoice Data Parsing:\*\* Extracts structured invoice information.

\- \*\*Invoice Validation:\*\* Checks required fields and validation rules.

\- \*\*Duplicate Detection:\*\* Identifies duplicate invoices using normalized invoice numbers and supplier names.

\- \*\*Human Review:\*\* Allows reviewers to approve or reject invoices that require manual decisions.

\- \*\*Database Integration:\*\* Stores invoices, validation results, review records, and processing events in PostgreSQL.

\- \*\*Workflow Automation:\*\* Sends processing events to n8n through webhooks.

\- \*\*Web Interface:\*\* Provides invoice upload and review functionality.



\## Technology Stack



| Component | Technology |

|---|---|

| Backend | Python, FastAPI |

| Frontend | React, Vite |

| Database | PostgreSQL, Supabase |

| PDF Processing | PyMuPDF |

| OCR | RapidOCR |

| Workflow Automation | n8n |

| API Communication | HTTP, REST |

| Version Control | Git |



\## System Architecture



1\. A user uploads an invoice through the React frontend.

2\. The FastAPI backend validates the uploaded file.

3\. The document processing service extracts invoice text.

4\. The parser converts extracted text into structured invoice data.

5\. The validation service checks the extracted information.

6\. The database repository saves the processing results and detects duplicates.

7\. The backend sends processing events to n8n.

8\. Invoices requiring human review appear in the frontend review interface.

9\. A reviewer approves or rejects the invoice.



\## Project Structure



```text

AI\_Document\_Processing/

├── app/

│   ├── api/

│   ├── core/

│   ├── database/

│   ├── schemas/

│   ├── services/

│   └── main.py

├── frontend/

├── storage/

│   └── uploads/

├── tests/

├── sample\_documents/

├── requirements.txt

├── .env.example

└── .gitignore

```



\## Local Setup



\### 1. Clone the repository



```bash

git clone https://github.com/mahmoudelkalashy-44/AI\_Document\_Processing.git

cd AI\_Document\_Processing

```



\### 2. Create and activate a virtual environment



```bash

python -m venv .venv

```



Windows CMD:



```cmd

.venv\\Scripts\\activate

```



\### 3. Install Python dependencies



```bash

pip install -r requirements.txt

```



\### 4. Configure environment variables



Create a `.env` file in the project root using `.env.example` as a reference.



Set the PostgreSQL connection string:



```env

DATABASE\_URL=your\_postgresql\_connection\_string

```



Never commit your actual `.env` file or database credentials.



\### 5. Start the backend



```bash

uvicorn app.main:app --reload

```



Backend:



`http://127.0.0.1:8000`



API documentation:



`http://127.0.0.1:8000/docs`



\### 6. Start the frontend



Open another terminal:



```bash

cd frontend

npm install

npm run dev

```



Frontend:



`http://localhost:5173`



\## n8n Integration



The backend sends invoice processing events to an n8n webhook.



The automation workflow classifies processing results into:



\- Valid invoices

\- Duplicate invoices

\- Invalid invoices



Each category is stored in its corresponding PostgreSQL event table.



\## Current Scope and Limitations



\- PDF invoice processing is implemented.

\- Image upload is accepted, but image invoice processing is not enabled yet.

\- Human review is required for final approval or rejection when applicable.

\- The system does not automatically authorize payments.

\- Extraction accuracy depends on invoice quality and document layout.



\## Future Improvements



\- Improve extraction accuracy for different invoice layouts.

\- Add broader document format support.

\- Expand automated testing and monitoring.

\- Improve deployment and production configuration.



\## Author



\*\*Mahmoud Elkalashy\*\*



GitHub: \[mahmoudelkalashy-44](https://github.com/mahmoudelkalashy-44)



