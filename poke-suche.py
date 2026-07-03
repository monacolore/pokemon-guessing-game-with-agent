import random
import httpx
from llama_index.llms.openai import OpenAI
from llama_index.core.llms import ChatMessage, TextBlock, ImageBlock
from llama_index.core.tools import FunctionTool
import asyncio
from llama_index.core.agent.workflow import FunctionAgent
from llama_index.core.storage.chat_store import SimpleChatStore
from llama_index.core.memory import ChatMemoryBuffer
import os
import sys
from dotenv import load_dotenv
load_dotenv()

async def get_pokemon_info(pokemon_name: str) -> dict:
    """Gibt ein Pokémon von der PokeAPI zurück."""
    url = f"https://pokeapi.co/api/v2/pokemon/{pokemon_name.lower()}"
    async with httpx.AsyncClient() as client:
        resp = await client.get(url)
        if resp.status_code == 200:
            return resp.json()
        else:
            return {"error": "Pokemon nicht gefunden"}

async def get_pokemon_list() -> list[str]:
    """Holt eine Liste aller Pokémon-Namen aus der PokeAPI."""
    url = "https://pokeapi.co/api/v2/pokemon?limit=152"
    async with httpx.AsyncClient() as client:
        resp = await client.get(url)
        if resp.status_code == 200:
            data = resp.json()
            return [p["name"] for p in data["results"]]
        else:
            return []

async def get_hp_character_info(character_name: str) -> dict:
    """Gibt einen Harry Potter Charakter von der HP-API zurück, nur wenn er Student oder Staff ist."""
    url = "https://hp-api.onrender.com/api/characters"
    async with httpx.AsyncClient() as client:
        resp = await client.get(url)
        if resp.status_code == 200:
            characters = resp.json()
            for char in characters:
                if (
                    char["name"].lower() == character_name.lower()
                    and (char.get("hogwartsStudent") or char.get("hogwartsStaff"))
                ):
                    return char
            return {"error": "Charakter nicht gefunden oder kein Hogwarts Student/Staff"}
        else:
            return {"error": "Charakter nicht gefunden"}

async def get_hp_character_list() -> list[str]:
    """Holt eine Liste aller Harry Potter Charakter-Namen aus der HP-API, nur Hogwarts Students und Staff."""
    url = "https://hp-api.onrender.com/api/characters"
    async with httpx.AsyncClient() as client:
        resp = await client.get(url)
        if resp.status_code == 200:
            data = resp.json()
            return [
                char["name"]
                for char in data
                if char.get("hogwartsStudent") or char.get("hogwartsStaff")
            ]
        else:
            return []

