# 🤖 Multi-Agent AI Research System

An AI-powered research automation system built using **LangChain, Google Gemini, and Tavily**. The system uses multiple specialized AI agents to search the web, extract relevant information from webpages, generate structured research reports, and evaluate the quality of those reports.

Instead of manually researching multiple websites, this system automates the entire research workflow through a multi-agent architecture.

## 🚀 Features

- **AI-Powered Web Search:** Uses Tavily to find recent and relevant information from the web.
- **Search Agent:** Searches for information and collects source titles, URLs, and content snippets.
- **Reader Agent:** Selects relevant webpages and extracts their content using BeautifulSoup.
- **Automated Report Generation:** Generates structured research reports using Google Gemini.
- **AI-Powered Critic:** Reviews generated reports, evaluates their quality, and provides constructive feedback.
- **Source References:** Includes source URLs in the generated research reports.
- **LCEL Integration:** Uses LangChain Expression Language (LCEL) to build modular writer and critic chains.

## 🏗️ System Architecture

The project follows a sequential multi-agent workflow.

```text
             USER INPUT
                  |
                  v
          RESEARCH TOPIC
                  |
                  v
          +---------------+
          | Search Agent  |
          |   (Gemini)    |
          +---------------+
                  |
                  v
          +---------------+
          | Tavily Search |
          |     Tool      |
          +---------------+
                  |
                  v
           Search Results
           (Titles + URLs)
                  |
                  v
          +---------------+
          | Reader Agent  |
          |   (Gemini)    |
          +---------------+
                  |
                  v
          +---------------+
          | Scraping Tool |
          | BeautifulSoup |
          +---------------+
                  |
                  v
           Extracted Content
                  |
                  v
          +---------------+
          |  Writer Chain |
          |   (LCEL)      |
          +---------------+
                  |
                  v
           Research Report
                  |
                  v
          +---------------+
          |  Critic Chain |
          |   (LCEL)      |
          +---------------+
                  |
                  v
          Final Evaluation
```

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| LangChain | Agent creation and orchestration |
| Google Gemini | LLM powering agents and chains |
| Tavily API | Web search and information retrieval |
| BeautifulSoup | Webpage content extraction |
| Requests | HTTP requests and webpage access |
| LCEL | Writer and critic chain construction |
| python-dotenv | Environment variable management |

## 📂 Project Structure

```text
Multi-Agent-AI-Research-System/
│
├── agents.py          # Search and Reader agents, Writer and Critic chains
├── tools.py           # Tavily web search and webpage scraping tools
├── pipeline.py        # Main research workflow
├── requirements.txt   # Project dependencies
├── .env               # API keys and environment variables
├── .gitignore         # Files excluded from Git
└── README.md          # Project documentation
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
```

### 2. Navigate to the Project Directory

```bash
cd Multi-Agent-AI-Research-System
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure API Keys

Create a `.env` file in the root directory.

Add your API keys:

```env
GOOGLE_API_KEY=your_google_gemini_api_key
TAVILY_API_KEY=your_tavily_api_key
```

**API Requirements:**
- Google Gemini API key: Obtain it from [Google AI Studio](https://aistudio.google.com/).
- Tavily API key: Obtain it from [Tavily](https://tavily.com/).

Never upload your `.env` file or expose your API keys publicly.

### 6. Run the Project

```bash
python pipeline.py
```

Enter your research topic when prompted.

## 🔄 How It Works

### 1. Search Agent
- Receives the user's research topic.
- Uses the Tavily search tool to find relevant information.
- Collects article titles, URLs, and content snippets.

### 2. Reader Agent
- Receives the search results.
- Identifies a relevant webpage.
- Uses the scraping tool to extract webpage content.
- Returns the extracted information for further processing.

### 3. Writer Chain
- Receives the original search results and scraped content.
- Uses Google Gemini to generate a structured research report.
- Organizes the report into an introduction, key findings, conclusion, and sources.

### 4. Critic Chain
- Reviews the generated research report.
- Assigns a quality score out of 10.
- Identifies strengths and areas for improvement.
- Provides an overall verdict.

## 📄 Sample Research Topics

You can experiment with topics such as:

- Latest developments in Generative AI.
- Agentic AI and autonomous AI systems.
- Applications of Machine Learning in healthcare.
- Cybersecurity trends and emerging threats.
- Future of Artificial Intelligence in education.
- Recent developments in Large Language Models.

## 🔐 Environment Variables

The following environment variables are required:

| Variable | Description |
|---|---|
| `GOOGLE_API_KEY` | Google Gemini API authentication |
| `TAVILY_API_KEY` | Tavily search API authentication |

## 🎯 Project Objective

The main objective of this project is to explore how multiple specialized AI agents can collaborate to automate complex research tasks.

It demonstrates practical applications of:
- Multi-agent AI systems.
- LLM-powered tool calling.
- Web search and web scraping.
- LangChain agent orchestration.
- LCEL-based workflows.
- Automated content generation and evaluation.

## 🔮 Future Improvements

- Support scraping and comparing multiple webpages.
- Add PDF export for generated research reports.
- Build an interactive Streamlit or web-based interface.
- Implement source credibility verification.
- Add memory to maintain research context across sessions.
- Introduce parallel research agents for different subtopics.
- Improve report evaluation with fact-checking and citation validation.

## 👨‍💻 Author

**Ram Gangul**

Built as a hands-on project to explore LangChain, LLMs, multi-agent architectures, and AI-powered research automation.

---

⭐ If you find this project interesting, consider giving the repository a star!
