import yfinance as yf
from googleapiclient.discovery import build
from typing import List, Dict, Any
import json
import os

class SearchTool:
    """Tool for searching the web using Google Custom Search API"""
    
    def __init__(self):
        self.name = "web_search"
        self.description = "Search the web for current information using Google Custom Search API"
        self.api_key = os.getenv("GOOGLE_API_KEY")
        self.search_engine_id = os.getenv("GOOGLE_SEARCH_ENGINE_ID")
    
    def execute(self, query: str, max_results: int = 5) -> List[Dict[str, Any]]:
        """Execute a web search and return results"""
        try:
            # Check if API credentials are available
            if not self.api_key or not self.search_engine_id:
                return [{"error": "Google Custom Search API credentials not configured. Please set GOOGLE_API_KEY and GOOGLE_SEARCH_ENGINE_ID environment variables."}]
            
            # Create the service
            service = build("customsearch", "v1", developerKey=self.api_key)
            
            # Execute the search
            search_results = service.cse().list(
                q=query,
                cx=self.search_engine_id,
                num=min(max_results, 10)  # Google CSE allows max 10 results per request
            ).execute()
            
            # Format results
            formatted_results = []
            if 'items' in search_results:
                for item in search_results['items']:
                    formatted_results.append({
                        "title": item.get("title", ""),
                        "link": item.get("link", ""),
                        "snippet": item.get("snippet", ""),
                        "source": "Google Custom Search"
                    })
            
            return formatted_results if formatted_results else [{"error": "No search results found"}]
            
        except Exception as e:
            return [{"error": f"Search failed: {str(e)}"}]

class StockPriceTool:
    """Tool for getting stock prices using Yahoo Finance"""
    
    def __init__(self):
        self.name = "stock_price"
        self.description = "Get current stock price and basic information for a given ticker symbol using Yahoo Finance"
    
    def execute(self, ticker: str) -> Dict[str, Any]:
        """Get stock price and information for a given ticker using Yahoo Finance"""
        try:
            # Get stock info using yfinance
            stock = yf.Ticker(ticker)
            info = stock.info
            
            # Get current price data
            current_price_data = stock.history(period="1d")
            
            if current_price_data.empty:
                return {"error": f"No data found for ticker {ticker}"}
            
            latest_price = current_price_data['Close'].iloc[-1]
            previous_close = info.get("previousClose", latest_price)
            
            # Calculate change and percentage
            price_change = latest_price - previous_close
            change_percent = (price_change / previous_close * 100) if previous_close != 0 else 0
            
            result = {
                "ticker": ticker.upper(),
                "company_name": info.get("longName", ticker.upper()),
                "current_price": round(latest_price, 2),
                "previous_close": round(previous_close, 2),
                "change": round(price_change, 2),
                "change_percent": round(change_percent, 2),
                "volume": info.get("volume", "Unknown"),
                "market_cap": info.get("marketCap", "Unknown"),
                "high": round(current_price_data['High'].iloc[-1], 2) if 'High' in current_price_data else "Unknown",
                "low": round(current_price_data['Low'].iloc[-1], 2) if 'Low' in current_price_data else "Unknown",
                "open": round(current_price_data['Open'].iloc[-1], 2) if 'Open' in current_price_data else "Unknown",
                "source": "Yahoo Finance"
            }
            
            return result
            
        except Exception as e:
            return {"error": f"Failed to get stock data for {ticker}: {str(e)}"}
    
class ToolRegistry:
    """Registry for managing available tools"""
    
    def __init__(self):
        self.tools = {
            "web_search": SearchTool(),
            "stock_price": StockPriceTool()
        }
    
    def get_tool(self, tool_name: str):
        """Get a tool by name"""
        return self.tools.get(tool_name)
    
    def list_tools(self) -> List[Dict[str, str]]:
        """List all available tools with descriptions"""
        return [
            {"name": name, "description": tool.description}
            for name, tool in self.tools.items()
        ]
    
    def execute_tool(self, tool_name: str, **kwargs):
        """Execute a tool with given parameters"""
        tool = self.get_tool(tool_name)
        if tool:
            return tool.execute(**kwargs)
        else:
            return {"error": f"Tool '{tool_name}' not found"}
