from dataclasses import dataclass
from datetime import date
from typing import Dict, List


@dataclass
class Libro:
    isbn: str
    titulo: str
    autor: str
    disponible: bool = True


@dataclass
class Prestamo:
    isbn: str
    usuario_id: str
    fecha_prestamo: date
    fecha_vencimiento: date
    fecha_devolucion: date | None = None


class LibroNoEncontradoError(Exception):
    """Se genera cuando no existe un libro con el ISBN solicitado."""


class LibroNoDisponibleError(Exception):
    """Se genera cuando un libro ya se encuentra prestado."""


class PrestamoNoEncontradoError(Exception):
    """Se genera cuando no existe un préstamo activo."""


class SistemaBiblioteca:
    """Gestiona el catálogo, los préstamos, las devoluciones y las multas."""

    MULTA_DIARIA = 500

    def __init__(self) -> None:
        self._libros: Dict[str, Libro] = {}
        self._prestamos: List[Prestamo] = []

    def agregar_libro(self, libro: Libro) -> None:
        """Agrega o actualiza un libro usando su ISBN como identificador."""
        self._libros[libro.isbn] = libro

    def buscar_por_titulo(self, texto: str) -> List[Libro]:
        """Busca libros cuyo título contenga el texto indicado."""
        termino = texto.strip().lower()

        if not termino:
            return []

        return [
            libro
            for libro in self._libros.values()
            if termino in libro.titulo.lower()
        ]

    def prestar_libro(
        self,
        isbn: str,
        usuario_id: str,
        fecha_prestamo: date,
        fecha_vencimiento: date,
    ) -> Prestamo:
        """Registra un préstamo si el libro existe y está disponible."""
        libro = self._obtener_libro(isbn)

        if not libro.disponible:
            raise LibroNoDisponibleError(
                f"El libro con ISBN {isbn} no está disponible."
            )

        if fecha_vencimiento < fecha_prestamo:
            raise ValueError(
                "La fecha de vencimiento no puede ser anterior al préstamo."
            )

        prestamo = Prestamo(
            isbn=isbn,
            usuario_id=usuario_id,
            fecha_prestamo=fecha_prestamo,
            fecha_vencimiento=fecha_vencimiento,
        )

        libro.disponible = False
        self._prestamos.append(prestamo)
        return prestamo

    def devolver_libro(self, isbn: str, fecha_devolucion: date) -> int:
        """
        Registra la devolución de un libro y retorna la multa correspondiente.
        """
        libro = self._obtener_libro(isbn)
        prestamo = self._buscar_prestamo_activo(isbn)

        if fecha_devolucion < prestamo.fecha_prestamo:
            raise ValueError(
                "La fecha de devolución no puede ser anterior al préstamo."
            )

        prestamo.fecha_devolucion = fecha_devolucion
        libro.disponible = True
        return self.calcular_multa(prestamo)

    def calcular_multa(self, prestamo: Prestamo) -> int:
        """Calcula la multa según los días de atraso."""
        if prestamo.fecha_devolucion is None:
            return 0

        dias_atraso = (
            prestamo.fecha_devolucion - prestamo.fecha_vencimiento
        ).days

        if dias_atraso <= 0:
            return 0

        return dias_atraso * self.MULTA_DIARIA

    def _obtener_libro(self, isbn: str) -> Libro:
        try:
            return self._libros[isbn]
        except KeyError as exc:
            raise LibroNoEncontradoError(
                f"No existe un libro con ISBN {isbn}."
            ) from exc

    def _buscar_prestamo_activo(self, isbn: str) -> Prestamo:
        for prestamo in self._prestamos:
            if prestamo.isbn == isbn and prestamo.fecha_devolucion is None:
                return prestamo

        raise PrestamoNoEncontradoError(
            f"No existe un préstamo activo para el ISBN {isbn}."
        )
