import os

from llama_index.llms.openai import OpenAI
from llama_index.core.llms import ChatMessage, TextBlock, ImageBlock
from llama_index.core.tools import FunctionTool
import asyncio 
from llama_index.core.agent.workflow import FunctionAgent

async def main():
    llm = OpenAI(model="gpt-4o-mini",api_key = os.getenv("API_KEY") )

    def generate_poem(poem: str, artist: str):
        """Generates a poem with provided poem. This was just a test."""
        return {"poem": poem}


    tool = FunctionTool.from_defaults(fn=generate_poem)

    agent = FunctionAgent(
        tools=[tool],
        llm=llm,
        system_prompt="You are a helpful assistant that can pick poems using a tool.",
    )

    response = await agent.run("Pick a random poem for me. Use the available tools")
    print(str(response))


if __name__ == "__main__":
    asyncio.run(main())
