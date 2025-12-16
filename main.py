import requests
from collections import Counter

BASE_URL = "https://pokeapi.co/api/v2"

def get_json(url):
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    return response.json()

# ----------------------
# TIPOS
# ----------------------

def fire_pokemon_kanto():
    fire_type = get_json(f"{BASE_URL}/type/fire")
    kanto_ids = range(1, 152)
    return sum(1 for p in fire_type["pokemon"]
               if int(p["pokemon"]["url"].split("/")[-2]) in kanto_ids)

def water_tall_pokemon():
    water_type = get_json(f"{BASE_URL}/type/water")
    result = []
    for p in water_type["pokemon"]:
        data = get_json(p["pokemon"]["url"])
        if data["height"] > 10:
            result.append(data["name"])
    return result

# ----------------------
# EVOLUCIONES
# ----------------------

def evolution_chain(pokemon_name):
    species = get_json(f"{BASE_URL}/pokemon-species/{pokemon_name}")
    chain = get_json(species["evolution_chain"]["url"])
    evo = []
    node = chain["chain"]
    while node:
        evo.append(node["species"]["name"])
        node = node["evolves_to"][0] if node["evolves_to"] else None
    return evo

def electric_no_evolution():
    electric = get_json(f"{BASE_URL}/type/electric")
    result = []
    for p in electric["pokemon"]:
        species = get_json(p["pokemon"]["url"].replace("pokemon", "pokemon-species"))
        if not species["evolves_from_species"] and species["evolution_chain"]:
            chain = get_json(species["evolution_chain"]["url"])
            if not chain["chain"]["evolves_to"]:
                result.append(species["name"])
    return result

# ----------------------
# ESTADÍSTICAS
# ----------------------

def max_attack_johto():
    johto_ids = range(152, 252)
    max_pokemon = None
    max_attack = 0

    for i in johto_ids:
        data = get_json(f"{BASE_URL}/pokemon/{i}")
        attack = next(s["base_stat"] for s in data["stats"] if s["stat"]["name"] == "attack")
        if attack > max_attack:
            max_attack = attack
            max_pokemon = data["name"]

    return max_pokemon, max_attack

def fastest_non_legendary():
    fastest = None
    speed_max = 0

    for i in range(1, 1011):
        data = get_json(f"{BASE_URL}/pokemon/{i}")
        species = get_json(f"{BASE_URL}/pokemon-species/{i}")
        if species["is_legendary"]:
            continue

        speed = next(s["base_stat"] for s in data["stats"] if s["stat"]["name"] == "speed")
        if speed > speed_max:
            speed_max = speed
            fastest = data["name"]

    return fastest, speed_max

# ----------------------
# EXTRAS
# ----------------------

def common_grass_habitat():
    grass = get_json(f"{BASE_URL}/type/grass")
    habitats = []

    for p in grass["pokemon"]:
        species = get_json(p["pokemon"]["url"].replace("pokemon", "pokemon-species"))
        if species["habitat"]:
            habitats.append(species["habitat"]["name"])

    return Counter(habitats).most_common(1)

def lightest_pokemon():
    min_weight = float("inf")
    name = None

    for i in range(1, 1011):
        data = get_json(f"{BASE_URL}/pokemon/{i}")
        if data["weight"] < min_weight:
            min_weight = data["weight"]
            name = data["name"]

    return name, min_weight


if __name__ == "__main__":
    print("Fuego Kanto:", fire_pokemon_kanto())
    print("Agua altura > 10:", water_tall_pokemon())
    print("Evolución Charmander:", evolution_chain("charmander"))
    print("Eléctricos sin evolución:", electric_no_evolution())
    print("Mayor ataque Johto:", max_attack_johto())
    print("Más veloz no legendario:", fastest_non_legendary())
    print("Hábitat planta más común:", common_grass_habitat())
    print("Pokémon más ligero:", lightest_pokemon())