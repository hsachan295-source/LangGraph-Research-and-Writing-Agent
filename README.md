# 🧠 LangGraph AI Article Writer & Reviewer Agent

A multi-agent pipeline built with **LangGraph**, **MistralAI**, and **Tavily Search** that autonomously writes, reviews, and iteratively refines articles using real-time internet data.

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    A([START]) --> B

    subgraph INPUT["User Input"]
        B[/User sends a topic to write about/]
    end

    B --> C

    subgraph PIPELINE["LangGraph StateGraph - Agent Pipeline"]
        direction TB

        C["write_article_node<br/>Receives messages from State<br/>Calls MistralAI LLM<br/>Generates article content"]
        C --> D

        D["review_article_node<br/>Reads full message history<br/>Reviews article quality<br/>May invoke tool calls for more info"]
        D --> E

        E{"decide_internet_search<br/>Conditional Router<br/>Are tool calls present?"}

        E -->|YES - needs more info| F
        E -->|NO - article approved| G([END])

        F["internet_search_node<br/>Extracts query from tool calls<br/>Calls Tavily Search API<br/>Returns fresh web results"]
        F --> C
    end

    subgraph COMPONENTS["External Components"]
        direction LR
        H["MistralAI LLM<br/>mistral-small-latest"]
        I["Tavily Search API<br/>Real-time internet search"]
        J["Shared State<br/>Annotated list of AnyMessage<br/>operator.add accumulation"]
    end

    C -.->|uses| H
    D -.->|uses| H
    F -.->|uses| I
    C -.->|reads and writes| J
    D -.->|reads and writes| J
    F -.->|reads and writes| J

    style A fill:#4CAF50,color:#fff,stroke:#388E3C
    style G fill:#F44336,color:#fff,stroke:#C62828
    style E fill:#FF9800,color:#fff,stroke:#E65100
    style C fill:#2196F3,color:#fff,stroke:#1565C0
    style D fill:#9C27B0,color:#fff,stroke:#6A1B9A
    style F fill:#00BCD4,color:#fff,stroke:#00838F
    style H fill:#FF6F00,color:#fff,stroke:#E65100
    style I fill:#0097A7,color:#fff,stroke:#006064
    style J fill:#546E7A,color:#fff,stroke:#263238
```

---

## 🔁 Agent Flow Explanation

| Step | Node | Description |
|------|------|-------------|
| 1️⃣ | **START → write_article** | User sends a topic; LLM writes a first draft |
| 2️⃣ | **write_article → review_article** | Reviewer LLM critiques the draft |
| 3️⃣ | **review_article → Router** | Checks if reviewer requested more info via tool calls |
| 4️⃣a | **Router → internet_search** | If tool call exists, Tavily searches the web |
| 4️⃣b | **Router → END** | If article is approved, pipeline ends |
| 5️⃣ | **internet_search → write_article** | Writer improves article with fresh data (loop) |

---

## 🧩 Component Breakdown

### 🤖 LLM — MistralAI (`mistral-small-latest`)
- Powers both the **writer** and **reviewer** nodes
- Bound with tools via `model.bind_tools(tools)`

### 🔎 Web Search — Tavily
- Fetches **real-time internet data** when the reviewer requests more info
- Triggered via LangChain tool interface

### 📦 State — `TypedDict` with Message Accumulation
```python
class State(TypedDict):
    messages: Annotated[list[AnyMessage], operator.add]
```
- Messages **accumulate** across nodes (append-only via `operator.add`)
- Full conversation history visible to every node

### 🔄 Graph — LangGraph `StateGraph`
```
START → write_article → review_article ──(tool_calls?)──► internet_search ─┐
                                      │                                      │
                                      └──(approved)──► END                  │
                              ◄─────────────────────────────────────────────┘
```

---

## 📁 Project Structure

```
langgraph-12/
├── main.py          # Full agent pipeline implementation
├── .env             # API keys (MISTRAL_API_KEY, tvly_API_KEY)
└── README.md        # This file
```

---

## ⚙️ Setup & Installation

### 1. Clone the Repository
```bash
git clone https://github.com/<your-username>/langgraph-12.git
cd langgraph-12
```

### 2. Create a Virtual Environment
```bash
python -m venv venv
venv\Scripts\activate      # Windows
# source venv/bin/activate  # macOS/Linux
```

### 3. Install Dependencies
```bash
pip install langgraph langchain-mistralai tavily-python langchain python-dotenv typing_extensions
```

### 4. Configure API Keys
Create a `.env` file in the project root:
```env
MISTRAL_API_KEY=your_mistral_api_key_here
tvly_API_KEY=your_tavily_api_key_here
```

### 5. Run the Agent
```bash
python main.py
```

---

## 🚀 Usage Example

```python
response = agent.invoke({
    "messages": [HumanMessage(content="Write an article about the benefits of meditation")]
})

print(response["messages"][-2].pretty_print())  # Reviewer feedback
print(response["messages"][-1].pretty_print())  # Final article
```

---

## 🔑 API Keys Required

| Service | Key Name | Get From |
|---------|----------|----------|
| MistralAI | `MISTRAL_API_KEY` | [console.mistral.ai](https://console.mistral.ai) |
| Tavily Search | `tvly_API_KEY` | [tavily.com](https://tavily.com) |

---

## 🛠️ Tech Stack

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-Agent_Framework-FF6F00?style=for-the-badge)
![MistralAI](https://img.shields.io/badge/MistralAI-LLM-FF6F00?style=for-the-badge)
![Tavily](https://img.shields.io/badge/Tavily-Search_API-0097A7?style=for-the-badge)

---

## 📄 License

This project is for educational purposes as part of a **Generative AI** course module.

---

> **⚠️ Note:** Never commit your `.env` file or expose API keys in public repositories. Add `.env` to your `.gitignore`.
