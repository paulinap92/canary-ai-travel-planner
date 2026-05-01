# CANARY_LOCATIONS = {
#     # "Tenerife": {"lat": 28.4636, "lon": -16.2518},
#     "Santa Cruz de Tenerife": {"lat": 28.4636, "lon": -16.2518},
#     "La Laguna": {"lat": 28.4874, "lon": -16.3159},
#     "Costa Adeje": {"lat": 28.0891, "lon": -16.7314},
#     "Puerto de la Cruz": {"lat": 28.4127, "lon": -16.5487},
#     "Teide": {"lat": 28.2724, "lon": -16.6425},
#
#     # "Gran Canaria": {"lat": 28.1235, "lon": -15.4363},
#     "Las Palmas": {"lat": 28.1235, "lon": -15.4363},
#     "Maspalomas": {"lat": 27.7606, "lon": -15.5860},
#     "Mogán": {"lat": 27.8837, "lon": -15.7238},
#
#     # "Lanzarote": {"lat": 28.9630, "lon": -13.5477},
#     "Arrecife": {"lat": 28.9630, "lon": -13.5477},
#     "Puerto del Carmen": {"lat": 28.9226, "lon": -13.6658},
#     "Playa Blanca": {"lat": 28.8610, "lon": -13.8287},
#
#     # "Fuerteventura": {"lat": 28.5004, "lon": -13.8627},
#     "Corralejo": {"lat": 28.7290, "lon": -13.8677},
#     "Puerto del Rosario": {"lat": 28.5004, "lon": -13.8627},
#     "Morro Jable": {"lat": 28.0506, "lon": -14.3513},
#
#     # "La Palma": {"lat": 28.6835, "lon": -17.7642},
#     "Santa Cruz de La Palma": {"lat": 28.6835, "lon": -17.7642},
#     "Los Llanos de Aridane": {"lat": 28.6585, "lon": -17.9182},
#
#     # "La Gomera": {"lat": 28.0916, "lon": -17.1110},
#     "San Sebastián de La Gomera": {"lat": 28.0916, "lon": -17.1110},
#
#     # "El Hierro": {"lat": 27.8067, "lon": -17.9157},
#     "Valverde": {"lat": 27.8067, "lon": -17.9157},
# }

"""Locations and island configuration for Canary Travel Planner."""

# -------------------------
# GEO LOCATIONS (DO NOT TOUCH)
# -------------------------
CANARY_LOCATIONS = {
    # Tenerife
    "Santa Cruz de Tenerife": {"lat": 28.4636, "lon": -16.2518},
    "La Laguna": {"lat": 28.4874, "lon": -16.3159},
    "Costa Adeje": {"lat": 28.0891, "lon": -16.7314},
    "Los Cristianos": {"lat": 28.0486, "lon": -16.7114},
    "Puerto de la Cruz": {"lat": 28.4127, "lon": -16.5487},
    "Garachico": {"lat": 28.3722, "lon": -16.7654},
    "El Médano": {"lat": 28.0445, "lon": -16.5360},
    "Teide": {"lat": 28.2724, "lon": -16.6425},

    # Gran Canaria
    "Las Palmas": {"lat": 28.1235, "lon": -15.4363},
    "Maspalomas": {"lat": 27.7606, "lon": -15.5860},
    "Playa del Inglés": {"lat": 27.7567, "lon": -15.5787},
    "Puerto de Mogán": {"lat": 27.8167, "lon": -15.7611},
    "Agaete": {"lat": 28.1000, "lon": -15.7000},
    "Tejeda": {"lat": 27.9940, "lon": -15.6150},
    "Arucas": {"lat": 28.1190, "lon": -15.5270},

    # Lanzarote
    "Arrecife": {"lat": 28.9630, "lon": -13.5477},
    "Puerto del Carmen": {"lat": 28.9226, "lon": -13.6658},
    "Playa Blanca": {"lat": 28.8610, "lon": -13.8287},
    "Costa Teguise": {"lat": 28.9980, "lon": -13.4920},
    "Teguise": {"lat": 29.0600, "lon": -13.5640},
    "Yaiza": {"lat": 28.9560, "lon": -13.7650},

    # Fuerteventura
    "Corralejo": {"lat": 28.7290, "lon": -13.8677},
    "Puerto del Rosario": {"lat": 28.5004, "lon": -13.8627},
    "Caleta de Fuste": {"lat": 28.3960, "lon": -13.8610},
    "Morro Jable": {"lat": 28.0506, "lon": -14.3513},
    "El Cotillo": {"lat": 28.6830, "lon": -14.0080},
    "Costa Calma": {"lat": 28.1610, "lon": -14.2260},

    # La Palma
    "Santa Cruz de La Palma": {"lat": 28.6835, "lon": -17.7642},
    "Los Llanos de Aridane": {"lat": 28.6585, "lon": -17.9182},
    "El Paso": {"lat": 28.6500, "lon": -17.8800},
    "Tazacorte": {"lat": 28.6450, "lon": -17.9330},
    "Fuencaliente": {"lat": 28.4940, "lon": -17.8460},

    # La Gomera
    "San Sebastián de La Gomera": {"lat": 28.0916, "lon": -17.1110},
    "Valle Gran Rey": {"lat": 28.0780, "lon": -17.3400},
    "Hermigua": {"lat": 28.1500, "lon": -17.1900},
    "Agulo": {"lat": 28.1830, "lon": -17.1960},

    # El Hierro
    "Valverde": {"lat": 27.8067, "lon": -17.9157},
    "La Restinga": {"lat": 27.6330, "lon": -17.9800},
    "Frontera": {"lat": 27.7530, "lon": -18.0030},
}


