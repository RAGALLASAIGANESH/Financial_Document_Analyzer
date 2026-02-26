# Financial Document Analyzer

A comprehensive AI-powered financial document analysis system that processes corporate reports, financial statements, and investment documents using a multi-agent orchestrated CrewAI pipeline.

## 🐛 Bugs Found & How We Fixed Them

During the debugging phase of this project, several critical issues preventing the application from initializing and completing its AI analysis were discovered and resolved:

1. **Broken Tool Architecture (`tools.py`)**: 
   - **Bug**: Pydantic and CrewAI threw parsing exceptions because tools were nested as static methods inside empty classes without proper `@tool` decorators. The PDF reader also used an invalid `Pdf` library import.
   - **Fix**: Extracted all tools into standalone Python functions. Implemented `pypdf` for reliable local PDF text extraction, wrapped each function tightly with the `@tool` decorator so CrewAI could bind them to the agents.
2. **LLM Provider Configuration (`agents.py`)**: 
   - **Bug**: Agent instantiation threw silent "Unknown Errors" as it attempted to default to OpenAI without explicit LLM provider settings, and failed entirely when invalid API keys were processed.
   - **Fix**: Explicitly initialized the `llm` variable using CrewAI's litellm integration. First mapped to `gpt-3.5-turbo`, then securely reconfigured it to use `gemini/gemini-2.5-flash` to bypass rate limits and disabled billing restrictions.
3. **Environment Variable Loading (`.env` & `agents.py`)**: 
   - **Bug**: `dotenv` was failing to load the API key properly due to a hidden string encoding bug, reading the key as length 0.
   - **Fix**: Recreated the `.env` file with strict UTF-8 encoding. Added robust fallback logic in `agents.py` using `dotenv_values` to manually inject the API key into `os.environ` if the default `load_dotenv()` silently failed.
4. **Missing Task Assignments (`task.py`)**: 
   - **Bug**: CrewAI's `SequentialProcess` failed on kickoff because several tasks either assigned the exact same agent or omitted the `agent` property entirely. Furthermore, references to the old `FinancialDocumentTool.read_data_tool` class were broken.
   - **Fix**: Replaced all old class references with standard function calls (`read_data_tool`). Assigned the proper specialized agents (`verifier`, `financial_analyst`, `investment_advisor`, `risk_assessor`) to their respective sequential tasks.

---

## 🚀 Setup and Usage Instructions

### 1. Installation
Ensure you have Python 3.10+ installed. Clone the repository and install the dependencies:
```sh
pip install -r requirements.txt
```

### 2. Configure Environment Variables
Create a `.env` file in the root directory and add your Google Gemini API key:
```env
GEMINI_API_KEY=your_gemini_api_key_here
```
*(If you wish to switch back to OpenAI, change this to `OPENAI_API_KEY` and update the model string in `agents.py`.)*

### 3. Start Redis & Celery Worker
Since the application uses a background queue for AI processing:
1. Ensure your local **Redis** server is running on `redis://localhost:6379/0` (Use WSL, Docker, or Memurai on Windows).
2. Start the Celery worker in a new terminal:
```sh
celery -A worker.celery_app worker --loglevel=info -P solo
```

### 4. Start the Application
Run the FastAPI server using Python in a separate terminal:
```sh
python main.py
```
*(Alternatively, use `uvicorn main:app --reload`)*

The server will start at `http://localhost:8000`.

### 5. Direct Script Execution (Terminal)
If you do not want to run a web server, you can process the default placeholder document (`data/sample.pdf`) directly from your terminal:
```sh
python test_sample.py
```

---

## 📖 API Documentation

The Financial Document Analyzer exposes a simple, robust REST API built on FastAPI.

### Interactive Swagger UI
The easiest way to test the API is to visit the auto-generated Swagger Dashboard:
- **URL**: [http://localhost:8000/docs](http://localhost:8000/docs)

### `POST /analyze`
Submits a financial document (PDF) for background AI analysis.

**Content-Type:** `multipart/form-data`

**Parameters:**
| Name | Type | Location | Required | Description |
|---|---|---|---|---|
| `file` | `file` | formData | **Yes** | The financial document PDF to analyze. |
| `query` | `string` | formData | No | Custom instructions for the analysis (Default: *"Analyze this financial document for investment insights"*). |

**Response (JSON):**
| Name | Type | Description |
|---|---|---|
| `status` | `string` | The status of the submission (e.g., "Task submitted successfully"). |
| `task_id` | `string` | The unique ID of the background task, used to poll for results. |
| `query` | `string` | The query string used for the analysis. |
| `message` | `string` | Instructions on how to check the task status. |
| `file_processed` | `string` | The original filename of the uploaded PDF document. |

**Example cURL Request:**
```sh
curl -X 'POST' \
  'http://localhost:8000/analyze' \
  -H 'accept: application/json' \
  -H 'Content-Type: multipart/form-data' \
  -F 'file=@data/sample.pdf;type=application/pdf' \
  -F 'query=Identify the main liquidity risks in this report.'
```

### `GET /status/{task_id}`
Checks the progress and retrieves the result of a submitted background analysis task.

**Response (JSON):**
| Name | Type | Description |
|---|---|---|
| `task_id` | `string` | The ID of the task being checked. |
| `status` | `string` | The current state (`PENDING`, `SUCCESS`, `FAILED`, etc.). |
| `result` | `string` | The final AI analysis (if `SUCCESS`) or `None` if pending. |
| `error` | `string` | Error details (if `FAILED`). |
