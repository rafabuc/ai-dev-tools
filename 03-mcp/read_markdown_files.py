import os
import json
import argparse
from pathlib import Path


def read_markdown_files(source_dir, output_file):
    """
    Lee archivos .md y .mdx de un directorio y guarda la información en un archivo JSON.

    Args:
        source_dir: Directorio donde buscar los archivos .md y .mdx
        output_file: Nombre del archivo JSON donde guardar los resultados
    """
    # Convertir a Path para facilitar el manejo de rutas
    source_path = Path(source_dir)
    script_dir = Path(__file__).parent

    # Verificar que el directorio existe
    if not source_path.exists():
        print(f"Error: El directorio '{source_dir}' no existe")
        return

    # Lista para almacenar los resultados
    results = []

    # Buscar recursivamente todos los archivos .md y .mdx
    for ext in ['*.md', '*.mdx']:
        for file_path in source_path.rglob(ext):
            try:
                # Leer el contenido del archivo
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()

                # Calcular la ruta relativa desde el directorio del script
                try:
                    relative_route = file_path.relative_to(script_dir)
                except ValueError:
                    # Si no se puede calcular relativa al script, usar la ruta relativa al source_dir
                    relative_route = file_path.relative_to(source_path.parent)

                # Crear el objeto con la información del archivo
                file_info = {
                    "filename": file_path.name,
                    "content": content,
                    "route": str(relative_route).replace('\\', '/')
                }

                results.append(file_info)
                print(f"Procesado: {file_path.name}")

            except Exception as e:
                print(f"Error al procesar {file_path}: {str(e)}")

    # Guardar los resultados en el archivo JSON
    try:
        output_path = Path(output_file)
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)

        print(f"\n✓ Se procesaron {len(results)} archivos")
        print(f"✓ Resultados guardados en: {output_file}")

    except Exception as e:
        print(f"Error al guardar el archivo JSON: {str(e)}")


def main():
    parser = argparse.ArgumentParser(
        description='Lee archivos .md y .mdx y genera un archivo JSON con su contenido'
    )
    parser.add_argument(
        'source_dir',
        help='Directorio donde buscar los archivos .md y .mdx'
    )
    parser.add_argument(
        'output_file',
        help='Nombre del archivo JSON donde guardar los resultados'
    )

    args = parser.parse_args()

    read_markdown_files(args.source_dir, args.output_file)


if __name__ == '__main__':
    main()
