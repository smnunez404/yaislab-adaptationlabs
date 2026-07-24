"""
Helper compartido para inicializar el cliente de Adaption Labs desde todos los
scripts de este repo. Centraliza la carga de la API key para no repetirla.

Requiere que exista un archivo .env en la raiz del repo (copiado desde
.env.example) con la variable ADAPTION_API_KEY, o que esa variable ya este
exportada en el entorno.
"""
import os

from adaption import Adaption
from dotenv import load_dotenv


def obtener_cliente():
    load_dotenv()
    api_key = os.environ.get("ADAPTION_API_KEY")
    if not api_key or api_key.startswith("pt_live_tu_api_key"):
        raise RuntimeError(
            "No se encontro ADAPTION_API_KEY real. Copia .env.example a .env "
            "y completa tu API key (consiguela en "
            "https://adaptionlabs.ai/app/settings?tab=api_keys)."
        )
    return Adaption(api_key=api_key)
