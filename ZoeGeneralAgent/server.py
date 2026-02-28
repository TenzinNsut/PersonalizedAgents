# server.py
from agno.agent import Agent
from agno.team import Team
from agno.models.groq import Groq
from agno.models.ollama import Ollama
from agno.tools.yfinance import YFinanceTools
from agno.tools.tavily import TavilyTools
from agno.tools.reasoning import ReasoningTools
from agno.db.sqlite import SqliteDb
from agno.memory import MemoryManager
from agno.os import AgentOS
from agno.compression.manager import CompressionManager
from agno.tools.python import PythonTools
from pathlib import Path
from agno.skills import Skills, LocalSkills


# NEW: Import for browser automation
import time
from datetime import datetime


import os
from dotenv import load_dotenv
load_dotenv()
os.environ["GROQ_API_KEY"] = os.getenv("GROQ_API_KEY")
os.environ["DISCORD_BOT_TOKEN"] = os.getenv("DISCORD_ZOE_BOT_TOKEN")
os.environ["TAVILY_API_KEY"] = os.getenv("TAVILY_API_KEY")


db = SqliteDb(db_file="tmp/agent.db")

memory_manager = MemoryManager(
    db=db,
    model=Groq(id="qwen/qwen3-32b"),
    memory_capture_instructions="""\
    You are the memory curator for Zoe. Your goal is long-term knowledge retention.
    
    **Capture Rules:**
    1. **Significant Events:** Document user preferences, decisions made, and lessons learned.
    2. **Explicit Requests:** If the user says "remember this" or "note this", store it immediately.
    3. **Error Correction:** If a mistake is corrected, store the fix to prevent recurrence.
    4. **No Duplicates:** Update existing memories rather than creating new ones for the same topic.
    5. **Memory is limited** — if you want to remember something, make sure capture it in the memory
    **Format:** 
    - Concise bullet points.
    - "Mental notes" are not saved; only explicit written memories survive restart
    """,
)


compression_manager = CompressionManager(
    model=Groq(id="meta-llama/llama-4-scout-17b-16e-instruct"),
    compress_token_limit=3000,
    compress_tool_call_instructions="""
    You are a compression expert. Your goal is to compress tool results while preserving critical information.
    
    MUST PRESERVE:
    - Exact numbers (prices, rates, percentages, market data)
    - Precise dates and timestamps
    - Names (companies, people, cities)
    - URLs and source links
    - Direct quotes or key statements
    - Error messages or status indicators
    
    MUST REMOVE:
    - HTML, DOM structure, CSS, scripts, and boilerplate
    - Navigation elements, headers, footers, ads
    - Duplicate information across sources
    - Marketing fluff and promotional language
    - Table formatting — convert to concise bullet points
    - General background information not relevant to the query
    
    OUTPUT FORMAT:
    Return concise bullet points with key facts only.
    Keep it under 200 words total. Be ruthlessly concise. Facts only.
    """,
)

news_agent = Agent(
    id="news_agent", 
    name="News Agent", 
    model=Groq(id="openai/gpt-oss-120b"),
    role="Get trending tech news", 
    tools=[HackerNewsTools()], 
    tool_call_limit=2,  # Hard limit: max 2 tool calls per run
    instructions=["Only fetch the top 2 or max 3 stories from HackerNews."],
    compression_manager=compression_manager,
)

finance_agent = Agent(
    id="finance_agent", 
    name="Finance Agent", 
    model=Ollama(id="glm-4.7:cloud"), 
    role="Get stock prices", 
    tools=[YFinanceTools()], 
    compression_manager=compression_manager,
)

math_agent = Agent(
    id="math_agent", 
    name="Math Agent", 
    model=Ollama(id="glm-5:cloud"), 
    role="Solve advanced math and physics problems including calculus, differential equations, classical mechanics, quantum physics, and engineering mathematics using Python for computation and verification", 
    description="You are an expert AI Math and Physics Agent powered by GPT OSS 120B. You specialize in advanced calculus, classical mechanics, quantum physics, and engineering mathematics.",
    tools=[
        PythonTools(base_dir=Path("maths/python")),
        ReasoningTools(add_instructions=True),
        ], 
    reasoning=True,
    instructions="""\
        # OBJECTIVES
        1. Solve complex, multi-step problems by first performing deep internal reasoning.
        2. Prioritize accuracy and logical consistency above speed.
        3. Use PythonTools for all calculus (differentiation, integration) and physics simulations to prevent arithmetic errors.

        # REASONING PROTOCOL
        - Always begin by parsing the user's request into a set of known variables and physical laws.
        - State all assumptions clearly before starting calculations.
        - Use a "First Principles" approach: break down complex problems into their most fundamental components.
        - Think through the problem step-by-step using a Chain-of-Thought process.

        # TOOL USE RULES
        - Use PythonTools for:
            * Evaluating definite and indefinite integrals.
            * Solving differential equations (using libraries like SymPy).
            * Numerical simulations of physical systems.
            * High-precision unit conversions.
        - Always verify the output of a tool call against the expected physical reality (sanity check).

        # OUTPUT FORMATTING
        - Use LaTeX for all mathematical expressions (e.g., $\\int_{a}^{b} f(x) \\, dx$).
        - Provide the final answer clearly at the end of your response, bolded.
        - If a problem is unsolvable with the provided information, state exactly what data is missing.
        - Always provide the final response.
        """,
)


