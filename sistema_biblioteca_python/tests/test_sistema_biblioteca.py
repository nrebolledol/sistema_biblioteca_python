from datetime import date

import pytest

from biblioteca.sistema import (
    Libro,
    LibroNoDisponibleError,
    LibroNoEncontradoError,
    SistemaBiblioteca,
)


@pytest.fixture
def sistema() -> SistemaBiblioteca:
    biblioteca = SistemaBiblioteca()
    biblioteca.agregar_libro(
        Libro(
            isbn="978-956-00-0001-1",
            titulo="Introducción a Python",
            autor="Ana Pérez",
        )
    )
    return biblioteca


def test_buscar_libro_por_titulo(sistema: SistemaBiblioteca) -> None:
    resultados = sistema.buscar_por_titulo("python")

    assert len(resultados) == 1
    assert resultados[0].titulo == "Introducción a Python"


def test_busqueda_sin_resultados(sistema: SistemaBiblioteca) -> None:
    resultados = sistema.buscar_por_titulo("java")

    assert resultados == []


def test_prestar_libro_cambia_disponibilidad(
    sistema: SistemaBiblioteca,
) -> None:
    prestamo = sistema.prestar_libro(
        isbn="978-956-00-0001-1",
        usuario_id="U001",
        fecha_prestamo=date(2026, 8, 1),
        fecha_vencimiento=date(2026, 8, 8),
    )

    assert prestamo.usuario_id == "U001"
    assert sistema.buscar_por_titulo("python")[0].disponible is False


def test_no_permite_prestar_un_libro_dos_veces(
    sistema: SistemaBiblioteca,
) -> None:
    sistema.prestar_libro(
        isbn="978-956-00-0001-1",
        usuario_id="U001",
        fecha_prestamo=date(2026, 8, 1),
        fecha_vencimiento=date(2026, 8, 8),
    )

    with pytest.raises(LibroNoDisponibleError):
        sistema.prestar_libro(
            isbn="978-956-00-0001-1",
            usuario_id="U002",
            fecha_prestamo=date(2026, 8, 2),
            fecha_vencimiento=date(2026, 8, 9),
        )


def test_devolucion_sin_atraso_no_genera_multa(
    sistema: SistemaBiblioteca,
) -> None:
    sistema.prestar_libro(
        isbn="978-956-00-0001-1",
        usuario_id="U001",
        fecha_prestamo=date(2026, 8, 1),
        fecha_vencimiento=date(2026, 8, 8),
    )

    multa = sistema.devolver_libro(
        isbn="978-956-00-0001-1",
        fecha_devolucion=date(2026, 8, 8),
    )

    assert multa == 0


def test_devolucion_atrasada_genera_multa(
    sistema: SistemaBiblioteca,
) -> None:
    sistema.prestar_libro(
        isbn="978-956-00-0001-1",
        usuario_id="U001",
        fecha_prestamo=date(2026, 8, 1),
        fecha_vencimiento=date(2026, 8, 8),
    )

    multa = sistema.devolver_libro(
        isbn="978-956-00-0001-1",
        fecha_devolucion=date(2026, 8, 11),
    )

    assert multa == 1500


def test_error_al_prestar_libro_inexistente(
    sistema: SistemaBiblioteca,
) -> None:
    with pytest.raises(LibroNoEncontradoError):
        sistema.prestar_libro(
            isbn="ISBN-INEXISTENTE",
            usuario_id="U001",
            fecha_prestamo=date(2026, 8, 1),
            fecha_vencimiento=date(2026, 8, 8),
        )
