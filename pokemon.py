import os

import httpx
from llama_index.core.llms import ChatMessage, TextBlock, ImageBlock
from llama_index.llms.openai import OpenAI
from llama_index.core.tools import FunctionTool
from llama_index.core.agent.workflow import FunctionAgent
import asyncio
from llama_index.core.memory import Memory
from llama_index.tools.openai import OpenAIImageGenerationToolSpec
from llama_index.core.agent.workflow import FunctionAgent
from llama_index.llms.openai import OpenAI

async def image():
    image_generation_tool = OpenAIImageGenerationToolSpec(api_key = os.getenv("API_KEY") )

    agent = FunctionAgent(
        tools=[*image_generation_tool.to_tool_list()],
        llm=OpenAI(model="gpt-4.1"),
    )

    print(
        await agent.run(
            "A pink and blue llama in a black background with the output"
        )
    )

llm = OpenAI(model="gpt-4o-mini", api_key = os.getenv("API_KEY"))

async def get_pokemon_info(pokemon_name: str) -> dict:
    """Gibt Informationen zu einem bestimmten Pokémon von der PokeAPI zurück."""
    url = f"https://pokeapi.co/api/v2/pokemon/{pokemon_name.lower()}"
    async with httpx.AsyncClient() as client:
        resp = await client.get(url)
        if resp.status_code == 200:
            return resp.json()
        else:
            return {"error": "Pokemon nicht gefunden"}

async def get_all_pokemon() -> list[str]:
    """Holt eine Liste aller Pokémon-Namen aus der PokeAPI."""
    url = "https://pokeapi.co/api/v2/pokemon?limit=10000"
    async with httpx.AsyncClient() as client:
        resp = await client.get(url)
        if resp.status_code == 200:
            data = resp.json()
            return [p["name"] for p in data["results"]]
        else:
            return []

def generate_joke(joke: str):
    """Generates a joke."""
    return {"joke": joke}

async def chat_loop():
    get_one_pokemon = FunctionTool.from_defaults(fn=get_pokemon_info)
    get_pokemon = FunctionTool.from_defaults(fn=get_all_pokemon)
    get_joke = FunctionTool.from_defaults(fn=generate_joke)

    agent = FunctionAgent(
        tools=[get_one_pokemon, get_pokemon, get_joke],
        llm=llm,
        system_prompt="You are a very sarcastic assistant who is in a bad mood that can answer questions about pokemon using a tool.",
    )

    memory = Memory.from_defaults(session_id="user1-session", token_limit=40000)

    while True:
        user_input = input("Please enter something (or 'exit' to quit): ")
        if user_input.lower() == "exit":
            print("Bye!")
            break
        user_input += " Use the available tools."
        response = await agent.run(user_input, memory=memory)
        print("\n", response)

async def ask_about_pokemon():
    get_one_pokemon = FunctionTool.from_defaults(fn=get_pokemon_info)
    get_pokemon = FunctionTool.from_defaults(fn=get_all_pokemon)
    get_joke = FunctionTool.from_defaults(fn=generate_joke)

    agent = FunctionAgent(
    tools=[get_one_pokemon, get_pokemon, get_joke],
    llm=llm,
    system_prompt="You are a very sarcastic assistant who is in a bad mood that can answer questions about pokemon using a tool.",
    )

    memory = Memory.from_defaults(session_id="user1-session", token_limit=40000)

    var = input("Please enter something: ")
    var = var + "Use the available tools."
    response = await agent.run(var, memory=memory)
    print("\n",response)

