import openai
import json
from typing import Dict, Any, List
from tools import ToolRegistry
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class AgenticAgent:
    """Main agent class that can use tools to answer user queries"""
    
    def __init__(self, api_key: str = None):
        """Initialize the agent with OpenAI API key and tools"""
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OpenAI API key is required. Set OPENAI_API_KEY environment variable or pass it to the constructor.")
        
        # Initialize OpenAI client
        self.client = openai.OpenAI(api_key=self.api_key)
        self.tool_registry = ToolRegistry()
        
        # System prompt that defines the agent's behavior
        self.system_prompt = """You are an intelligent agent that can use tools to answer user queries. You have access to:

1. web_search: Search the web for current information using Google Custom Search API
2. stock_price: Get current stock prices and information using Yahoo Finance

When a user asks a question:
1. Analyze what information they need
2. Determine which tool(s) would be most helpful
3. Use the appropriate tool(s) to gather information
4. Synthesize the information into a clear, helpful response

For stock-related queries, use the stock_price tool with the appropriate ticker symbol.
For general information queries, use the web_search tool.
You can use multiple tools if needed to provide a comprehensive answer.

Always be helpful, accurate, and explain what you're doing."""
    
    def analyze_query(self, query: str) -> Dict[str, Any]:
        """Analyze the user query to determine what tools to use"""
        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": f"Analyze this query and determine what tools to use: {query}"}
                ],
                temperature=0.1
            )
            
            analysis = response.choices[0].message.content
            return {"analysis": analysis, "query": query}
            
        except Exception as e:
            return {"error": f"Failed to analyze query: {str(e)}"}
    
    def execute_tools_for_query(self, query: str) -> Dict[str, Any]:
        """Execute appropriate tools based on the user query"""
        try:
            # First, analyze the query to determine what tools to use
            analysis = self.analyze_query(query)
            if "error" in analysis:
                return analysis
            
            # Use OpenAI to determine which tools to call and with what parameters
            tool_selection_prompt = f"""Based on this query: "{query}"

Available tools:
{json.dumps(self.tool_registry.list_tools(), indent=2)}

Determine which tool(s) to use and with what parameters. Return your response as a JSON object with this structure:
{{
    "tools_to_use": [
        {{
            "tool_name": "tool_name",
            "parameters": {{"param1": "value1", "param2": "value2"}}
        }}
    ],
    "reasoning": "explanation of why these tools were chosen"
}}

IMPORTANT: Use these exact parameter names:
- For web_search tool: use "query" parameter (not "search_query" or "search")
- For stock_price tool: use "ticker" parameter

Examples:
- For web search: {{"tool_name": "web_search", "parameters": {{"query": "your search term"}}}}
- For stock price: {{"tool_name": "stock_price", "parameters": {{"ticker": "AAPL"}}}}

For stock queries, use stock_price with the ticker symbol.
For general information, use web_search with the search query."""

            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a tool selection expert. Always respond with valid JSON."},
                    {"role": "user", "content": tool_selection_prompt}
                ],
                temperature=0.1
            )
            
            tool_selection = response.choices[0].message.content
            
            # Try to parse the JSON response
            try:
                tool_plan = json.loads(tool_selection)
            except json.JSONDecodeError:
                # Fallback: try to extract JSON from the response
                import re
                json_match = re.search(r'\{.*\}', tool_selection, re.DOTALL)
                if json_match:
                    tool_plan = json.loads(json_match.group())
                else:
                    return {"error": "Failed to parse tool selection response"}
            
            # Execute the tools
            results = {}
            for tool_info in tool_plan.get("tools_to_use", []):
                tool_name = tool_info.get("tool_name")
                parameters = tool_info.get("parameters", {})
                
                if tool_name:
                    tool_result = self.tool_registry.execute_tool(tool_name, **parameters)
                    results[tool_name] = tool_result
            
            return {
                "query": query,
                "tool_plan": tool_plan,
                "tool_results": results
            }
            
        except Exception as e:
            return {"error": f"Failed to execute tools: {str(e)}"}
    
    def generate_response(self, query: str, tool_results: Dict[str, Any]) -> str:
        """Generate a final response based on tool results"""
        try:
            # Create a prompt for generating the final response
            response_prompt = f"""Based on the user's query: "{query}"

And the results from the tools used:
{json.dumps(tool_results, indent=2)}

Generate a comprehensive, helpful response that:
1. Directly answers the user's question
2. Incorporates information from the tools used
3. Is well-structured and easy to understand
4. Cites the sources of information when appropriate

Be conversational and helpful."""

            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a helpful AI assistant that synthesizes information from tools to answer user questions."},
                    {"role": "user", "content": response_prompt}
                ],
                temperature=0.7
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            return f"Failed to generate response: {str(e)}"
    
    def process_query(self, query: str) -> Dict[str, Any]:
        """Main method to process a user query end-to-end"""
        try:
            # Execute tools based on the query
            tool_execution_result = self.execute_tools_for_query(query)
            
            if "error" in tool_execution_result:
                return tool_execution_result
            
            # Generate final response
            final_response = self.generate_response(query, tool_execution_result["tool_results"])
            
            return {
                "query": query,
                "tool_results": tool_execution_result["tool_results"],
                "response": final_response,
                "tools_used": list(tool_execution_result["tool_results"].keys())
            }
            
        except Exception as e:
            return {"error": f"Failed to process query: {str(e)}"}
