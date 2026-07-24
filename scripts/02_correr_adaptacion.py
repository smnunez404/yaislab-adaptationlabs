"""
Paso 2: correr la adaptacion de verdad (esto SI gasta creditos).

Usa el mismo dataset_id que te devolvio 01_estimar_costo.py, y el mismo
COLUMN_MAPPING que usaste para estimar (deben coincidir).

Uso:
    python scripts/02_correr_adaptacion.py <dataset_id>
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from cliente import obtener_cliente

# Debe ser el mismo mapping que usaste en el paso de estimacion.
COLUMN_MAPPING = {
    "context": ["texto"],
    "universal_prompt": "Genera una pregunta y respuesta basadas en este texto.",
}

# 'instruction_dataset' (default): pares prompt/completion para fine-tuning
# supervisado. 'preference_pairs': genera pares chosen/rejected para DPO a
# partir de los mismos inputs (no acepta chosen/rejected ya armados como
# entrada, el pipeline los genera como salida).
TRAINING_TYPE = "instruction_dataset"


def main():
    if len(sys.argv) < 2:
        print("Uso: python scripts/02_correr_adaptacion.py <dataset_id>")
        sys.exit(1)

    dataset_id = sys.argv[1]
    cliente = obtener_cliente()

    print(f"Corriendo adaptacion real sobre {dataset_id} (esto gasta creditos)...")
    resultado = cliente.datasets.run(
        dataset_id,
        column_mapping=COLUMN_MAPPING,
        training_type=TRAINING_TYPE,
    )
    print(f"Job iniciado. run_id={resultado.run_id}")
    print(f"\nDataset ID para el siguiente paso: {dataset_id}")


if __name__ == "__main__":
    main()
