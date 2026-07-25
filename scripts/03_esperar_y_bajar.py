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

    # OJO: wait_for_completion() solo considera terminales los estados
    # "succeeded" y "failed". La API tiene al menos un estado mas que NO esta
    # declarado en los tipos del SDK: "awaiting_input" (aparece al importar
    # desde Hugging Face/Kaggle, cuando el dataset ya se ingirio y solo falta
    # configurarlo). Si no se chequea antes, wait_for_completion() se queda
    # esperando hasta el timeout (1 hora por defecto) sobre un dataset que en
    # realidad ya termino. Por eso se consulta el estado primero.
    estado = cliente.datasets.get_status(dataset_id)
    if estado.status == "awaiting_input":
        print(f"El dataset {dataset_id} esta en 'awaiting_input': la ingesta "
              "termino y espera configuracion (tipico de imports de "
              "HuggingFace/Kaggle). Corre primero el paso de adaptacion.")
        print(f"Filas ingeridas: {estado.row_count}")
        sys.exit(0)

    print(f"Esperando a que {dataset_id} termine de procesarse...")
    estado = cliente.datasets.wait_for_completion(dataset_id)

    if estado.status != "succeeded":
        print(f"El job termino con status={estado.status}")
        if estado.error_data:
            print(f"Detalle del error: {estado.error_data}")
        sys.exit(1)

    print(f"Listo. Filas generadas: {estado.row_count}")
    # Verificar SIEMPRE cuantas filas volvieron de verdad: el pipeline puede
    # devolver bastantes menos de las que subiste sin reportarlo como error.
    print("Verifica que este numero coincida con lo que esperabas — la "
          "plataforma puede descartar filas silenciosamente.")

    contenido = cliente.datasets.download(dataset_id, file_format=formato)
    nombre_salida = f"resultado_{dataset_id}.{formato}"
    Path(nombre_salida).write_text(contenido, encoding="utf-8")
    print(f"Descargado en: {nombre_salida}")
    print(f"\nDataset ID para evaluar calidad: {dataset_id}")


if __name__ == "__main__":
    main()
