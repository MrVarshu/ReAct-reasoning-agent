# 🧠 ReAct Agent with Groq, DuckDuckGo & OpenWeatherMap

A sophisticated ReAct (Reasoning + Acting) agent that intelligently decides when to search the web, fetch weather data, or directly answer questions using Groq's LLM capabilities.

## 📋 Overview

This project implements a ReAct agent that:
- **Reasons** through user queries to determine the best approach
- **Acts** by invoking external tools (web search, weather API)
- **Responds** with factual, well-sourced answers

The agent uses:
- **Groq's LLM** (llama-3.3-70b-versatile) for reasoning and response generation
- **DuckDuckGo Search** for real-time web information
- **OpenWeatherMap API** for current weather data

## 🎯 Features

- **Intelligent Tool Selection**: Automatically determines whether to search the web, check weather, or answer directly
- **Reasoning Trace**: Full visibility into the agent's decision-making process
- **Multiple Interfaces**:
  - Interactive CLI for terminal-based interaction
  - Gradio Web UI for browser-based access
- **Robust Error Handling**: Graceful fallbacks for API failures
- **Configurable**: Easy environment-based configuration

## 🏗️ Project Structure

```
ReAct_Agent/
├── agent.py              # Core ReAct agent logic and reasoning
├── tools.py              # DuckDuckGo search and OpenWeatherMap tools
├── utils.py              # Utility functions for environment variables
├── Interactive_cli.py    # Command-line interface
├── gradio_ui.py          # Web-based UI using Gradio
├── requirements.txt      # Python dependencies
├── .env.example          # Example environment configuration
├── .gitignore            # Git ignore rules
├── LICENSE               # MIT License
└── readme.md             # This file
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- API Keys:
  - [Groq API Key](https://console.groq.com/)
  - [OpenWeatherMap API Key](https://openweathermap.org/api)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/ReAct_Agent.git
   cd ReAct_Agent
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables**
   
   Copy the example environment file and add your API keys:
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` and add your API keys:
   ```env
   GROQ_API_KEY=your_groq_api_key_here
   OPENWEATHER_API_KEY=your_openweather_api_key_here
   ```

### RunInteractive_ning the Agent

#### Option 1: Command-Line Interface

```bash
python cli.py
```

Interactive mode allows you to:
- Type questions and get real-time responses
- See the agent's reasoning process
- Type `exit` or `quit` to stop

**Example:**
```
🧠 ReAct Agent CLI
Type 'exit' or 'quit' to stop.

You: What's the weather in Paris?

[Agent reasoning and response will be displayed]
```

#### Option 2: Gradio Web Interface

```bash
python gradio_ui.py
```

This launches a web interface at `http://localhost:7860` featuring:
- **Clean, intuitive UI** for query input
- **Dual-panel display**:
  - Left panel: Final answer
  - Right panel: Reasoning trace
- **Real-time processing** with visual feedback

**Web UI Features:**
- 💬 Text input with auto-focus
- 🚀 Run button to execute queries
- ✅ Final Answer panel (left side)
- 🔍 Reasoning Trace panel (right side)
- 📱 Responsive design

## 🛠️ Technical Details
`simple_react()`**: Core reasoning loop implementing the ReAct pattern
- **Reasoning Loop**: Iterative thought → action → observation cycle
- **Response Parsing**: Extracts tool calls and final answers from LLM output

#### `tools.py`
- **`duckduckgo_search(query, max_results)`**: DuckDuckGo integration for web searches
- **`openweather_get_weather(city)`**: OpenWeatherMap API integration
- **`get_weather_mock(city)`**: Fallback mock weather data

#### `utils.py`
- **`getenv(name, default)`**: Environment variable helper with dotenv support

#### `Interactive_eb_search(query)`: DuckDuckGo integration for web searches
  - `get_weather(location)`: OpenWeatherMap API integration
- **Reasoning Loop**: Iterative thought → action → observation cycle
- **Response Parsing**: Extracts tool calls and final answers from LLM output

#### `cli.py`
- Interactive terminal-based interface
- Continuous query loop
- Real-time display of agent reasoning
- Graceful exit handling

#### `gradio_ui.py`
- Modern web interface using Gradio framework
- **`run_agent(user_query)`**: Wrapper function that:
  - Validates user input
  - Invokes the ReAct agent with tracing enabled
  - Returns both final answer and reasoning trace
- Dual-panel layout for answer and trace visualization
- Debug mode enabled for development

### ReAct Workflow

1. **Thought**: Agent analyzes the query and plans its approach
2. **Action**: Decides to invoke a tool (search/weather) or answer directly
3. **Observation**: Processes tool output
4. **Repeat**: Continues until final answer is reached
5. **Response**: Delivers final answer to user

### Supported Actions

- `search[query]` - Performs web search via DuckDuckGo
- `weather[location]` - Fetches current weather data
- `finish[answer]` - Returns final answer to user

## 📦 Dependencies

```
groq                 # Groq LLM API client
duckduckgo-search   # Web search functionality
requests            # HTTP requests for weather API
python-dotenv       # Environment variable management
gradio              # Web UI framework
```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `GROQ_API_KEY` | Groq API authentication key | Yes |
| `OPENWEATHER_API_KEY` | OpenWeatherMap API key | Yes |
| `GROQ_MODEL` | LLM model name (default: llama-3.3-70b-versatile) | No |
| `HTTP_TIMEOUT` | HTTP request timeout in seconds (default: 30) | No |

### LLM Configuration

- **Model**: `llama-3.3-70b-versatile`
- **Temperature**: 0.0 (deterministic outputs)
- **Max Tokens**: 512

## 🔒 Security Best Practices

**IMPORTANT**: Never commit your `.env` file to version control!

- ✅ Use `.env.example` as a template (tracked in git)
- ✅ Copy it to `.env` and add your real API keys (ignored by git)
- ✅ The `.gitignore` file prevents `.env` from being committed
- ❌ Never hardcode API keys in your source code
- ❌ Never share your `.env` file publicly

## 💡 Example Queries

### Web Search
```
"What are the latest developments in quantum computing?"
"Tell me about recent AI breakthroughs"
"What's happening with SpaceX today?"
```

### Weather Information
```
"What's the weather like in Tokyo?"
"Is it raining in London?"
"Current temperature in New York"
```

### Direct Knowledge
```
"What is the capital of France?"
"Explain quantum entanglement"
"Who wrote 1984?"
```

## 🙏 Acknowledgments

- **Groq** for fast LLM inference
- **DuckDuckGo** for privacy-focused search
- **OpenWeatherMap** for weather data
- **Gradio** for easy-to-build UIs

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👤 Author

**Puppireddy Varshith**