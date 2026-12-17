from app.db import init
from app.services.llm import respond


output = respond("youare a helpul assistant", "what is the capital of france")
print("LLM output:", output)

