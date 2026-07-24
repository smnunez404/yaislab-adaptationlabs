"""
Paso 3: esperar a que termine el job y bajar el resultado.

Uso:
    python scripts/03_esperar_y_bajar.py <dataset_id> [formato]

formato puede ser: csv (default), json, jsonl, parquet
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from cliente import obtener_cliente


def main():
    if len(sys.argv) < 2:
        print("Uso: python scripts/03_esperar_y_bajar.py <dataset_id> [formato]")
        sys.exit(1)

    dataset_id = sys.argv[1]
    formato = sys.argv[2] if len(sys.argv) > 2 else "csv"
    cliente = obtener_cliente()

    print(f"Esperando a que {dataset_id} termine de procesarse...")
    estado = cliente.datasets.wait_for_completion(dataset_id)

    if estado.status != "succeeded":
        print(f"El job termino con status={estado.status}")
        if estado.error_data:
            print(f"Detalle del error: {estado.error_data}")
        sys.exit(1)

    print(f"Listo. Filas generadas: {estado.row_count}")

    contenido = cliente.datasets.download(dataset_id, file_format=formato)
    nombre_salida = f"resultado_{dataset_id}.{formato}"
    Path(nombre_salida).write_text(contenido, encoding="utf-8")
    print(f"Descargado en: {nombre_salida}")
    print(f"\nDataset ID para evaluar calidad: {dataset_id}")


if __name__ == "__main__":
    main()
