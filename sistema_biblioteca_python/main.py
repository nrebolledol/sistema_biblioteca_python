from datetime import date

from biblioteca.sistema import Libro, SistemaBiblioteca


def main() -> None:
    sistema = SistemaBiblioteca()

    sistema.agregar_libro(
        Libro(
            isbn="978-956-00-0001-1",
            titulo="Introducción a Python",
            autor="Ana Pérez",
        )
    )

    resultados = sistema.buscar_por_titulo("python")
    print("Resultados de búsqueda:")
    for libro in resultados:
        print(f"- {libro.titulo} | {libro.autor}")

    sistema.prestar_libro(
        isbn="978-956-00-0001-1",
        usuario_id="U001",
        fecha_prestamo=date(2026, 8, 1),
        fecha_vencimiento=date(2026, 8, 8),
    )

    multa = sistema.devolver_libro(
        isbn="978-956-00-0001-1",
        fecha_devolucion=date(2026, 8, 10),
    )

    print(f"Multa generada: ${multa}")


if __name__ == "__main__":
    main()