# -------------------------
# ISLAND CONFIG (UX + LOGIC)
# -------------------------
CANARY_ISLANDS = {
    "Tenerife": {
        "base_places": [
            "Santa Cruz de Tenerife",
            "La Laguna",
            "Costa Adeje",
            "Los Cristianos",
            "Puerto de la Cruz",
            "Garachico",
            "El Médano",
            "Teide",
        ],
        "default_urls": [
            "https://www.hellocanaryislands.com/tenerife/",
            "https://www.canarianweekly.com/category/tenerife",
            "https://tenerifefirstexcursions.com/blog/",
        ],
    },

    "Gran Canaria": {
        "base_places": [
            "Las Palmas",
            "Maspalomas",
            "Playa del Inglés",
            "Puerto de Mogán",
            "Agaete",
            "Tejeda",
            "Arucas",
        ],
        "default_urls": [
            "https://www.hellocanaryislands.com/gran-canaria/",
            "https://www.guidetocanaryislands.com/",
            "https://www.canarianweekly.com/category/gran-canaria",
        ],
    },

    "Lanzarote": {
        "base_places": [
            "Arrecife",
            "Puerto del Carmen",
            "Playa Blanca",
            "Costa Teguise",
            "Teguise",
            "Yaiza",
        ],
        "default_urls": [
            "https://www.hellocanaryislands.com/lanzarote/",
            "https://www.guidetocanaryislands.com/",
            "https://www.canarianweekly.com/category/lanzarote",
        ],
    },

    "Fuerteventura": {
        "base_places": [
            "Corralejo",
            "Puerto del Rosario",
            "Caleta de Fuste",
            "Morro Jable",
            "El Cotillo",
            "Costa Calma",
        ],
        "default_urls": [
            "https://www.hellocanaryislands.com/fuerteventura/",
            "https://www.guidetocanaryislands.com/",
            "https://www.canarianweekly.com/category/fuerteventura",
        ],
    },

    "La Palma": {
        "base_places": [
            "Santa Cruz de La Palma",
            "Los Llanos de Aridane",
            "El Paso",
            "Tazacorte",
            "Fuencaliente",
        ],
        "default_urls": [
            "https://www.hellocanaryislands.com/la-palma/",
            "https://www.guidetocanaryislands.com/",
            "https://www.canarianweekly.com/category/la-palma",
        ],
    },

    "La Gomera": {
        "base_places": [
            "San Sebastián de La Gomera",
            "Valle Gran Rey",
            "Hermigua",
            "Agulo",
        ],
        "default_urls": [
            "https://www.hellocanaryislands.com/la-gomera/",
            "https://www.guidetocanaryislands.com/",
            "https://www.canarianweekly.com/category/la-gomera",
        ],
    },

    "El Hierro": {
        "base_places": [
            "Valverde",
            "La Restinga",
            "Frontera",
        ],
        "default_urls": [
            "https://www.hellocanaryislands.com/el-hierro/",
            "https://www.guidetocanaryislands.com/",
            "https://www.canarianweekly.com/category/el-hierro",
        ],
    },
}