from typing import TypedDict, List
from langgraph.graph import StateGraph, END
from langchain_core.messages import SystemMessage, HumanMessage
from app.services.custom_llm import SafeChatOpenAI
from app.services.custom_parser import SimplePydanticParser
from app.models.flashcard import Flashcard, Feedback
from app.services.rag_service import rag_service
from app.core.config import settings

# Define the State
class LearningState(TypedDict):
    target_word: str
    context_docs: List[str]
    flashcard: Flashcard | None
    user_input: str | None
    feedback: Feedback | None

# Initialize LLM
llm = SafeChatOpenAI(
    api_key=settings.OPENAI_API_KEY, 
    base_url=settings.OPENAI_BASE_URL,
    model="gpt-4o-mini", 
    temperature=0.7
)

# --- NODES ---

async def retrieve_context(state: LearningState):
    """Node: Retreives usage examples for the target word."""
    target = state["target_word"]
    # Provide a rich query to find usage
    docs = await rag_service.get_relevant_context(f"sentence using the word '{target}'", k=3)
    return {"context_docs": [d.page_content for d in docs]}

async def generate_card(state: LearningState):
    """Node: Generates the Flashcard using RAG context."""
    parser = SimplePydanticParser(pydantic_object=Flashcard)
    
    docs_text = "\n\n".join(state["context_docs"])
    prompt = f"""
    You are a language tutor. Create a cloze-deletion flashcard for the word: '{state['target_word']}'.
    
    Use the following real-world usage examples as inspiration/grounding, but create a NEW sentence if needed to be clear.
    CONTEXT:
    {docs_text}
    
    Output strictly in JSON matching the schema.
    {parser.get_format_instructions()}
    """
    
    response = await llm.ainvoke([HumanMessage(content=prompt)])
    # In a real app, use a proper parser with retry logic. 
    # For now assuming happy path or handled by Pydantic parser.
    try:
        flashcard = parser.parse(response.content)
        return {"flashcard": flashcard}
    except Exception as e:
        # Fallback for parsing errors
        print(f"Parsing Error: {e}")
        return {"flashcard": None}

async def evaluate_answer(state: LearningState):
    """Node: Evaluates the user's input against the correct answer."""
    card = state["flashcard"]
    user_input = state["user_input"]
    correct_answer = card.back.answer
    
    parser = SimplePydanticParser(pydantic_object=Feedback)
    
    prompt = f"""
    Evaluate the user's answer for a language learning flashcard.
    
    Target Sentence: {card.front.text} (Answer: {correct_answer})
    User Input: {user_input}
    
    Is it correct? Give a score (0.0-1.0) and helpful feedback.
    If it's a minor typo, be lenient but mention it.
    If it's a completely different valid synonym, accept it but mention the target word.
    
    {parser.get_format_instructions()}
    """
    
    response = await llm.ainvoke([HumanMessage(content=prompt)])
    try:
        feedback = parser.parse(response.content)
        return {"feedback": feedback}
    except:
        return {"feedback": Feedback(is_correct=False, score=0.0, feedback_text="Error evaluating.", correction=correct_answer)}

# --- GRAPH BUILDER ---

workflow = StateGraph(LearningState)

# Add Nodes
workflow.add_node("retrieve", retrieve_context)
workflow.add_node("generate", generate_card)

# We can separate the 'session' (Generation) from the 'review' (Evaluation)
# For the Generation Phase:
workflow.set_entry_point("retrieve")
workflow.add_edge("retrieve", "generate")
workflow.add_edge("generate", END)

# Compile Generation App
generation_app = workflow.compile()

# --- EVALUATION GRAPH ---
# Evaluation is often a separate sync step in a REST API, 
# but can be modeled here as a single-step graph or just a function call.
# We'll expose evaluate_answer as a function or simple chain for the API.
