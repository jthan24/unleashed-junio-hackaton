import enum


class UserRole(str, enum.Enum):
    ADMINISTRADOR = "ADMINISTRADOR"
    ALMACEN = "ALMACEN"
    INSTRUCTOR = "INSTRUCTOR"


class ItemStatus(str, enum.Enum):
    DISPONIBLE = "DISPONIBLE"
    PRESTADO = "PRESTADO"
    DAÑADO = "DAÑADO"
    DADO_DE_BAJA = "DADO_DE_BAJA"


class MovementType(str, enum.Enum):
    INGRESO = "INGRESO"
    SALIDA = "SALIDA"
    TRASLADO = "TRASLADO"
    PRESTAMO = "PRESTAMO"
    DEVOLUCION = "DEVOLUCION"
    INCIDENCIA = "INCIDENCIA"


class LoanStatus(str, enum.Enum):
    PENDIENTE = "PENDIENTE"
    DEVUELTO = "DEVUELTO"
    INCIDENCIA = "INCIDENCIA"
