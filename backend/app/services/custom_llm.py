from openai import AsyncOpenAI
import os

class AIMessage:
    def __init__(self, content: str):
        self.content = content

class SafeChatOpenAI:
    def __init__(self, api_key: str, base_url: str = None, model: str = "gpt-4o-mini", temperature: float = 0.7):
        self.client = AsyncOpenAI(api_key=api_key, base_url=base_url)
        self.model = model
        self.temperature = temperature

    async def ainvoke(self, messages: list) -> AIMessage:
        # Convert LangChain messages to OpenAI format
        openai_messages = []
        for msg in messages:
            role = "user"
            if hasattr(msg, "type"):
                if msg.type == "system":
                    role = "system"
                elif msg.type == "ai":
                    role = "assistant"
            
            # content can be string or list (multimodal), simplifying for text
            content = msg.content
            openai_messages.append({"role": role, "content": content})

        response = await self.client.chat.completions.create(
            model=self.model,
            messages=openai_messages,
            temperature=self.temperature
        )
        
        return AIMessage(content=response.choices[0].message.content)
