#!/usr/bin/env python3
"""
Main CLI interface for the Agentic Flow system.
Users can query anything and the LLM will use appropriate tools to answer.
"""

import os
import sys
from agent import AgenticAgent
from tools import ToolRegistry

def print_banner():
    """Print a welcome banner"""
    print("=" * 60)
    print("                    AGENTIC FLOW")
    print("  Ask me anything! I can search the web and get stock info")
    print("=" * 60)

def print_available_tools():
    """Display available tools"""
    tool_registry = ToolRegistry()
    tools = tool_registry.list_tools()
    
    print("\nAvailable Tools:")
    print("-" * 40)
    for tool in tools:
        print(f"{tool['name']}: {tool['description']}")
    print("-" * 40)

def get_api_key():
    """Get OpenAI API key from user or environment"""
    api_key = os.getenv("OPENAI_API_KEY")
    
    if not api_key:
        print("\nOpenAI API key not found!")
        print("You can either:")
        print("1. Set the OPENAI_API_KEY environment variable")
        print("2. Enter it now (it won't be saved)")
        
        response = input("Would you like to enter your API key now? (y/n): ").lower()
        if response == 'y':
            api_key = input("Enter your OpenAI API key: ")
        else:
            print("\nCannot continue without API key. Exiting.")
            sys.exit(1)
    
    return api_key

def process_user_query(agent, query):
    """Process a user query and display results"""
    print(f"\nProcessing query: {query}")
    print("This may take a moment...\n")
    
    try:
        # Process the query
        result = agent.process_query(query)
        
        if "error" in result:
            print(f"Error: {result['error']}")
            return
        
        # Display tool usage
        if result.get("tools_used"):
            print(f"Tools used: {', '.join(result['tools_used'])}")
        
        # Display the response
        print("\nResponse:")
        print("-" * 40)
        print(result["response"])
        print("-" * 40)
        
        # Optionally show tool results for debugging
        response = input("\nWould you like to see the raw tool results? (y/n): ").lower()
        if response == 'y':
            print("\nTool Results:")
            print(result["tool_results"])
            
    except Exception as e:
        print(f"Unexpected error: {str(e)}")

def main():
    """Main CLI loop"""
    print_banner()
    
    # Get API key
    api_key = get_api_key()
    
    # Initialize agent
    try:
        print("\nInitializing agent...")
        agent = AgenticAgent(api_key)
        print("✓ Agent initialized successfully!")
    except Exception as e:
        print(f"Failed to initialize agent: {str(e)}")
        sys.exit(1)
    
    # Show available tools
    print_available_tools()
    
    # Main interaction loop
    print("\nReady to help! Type 'quit' to exit, 'tools' to see available tools.")
    
    while True:
        try:
            query = input("\nWhat would you like to know? ")
            
            if query.lower() in ['quit', 'exit', 'q']:
                print("\nThanks for using Agentic Flow! Goodbye!")
                break
            elif query.lower() in ['tools', 'help', 'h']:
                print_available_tools()
                continue
            elif query.strip() == '':
                continue
            
            # Process the query
            process_user_query(agent, query)
            
        except KeyboardInterrupt:
            print("\n\nInterrupted by user. Exiting...")
            break
        except EOFError:
            print("\n\nEOF reached. Exiting...")
            break
        except Exception as e:
            print(f"\nUnexpected error: {str(e)}")

if __name__ == "__main__":
    main()
