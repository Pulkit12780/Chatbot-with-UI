# LangGraph Chatbot with Tool Execution & SQLite Memory

This project implements a LangGraph-powered chatbot that supports tool execution using custom functions like a calculator.  
The workflow uses conditional edges to decide when to trigger tools, enabling dynamic reasoning.  
Conversation history is persisted in a SQLite database through `SqliteSaver`.  
Built on `ChatOpenAI`, the bot can process messages, call tools, and resume threads anytime.  
