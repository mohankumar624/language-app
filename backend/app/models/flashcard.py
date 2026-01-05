from pydantic import BaseModel, Field
from typing import List, Optional
import uuid

class FlashcardFront(BaseModel):
    text: str = Field(description="The sentence with the missing word (cloze).")
    hint: Optional[str] = Field(None, description="Context clues or grammatical hints.")

class Example(BaseModel):
    sentence: str
    translation: str

class FlashcardBack(BaseModel):
    answer: str = Field(description="The correct word to fill in the blank.")
    base_form: str = Field(description="The lemma/base form of the word.")
    explanation: str = Field(description="Grammatical or semantic explanation.")
    examples: List[Example] = Field(default_factory=list, description="Usage examples.")

class Flashcard(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    type: str = "cloze_deletion"
    front: FlashcardFront
    back: FlashcardBack
    metadata: dict = Field(default_factory=dict)
    
class UserAnswer(BaseModel):
    card_id: str
    user_input: str

class Feedback(BaseModel):
    is_correct: bool
    score: float = Field(description="0.0 to 1.0 correctness score.")
    feedback_text: str = Field(description="Explanation of what was right/wrong.")
    correction: Optional[str] = None