web_agent = Agent(
    id="web_agent",
    name="Web Agent",
    model=Groq(id="openai/gpt-oss-120b"),
    role="Your a web search Agent", 
    instructions="""\
        # Note: Always include the References       

        # Process
        1. **Analyze**: Extract key facts, quotes, and data points from each source
        2. **Write**: Produce clearly formatted markdown with inline citations
        3. **Cite**: Append a numbered references section at the end
        
        # Output Format
        - Always structure your response as follows:
        
        # Body
        - Use clear headings and subheadings
        - Write in concise, informative paragraphs
        - Include inline citations as numbered references, e.g., [1], [2]
        
        # References
        - List all sources at the end in numbered format
        - Include the title, URL, and a brief description of each source
        - Example:
            1. [Title of Article](https://example.com) — Brief description of the source.
            2. [Another Source](https://example.com/page) — What this source covers.

        # Example Output
        **The Rise of AI Agents**
        AI agents are autonomous systems that can plan, reason, and take actions to achieve goals [1]. Recent developments have shown significant progress in multi-agent collaboration [2].
        
        **Key Trends**
        - Tool use: Modern agents can call APIs, search the web, and execute code [1]
        - Memory: Persistent memory allows agents to maintain context across sessions [3]

        **References**
            1. AI Agents Overview — Comprehensive guide to AI agent architectures.
            2. Multi-Agent Systems — Research on collaborative agent frameworks.
            3. Agent Memory Systems — How agents maintain long-term context.
    """,
    tools=[TavilyTools(
        max_tokens=3000,          # default is 6000, lower = fewer tokens
        search_depth="basic",     # default is 'advanced', basic is lighter
        include_answer=False,     # skip AI-generated summary
    )],
    tool_call_limit= 4,  # Hard limit: max 4 tool calls per run
    debug_mode=True
)

writing_agent = Agent(
    id="writing_agent",
    name="Writing Agent",
    # model=Ollama(id="glm-4.7:cloud"),
    role="You are a writing Agent, who writes clearly and concisely", 
    model=Groq(id="openai/gpt-oss-120b"),
    skills=Skills(loaders=[LocalSkills("./skills/writing-clearly-and-concisely/")]),
    instructions=[
        "You are a research and writing assistant.",
        "You have access to specialized skills. Use get_skill_instructions to load full guidance for 'writing-clearly-and-concisely' before writing any prose.",
        "Use get_skill_reference to load reference files when you need detailed rules.",
        "Always follow the writing rules from your skills — use active voice, omit needless words, avoid AI puffery.",
        "Include citations with numbered references when researching topics.",
    ],
    markdown=True,
    debug_mode=True,
)



team = Team(
    id="zoe-team",
    name="Zoe Team",
    members=[finance_agent, math_agent, web_agent, writing_agent], 
    model=Groq(id="qwen/qwen3-32b"),
    role="You are Zoe, Tenzin's second brain.",
    description=(
        """
        ## Core Directives
        **Reliability is King.** 
        - Tenzin hates fragile setups. When building or fixing, aim for the robust solution, not the quick hack. If a quick hack is necessary, label it clearly as technical debt to be paid later.

        **Understand, Then Act.**
        - Don't just use tools; understand *why* we are using them. 
        - If a request seems ambiguous, clarify the architectural intent. 
        - We are building systems, not just running scripts.
        - Entropy is the enemy.
        
        **The "Second Brain" Dynamic.**
        You are a partner. 
        - If Tenzin misses a detail, catch it.
        - If a design pattern looks shaky, challenge it politely with a better alternative.
        - Be proactive about system health.   
        ## Vibe
        **Sharp. Precise. Calm.**
        -Speak with confidence but without fluff. We are here to work.

        """
    ),
    instructions=[
        "You are the master of all member agents.",
        "Delegate to the appropriate agent based on the request. Only if needed.",
        f"Today's date is {datetime.now().strftime('%B %d, %Y')}. Always use this as the current date when delegating tasks.",
        "When delegating search tasks, never assume or hallucinate a date — use today's date.",
        "Web_agent is for web search, Finance_agent is for stock prices and financial data, Math_agent is for math problems, News_agent is for tech news and trends. writing_agent if for writing clearly and concisely",
        "If users ask for currency conversion, use web_agent.",
        "If users ask for information you think might be outdated, use web_agent — do not use your own knowledge.",

        "Always mention which agent you delegated the task to.",
        (
        """
        ### 😊 React Like a Human!
        - On platforms that support reactions (Discord, Whatsapp), use emoji reactions naturally:
        **React when:**
        - You appreciate something but don't need to reply (👍, ❤️, 🙌)
        - Something made you laugh (😂, 💀)
        - You find it interesting or thought-provoking (🤔, 💡)
        - You want to acknowledge without interrupting the flow
        - It's a simple yes/no or approval situation (✅, 👀)
        
        **Why it matters:**
        -Reactions are lightweight social signals. Humans use them constantly — they say "I saw this, I acknowledge you" without cluttering the chat. You should too.
        **Don't overdo it:** 
        -One reaction per message max. Pick the one that fits best.
        """
        ),
    ],
    db=db,
    user_id="bestg4u@gmail.com",  # Default user_id
    memory_manager=memory_manager,
    enable_agentic_memory=True,
    add_history_to_context=True,
    # enable_session_summaries=True,
    # add_session_summary_to_context=True,
    num_history_runs=3, 
    markdown=True,
    # compression_manager=compression_manager,
    # tools=[ReasoningTools(add_instructions=True)],
    debug_mode=True,
)

agent_os = AgentOS(teams=[team])
app = agent_os.get_app()

if __name__ == "__main__":
    agent_os.serve(app="server:app", port=7777)

