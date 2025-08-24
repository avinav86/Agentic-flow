# 🤖 Agentic Flow

A small, intelligent agentic system where users can query anything and the LLM automatically uses appropriate tools to provide comprehensive answers.

## ✨ Features

- **Intelligent Tool Selection**: The LLM automatically determines which tools to use based on your query
- **Web Search**: Access to current information via Google Custom Search API
- **Stock Information**: Real-time stock prices and financial data via Yahoo Finance
- **Beautiful CLI Interface**: Rich, colorful terminal interface with clear output
- **Extensible Architecture**: Easy to add new tools and capabilities

## 🛠️ Available Tools

1. **`web_search`** - Search the web for current information using Google Custom Search API
2. **`stock_price`** - Get current stock prices, market cap, volume, and more using Yahoo Finance

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Up API Keys

You'll need two API keys to use this system:

#### OpenAI API Key
Get one from [OpenAI's platform](https://platform.openai.com/api-keys).

#### Google Custom Search API
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing one
3. Enable the Custom Search API
4. Create credentials (API Key)
5. Go to [Google Programmable Search Engine](https://programmablesearchengine.google.com/)
6. Create a new search engine
7. Get your Search Engine ID

**Option A: Environment Variables (Recommended)**
```bash
export OPENAI_API_KEY="your_openai_api_key_here"
export GOOGLE_API_KEY="your_google_api_key_here"
export GOOGLE_SEARCH_ENGINE_ID="your_search_engine_id_here"
```

**Option B: Create a .env file**
```bash
cp env_example.txt .env
# Edit .env and add your API keys
```

### 3. Run the System

```bash
python main.py
```

## 💡 Usage Examples

### Stock Queries
- "What's the current price of Apple stock?"
- "Show me Tesla stock information"
- "What's the market cap of Microsoft?"

### General Information Queries
- "What's the latest news about AI?"
- "What's the weather like in New York?"
- "Who won the latest Formula 1 race?"

### Complex Queries
- "Compare the stock performance of Apple and Microsoft"
- "What are the latest developments in renewable energy and how do they affect Tesla stock?"

## 🏗️ Architecture

The system follows a simple but effective agentic architecture:

1. **Query Analysis**: The LLM analyzes your question to understand what information is needed
2. **Tool Selection**: Automatically determines which tools would be most helpful
3. **Tool Execution**: Runs the selected tools with appropriate parameters
4. **Response Synthesis**: Combines tool results into a comprehensive, helpful answer

## 📁 Project Structure

```
.
├── main.py              # CLI interface and main entry point
├── agent.py             # Main agent class that orchestrates everything
├── tools.py             # Tool definitions and registry
├── requirements.txt     # Python dependencies
├── env_example.txt      # Example environment variables
└── README.md           # This file
```

## 🔧 Adding New Tools

To add a new tool, simply:

1. Create a new tool class in `tools.py` following the existing pattern
2. Add it to the `ToolRegistry` class
3. Update the system prompt in `agent.py` to mention the new tool

Example tool structure:
```python
class NewTool:
    def __init__(self):
        self.name = "tool_name"
        self.description = "Description of what this tool does"
    
    def execute(self, **kwargs):
        # Tool implementation
        pass
```

## 🚨 Troubleshooting

### Common Issues

1. **"OpenAI API key not found"**
   - Make sure you've set the `OPENAI_API_KEY` environment variable
   - Or enter it when prompted by the CLI

2. **Import errors**
   - Ensure all dependencies are installed: `pip install -r requirements.txt`

3. **Tool execution failures**
   - Check your internet connection
   - Some tools may have rate limits or temporary issues

### Getting Help

- Type `tools` in the CLI to see available tools
- Type `help` for assistance
- Type `quit` to exit

## 🤝 Contributing

Feel free to:
- Add new tools
- Improve the UI
- Enhance error handling
- Add tests
- Fix bugs

## 📄 License

This project is open source and available under the MIT License.

## 🙏 Acknowledgments

- Built with OpenAI's GPT models
- Uses Google Custom Search API for web search
- Uses Yahoo Finance for stock data
- Powered by the Rich library for beautiful CLI output
