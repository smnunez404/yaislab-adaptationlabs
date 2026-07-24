"""
Paso 0: verificar que la API key funciona y que el SDK esta bien instalado.

Uso:
    python scripts/00_verificar_conexion.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from cliente import obtener_cliente


def main():
    cliente = obtener_cliente()
    datasets = list(cliente.datasets.list(limit=5))
    print("Conexion exitosa con Adaption Labs.")
    print(f"Datasets recientes en tu cuenta (hasta 5): {len(datasets)}")
    for d in datasets:
        nombre = d.name or "(sin nombre)"
        print(f"  - {d.dataset_id}  {nombre}  status={d.status}  filas={d.row_count}")


if __name__ == "__main__":
    main()
