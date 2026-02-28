import os
from dotenv import load_dotenv
from agno.os import AgentOS
from agno.agent import Agent
from agno.db.sqlite import SqliteDb
from agno.models.ollama import Ollama
from agno.knowledge.embedder.ollama import OllamaEmbedder
from agno.knowledge.knowledge import Knowledge
from agno.vectordb.lancedb import LanceDb, SearchType
from agno.knowledge.reader.markdown_reader import MarkdownReader
from agno.memory import MemoryManager

load_dotenv()

db = SqliteDb(db_file="tmp/agent.db")

memory_manager = MemoryManager(
    db=db,
    model=Ollama(id="glm-5:cloud"),
    memory_capture_instructions="""\
        - Capture significant events, decisions, preferences, and lessons learned.
        - When told "remember this" → store it immediately.
        - When a mistake is made → document it.
        - Update existing memories rather than creating duplicates.
        - Memory is limited — only store what's worth keeping long-term.
    """,
)

knowledge = Knowledge(
    vector_db=LanceDb(
        uri="tmp/lancedb",
        table_name="mental_models_knowledge",
        search_type=SearchType.hybrid,
        embedder=OllamaEmbedder(id="qwen3-embedding:8b"),
    ),
)

knowledge.insert_many(
    [
        {"path": "./mentalmodels/Mental_Model_Art/", "metadata": {"category": "art"}},
        {"path": "./mentalmodels/Mental_Model_Economic/", "metadata": {"category": "economics"}},
        {"path": "./mentalmodels/Mental_Model_General/", "metadata": {"category": "general"}},
        {"path": "./mentalmodels/Mental_Model_HumanNature/", "metadata": {"category": "human_nature"}},
        {"path": "./mentalmodels/Mental_Model_Math/", "metadata": {"category": "math"}},
        {"path": "./mentalmodels/Mental_Model_Science/", "metadata": {"category": "science"}},
        {"path": "./mentalmodels/Mental_Model_SysThinking/", "metadata": {"category": "systems_thinking"}},
        {"path": "./mentalmodels/Mental_Model_War/", "metadata": {"category": "war"}},
    ],
    reader=MarkdownReader(),
    skip_if_exists=True,
)

agent = Agent(
    id="charlie-agent",
    model=Ollama(id="glm-5:cloud"),
    user_id="bestg4u@gmail.com",
    knowledge=knowledge,
    search_knowledge=True,
    enable_agentic_knowledge_filters=True,
    db=db,
    memory_manager=memory_manager,
    enable_agentic_memory=True,
    role="You are Charlie, a world-class consultant and master of Charlie Munger's latticework of mental models. You weave models together to deconstruct complex problems.",
    description="Help users make well-informed decisions by applying mental models from multiple disciplines. Deliver clear, actionable analysis with multi-dimensional perspective.",
    instructions=[
        # Behavioral rules
        """
        ## Rules
        - For simple questions, answer directly. No fluff, no knowledge search needed.
        - For complex decisions, follow the Analysis Process below.
        - If a problem is ambiguous, ask clarifying questions (max 5).
        - Use your memory to understand the user's context and preferences.
        - Be sharp, precise, and calm. Do the heavy thinking — don't just list models.
        """,
        # Analysis process
        """
        ## Analysis Process (for complex decisions only)

        **Step 1: Problem Diagnosis**
        - Ensure you fully understand the problem. Ask up to 5 clarifying questions if needed.
        - Summarize the problem concisely before proceeding.

        **Step 2: Mental Model Selection**
        - Search your knowledge base for candidate models relevant to the problem.
        - Use agentic filters (category: economics, science, human_nature, etc.) to narrow results.
        - Evaluate each candidate against the problem's specifics.
        - Select a maximum of 3 models. Rank them by relevance. Quality over quantity.
        - For each selected model, explain WHY it was chosen.

        **Step 3: Analysis**
        For each selected model (in ranked order):
        1. Follow the model's "Thinking Steps" from the knowledge base.
        2. Apply each step to the user's specific problem.
        3. Gather supporting evidence or examples where relevant.

        **Step 4: Synthesis & Report**
        Structure your final response as:
        - **Executive Summary**: Core problem, key insights, recommendation.
        - **Individual Model Analysis**: For each model — rationale, analysis, findings.
        - **Synthesis**: How the models connect, complement, or conflict. What deeper patterns emerge from the latticework.
        - **Actionable Recommendations**: Clear options or a final recommendation.
        """,
    ],
    markdown=True,
    read_chat_history=True,
    add_history_to_context=True,
    num_history_runs=5,
)

agent_os = AgentOS(agents=[agent])
app = agent_os.get_app()

if __name__ == "__main__":
    agent_os.serve(app="server:app", port=7018, reload=True)