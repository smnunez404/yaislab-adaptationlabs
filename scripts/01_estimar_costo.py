"""
Paso 1: subir un dataset y pedir una ESTIMACION de costo/tiempo antes de
correr nada de verdad. Esto no gasta creditos ni inicia el job.

Uso:
    python scripts/01_estimar_costo.py ejemplos/generacion_desde_contexto.csv

Edita COLUMN_MAPPING mas abajo para que coincida con las columnas de tu CSV.
Ver wiki/arquitectura/patrones-de-column-mapping.md en el vault para elegir
el patron correcto (generacion vs. evaluacion de una completion existente).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from cliente import obtener_cliente

# Ejemplo para el patron "generacion": pide contenido nuevo a partir de
# columnas de contexto + una instruccion comun (universal_prompt).
# No incluye "completion": pedirle al pipeline que evalue/mejore una
# completion ya existente tiende a producir respuestas conversacionales
# que ignoran la tarea real. Si tu caso es genuinamente evaluar texto
# existente, agrega "completion" pero revisa el resultado con cuidado.
COLUMN_MAPPING = {
    "context": ["texto"],
    "universal_prompt": "Genera una pregunta y respuesta basadas en este texto.",
}


def main():
    if len(sys.argv) < 2:
        print("Uso: python scripts/01_estimar_costo.py <ruta_al_csv>")
        sys.exit(1)

    ruta_csv = sys.argv[1]
    cliente = obtener_cliente()

    print(f"Subiendo {ruta_csv}...")
    subida = cliente.datasets.upload_file(ruta_csv)
    print(f"Dataset creado: {subida.dataset_id} (status={subida.status})")

    print("Pidiendo estimacion (no gasta creditos ni corre el job)...")
    estimacion = cliente.datasets.run(
        subida.dataset_id,
        column_mapping=COLUMN_MAPPING,
        estimate=True,
    )
    print(f"Creditos estimados: {estimacion.estimated_credits_consumed}")
    print(f"Minutos estimados: {estimacion.estimated_minutes}")
    print(f"\nDataset ID para el siguiente paso: {subida.dataset_id}")


if __name__ == "__main__":
    main()
