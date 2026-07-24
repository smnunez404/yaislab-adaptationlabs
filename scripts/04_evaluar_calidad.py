"""
Paso 4 (opcional): consultar la evaluacion de calidad que Adaption Labs
genera automaticamente para el dataset adaptado.

Uso:
    python scripts/04_evaluar_calidad.py <dataset_id>
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from cliente import obtener_cliente


def main():
    if len(sys.argv) < 2:
        print("Uso: python scripts/04_evaluar_calidad.py <dataset_id>")
        sys.exit(1)

    dataset_id = sys.argv[1]
    cliente = obtener_cliente()

    evaluacion = cliente.datasets.get_evaluation(dataset_id)
    print(f"Status de la evaluacion: {evaluacion.status}")

    if evaluacion.quality:
        print("Metricas de calidad:")
        print(evaluacion.quality)
    else:
        print("La evaluacion todavia no esta lista, o no se genero para este dataset.")

    if evaluacion.raw_results:
        print("\nResultados crudos disponibles en evaluacion.raw_results.")


if __name__ == "__main__":
    main()