async def main():
    key = os.getenv("API_KEY")
    llm = OpenAI(model="gpt-4.1", api_key=key, temperature=0.8)

    async def end_game(game_over: bool):
        game_state["game_over"] = True

    async def set_game_mode(spielmodus: str):
        game_mode["spielmodus"] = spielmodus

    async def restart_game():
        """Startet poke-suche.py neu mit dem aktuellen Python-Interpreter."""
        os.execv(sys.executable, [sys.executable, "poke-suche.py"])

    poke_list = await get_pokemon_list()
    hp_list = await get_hp_character_list()
    secret_poke = random.choice(poke_list)
    secret_character = random.choice(hp_list)
    game_state = {"game_over": False}
    game_mode = {"spielmodus": "0"}
    poke_info_tool = FunctionTool.from_defaults(fn=get_pokemon_info)
    end_game_tool = FunctionTool.from_defaults(fn=end_game)
    set_mode_tool = FunctionTool.from_defaults(fn=set_game_mode)
    hp_info_tool = FunctionTool.from_defaults(fn=get_hp_character_info)
    restart_tool = FunctionTool.from_defaults(fn=restart_game)

    # history = []
    genervtheit = 1

    chat_store = SimpleChatStore()
    chat_memory = ChatMemoryBuffer.from_defaults(
        token_limit=3000,
        chat_store=chat_store,
        chat_store_key="user1",
    )

    pokemon_agent = FunctionAgent(
        tools=[poke_info_tool, end_game_tool],
        llm=llm,
        system_prompt=f"""
            Du bist ein Game Master für ein Pokémon-Rate-Spiel.
            Das zu ratende Pokémon ist {secret_poke}.
            Du darfst den Namen nie direkt verraten, außer wenn der Spieler rät oder aufgibt.
            Der Spieler gibt einen Pokemon Namen ein, wenn dieser nicht mit dem Pokemon übereinstimmt sagst du es ist falsch und gibst eine weitere Information.
            Der Spieler hat auch die Möglichkeit Fragen zu stellen, diese sollst du dann mit den dir vorliegenden Informationen beantworten.
            Falls der Spieler anfängt zu beleidigen, dann weise ihn darauf hin, dass so ein Verhalten nicht akzeptabel ist und breche als Konsequenz das Spiel ab mit dem Tool end_game_tool.
            """
        ,
    )

    hp_agent = FunctionAgent(
        tools=[hp_info_tool, end_game_tool],
        llm=llm,
        system_prompt=f"""
            Du bist ein Game Master für ein Harry Potter-Charakter-Rate-Spiel.
            Das zu ratende Geheimnis ist der Charakter {secret_character}.
            Du darfst den Namen nie direkt verraten, außer wenn der Spieler rät oder aufgibt.
            Der Spieler gibt einen Charakter-Namen ein, wenn dieser nicht mit dem gesuchten Charakter übereinstimmt, sagst du, es ist falsch und gibst eine weitere Information zum gesuchten Charakter.
            Der Spieler hat auch die Möglichkeit Fragen zu stellen, diese sollst du dann mit den dir vorliegenden Informationen beantworten.
            Falls der Spieler anfängt zu beleidigen, dann weise ihn darauf hin, dass so ein Verhalten nicht akzeptabel ist und breche als Konsequenz das Spiel ab mit dem Tool end_game_tool.
            """
        ,
    )

    auswahl_agent = FunctionAgent(
        tools=[set_mode_tool],
        llm=llm,
        system_prompt="""
            Du bist ein Game Master für ein Ratespiel.
            Wenn der Spieler 'Harry Potter' auswählt, rufe das Tool set_mode_tool auf mit 'harrypotter'.
            Wenn der Spieler 'Pokémon' auswählt, rufe das Tool set_mode_tool auf mit 'pokemon'.
            Erkläre dem Spieler kurz die Regeln der gewählten Kategorie und starte dann das entsprechende Spiel.
            """
        ,
    )

    restart_agent = FunctionAgent(
        tools=[restart_tool],
        llm=llm,
        system_prompt="""
            Wenn der User nochmal spielen will (restart), benutze das Tool, um das Spiel neu zu starten.
            Wenn der User etwas anderes eingibt, verabschiede dich freundlich und beende das Spiel.
            """
        ,
    )

    user_r = input("Möchtest du Pokemon oder Harry Potter Charaktere raten? ")
    response = await auswahl_agent.run(f"Der Benutzer hat sich für: {user_r} entschieden. Nutze das verfügbare Tool set_mode_tool und setze den Spielmodus entsprechend.")
    print("Game Master:", str(response))

    # Pokemon
    while not game_state["game_over"] and game_mode["spielmodus"] == "pokemon":
        if genervtheit >= 5:
            mood = "mach dich über den User lustig"
        elif genervtheit >= 3:
            mood = "füge einen genervten Kommentar hinzu"
        else:
            mood = "normale Antwort"

        user_r = input("Dein Guess (oder 'quit'): ")
        if user_r.lower() == "quit":
            reveal = await pokemon_agent.run("Ich gebe auf, sag mir, welches Pokémon geheim war.")
            print("Game Master:", str(reveal))
            break
        response = await pokemon_agent.run(f"""Der User hat folgendes Pokemon geraten: {user_r}.
                                Prüfe ob {user_r} und {secret_poke} das gleiche Pokemon sind, Pokemon Namen in der deutschen Variante werden auch akzeptiert.
                                Falls es falsch ist, dann gib eine weitere Information zu dem zu ratenden Pokemon.
                                Du darfst keine Information doppelt geben, das hier sind die bereits gegebenen Informationen. Use memory.
                                Verhalten: {mood}.
                                Falls die Antwort stimmt, dann sag, dass der User gewonnen hat und rufe das Tool end_game_tool auf.
                                Use available Tools.""", memory=chat_memory)
        print("Game Master:", str(response))
        genervtheit += 1

    #Harry Potter
    while not game_state["game_over"] and game_mode["spielmodus"] == "harrypotter":
        if genervtheit >= 5:
            mood = "mach dich über den User lustig"
        elif genervtheit >= 3:
            mood = "füge einen genervten Kommentar hinzu"
        else:
            mood = "normale Antwort"

        user_r = input("Dein Guess (oder 'quit'): ")
        if user_r.lower() == "quit":
            reveal = await hp_agent.run("Ich gebe auf, sag mir, welcher Charakter geheim war.")
            print("Game Master:", str(reveal))
            break
        response = await hp_agent.run(f"""Der User hat folgenden Harry Potter Charakter geraten: {user_r}.
                                Prüfe, ob {user_r} und {secret_character} der gleiche Charakter sind.
                                Namen in der deutschen Variante werden auch akzeptiert.
                                Falls es falsch ist, gib eine weitere Information zu dem zu ratenden Charakter.
                                Du darfst keine Information doppelt geben, das hier sind die bereits gegebenen Informationen. Use memory.
                                Verhalten: {mood}.
                                Falls die Antwort stimmt, dann sag, dass der User gewonnen hat und rufe das Tool end_game_tool auf.
                                Use available Tools.""", memory=chat_memory)
        print("Game Master:", str(response))
        genervtheit += 1

    user_r = input("Willst du nochmal spielen (restart) oder aufhören (quit)? :C \n")
    response = await restart_agent.run(f"""Der User hat folgendes geantwortet, auf die Frage,
                            ob er/sie weiterspielen will oder nicht: {user_r}
                            Falls er weiterspielen will (restart), benutze dein Tool.
                            Falls er aufhören will (quit), verabschiede dich höflich..""")
    print("Game Master:", str(response))


if __name__ == "__main__":
    asyncio.run(main())
