from typing import Type, TypeVar
from pydantic import BaseModel
import json

T = TypeVar("T", bound=BaseModel)

class SimplePydanticParser:
    def __init__(self, pydantic_object: Type[T]):
        self.pydantic_object = pydantic_object

    def get_format_instructions(self) -> str:
        schema = self.pydantic_object.model_json_schema()
        return f"The output should be formatted as a JSON instance that conforms to the JSON schema below.\n\n{json.dumps(schema, indent=2)}"

    def parse(self, text: str) -> T:
        try:
            # Clean markdown code blocks
            text = text.strip()
            if text.startswith("```json"):
                text = text[7:]
            elif text.startswith("```"):
                text = text[3:]
            if text.endswith("```"):
                text = text[:-3]
            
            text = text.strip()
            return self.pydantic_object.model_validate_json(text)
        except Exception as e:
            raise ValueError(f"Failed to parse JSON: {e}")
