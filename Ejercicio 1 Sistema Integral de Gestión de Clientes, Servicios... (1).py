from abc import ABC, abstractmethod
from datetime import datetime

# =========================================================
# LOGS
# =========================================================

LOG_FILE = "software_fj_logs.txt"


def registrar_log(mensaje):
    with open(LOG_FILE, "a", encoding="utf-8") as archivo:
        archivo.write(f"{datetime.now()} - {mensaje}\n")


# =========================================================
# EXCEPCIONES PERSONALIZADAS
# =========================================================

class ClienteError(Exception):
    pass


class ServicioError(Exception):
    pass


class ReservaError(Exception):
    pass


# =========================================================
# CLASE ABSTRACTA PERSONA
# =========================================================

class Persona(ABC):

    @abstractmethod
    def mostrar_info(self):
        pass


# =========================================================
# CLASE CLIENTE
# =========================================================

class Cliente(Persona):

    def __init__(self, nombre, correo, telefono):

        self.set_nombre(nombre)
        self.set_correo(correo)
        self.set_telefono(telefono)

    # Encapsulación
    def set_nombre(self, nombre):
        if not nombre.strip():
            raise ClienteError("El nombre no puede estar vacío")
        self.__nombre = nombre

    def get_nombre(self):
        return self.__nombre

    def set_correo(self, correo):
        if "@" not in correo:
            raise ClienteError("Correo inválido")
        self.__correo = correo

    def get_correo(self):
        return self.__correo

    def set_telefono(self, telefono):
        if not telefono.isdigit():
            raise ClienteError("El teléfono debe contener solo números")
        self.__telefono = telefono

    def get_telefono(self):
        return self.__telefono

    def mostrar_info(self):
        return f"Cliente: {self.__nombre} | Correo: {self.__correo}"


# =========================================================
# CLASE ABSTRACTA SERVICIO
# =========================================================

class Servicio(ABC):

    def __init__(self, nombre, tarifa_base):

        if tarifa_base <= 0:
            raise ServicioError("La tarifa debe ser mayor que cero")

        self.nombre = nombre
        self.tarifa_base = tarifa_base

    @abstractmethod
    def calcular_costo(self, horas):
        pass

    @abstractmethod
    def descripcion(self):
        pass


# =========================================================
# SERVICIO: RESERVA DE SALAS
# =========================================================

class ReservaSala(Servicio):

    def __init__(self, nombre, tarifa_base, capacidad):

        super().__init__(nombre, tarifa_base)

        if capacidad <= 0:
            raise ServicioError("Capacidad inválida")

        self.capacidad = capacidad

    # Polimorfismo
    def calcular_costo(self, horas, descuento=0):

        costo = self.tarifa_base * horas

        if descuento > 0:
            costo -= costo * descuento

        return costo

    def descripcion(self):
        return f"Sala para {self.capacidad} personas"


# =========================================================
# SERVICIO: ALQUILER DE EQUIPOS
# =========================================================

class AlquilerEquipo(Servicio):

    def __init__(self, nombre, tarifa_base, tipo_equipo):

        super().__init__(nombre, tarifa_base)

        self.tipo_equipo = tipo_equipo

    # Sobrecarga usando parámetros opcionales
    def calcular_costo(self, horas, impuestos=False):

        costo = self.tarifa_base * horas

        if impuestos:
            costo *= 1.19

        return costo

    def descripcion(self):
        return f"Alquiler de equipo tipo {self.tipo_equipo}"


# =========================================================
# SERVICIO: ASESORIAS
# =========================================================

class AsesoriaEspecializada(Servicio):

    def __init__(self, nombre, tarifa_base, experto):

        super().__init__(nombre, tarifa_base)

        self.experto = experto

    def calcular_costo(self, horas, urgente=False):

        costo = self.tarifa_base * horas

        if urgente:
            costo += 50000

        return costo

    def descripcion(self):
        return f"Asesoría con experto {self.experto}"


# =========================================================
# CLASE RESERVA
# =========================================================

class Reserva:

    ESTADOS = ["Pendiente", "Confirmada", "Cancelada"]

    def __init__(self, cliente, servicio, horas):

        if horas <= 0:
            raise ReservaError("Las horas deben ser mayores a cero")

        self.cliente = cliente
        self.servicio = servicio
        self.horas = horas
        self.estado = "Pendiente"

    def confirmar(self):

        try:

            if self.estado == "Cancelada":
                raise ReservaError(
                    "No se puede confirmar una reserva cancelada"
                )

            self.estado = "Confirmada"

            registrar_log(
                f"Reserva confirmada para {self.cliente.get_nombre()}"
            )

        except ReservaError as e:
            registrar_log(f"ERROR RESERVA: {e}")
            raise

    def cancelar(self):

        try:
            self.estado = "Cancelada"

            registrar_log(
                f"Reserva cancelada para {self.cliente.get_nombre()}"
            )

        except Exception as e:
            registrar_log(f"ERROR AL CANCELAR: {e}")

    def procesar_pago(self):

        try:

            costo = self.servicio.calcular_costo(self.horas)

        except TypeError as e:

            # Encadenamiento de excepciones
            raise ReservaError(
                "Error procesando el pago del servicio"
            ) from e

        else:

            registrar_log(
                f"Pago procesado correctamente: ${costo}"
            )

            return costo

        finally:
            registrar_log("Finalizó intento de procesamiento de pago")

    def mostrar_reserva(self):

        return (
            f"Cliente: {self.cliente.get_nombre()} | "
            f"Servicio: {self.servicio.nombre} | "
            f"Horas: {self.horas} | "
            f"Estado: {self.estado}"
        )


# =========================================================
# SISTEMA SOFTWARE FJ
# =========================================================

class SoftwareFJ:

    def __init__(self):

        self.clientes = []
        self.servicios = []
        self.reservas = []

    # =====================================================
    # CLIENTES
    # =====================================================

    def registrar_cliente(self, cliente):

        try:

            if not isinstance(cliente, Cliente):
                raise ClienteError("Objeto cliente inválido")

            self.clientes.append(cliente)

            registrar_log(
                f"Cliente registrado: {cliente.get_nombre()}"
            )

        except ClienteError as e:
            registrar_log(f"ERROR CLIENTE: {e}")
            print("ERROR:", e)

    # =====================================================
    # SERVICIOS
    # =====================================================

    def agregar_servicio(self, servicio):

        try:

            if not isinstance(servicio, Servicio):
                raise ServicioError("Servicio inválido")

            self.servicios.append(servicio)

            registrar_log(
                f"Servicio agregado: {servicio.nombre}"
            )

        except ServicioError as e:
            registrar_log(f"ERROR SERVICIO: {e}")
            print("ERROR:", e)

    # =====================================================
    # RESERVAS
    # =====================================================

    def crear_reserva(self, reserva):

        try:

            if not isinstance(reserva, Reserva):
                raise ReservaError("Reserva inválida")

            self.reservas.append(reserva)

            registrar_log("Reserva creada correctamente")

        except ReservaError as e:
            registrar_log(f"ERROR RESERVA: {e}")
            print("ERROR:", e)

    # =====================================================
    # MOSTRAR INFORMACIÓN
    # =====================================================

    def mostrar_clientes(self):

        print("\n===== CLIENTES =====")

        for cliente in self.clientes:
            print(cliente.mostrar_info())

    def mostrar_servicios(self):

        print("\n===== SERVICIOS =====")

        for servicio in self.servicios:
            print(
                f"{servicio.nombre} - {servicio.descripcion()}"
            )

    def mostrar_reservas(self):

        print("\n===== RESERVAS =====")

        for reserva in self.reservas:
            print(reserva.mostrar_reserva())


# =========================================================
# SIMULACIÓN DE OPERACIONES
# =========================================================

def simulacion():

    sistema = SoftwareFJ()

    print("\n=========== SOFTWARE FJ ===========")

    # -----------------------------------------------------
    # 1. Cliente válido
    # -----------------------------------------------------
    

    try:
        cliente1 = Cliente(
            "Carlos Perez",
            "carlos@gmail.com",
            "3124567890"
        )

        sistema.registrar_cliente(cliente1)

    except Exception as e:
        registrar_log(f"ERROR GENERAL: {e}")

    # -----------------------------------------------------
    # 2. Cliente inválido
    # -----------------------------------------------------

    try:
        cliente2 = Cliente(
            "",
            "correo_invalido",
            "ABC123"
        )

        sistema.registrar_cliente(cliente2)

    except Exception as e:
        registrar_log(f"ERROR CLIENTE INVÁLIDO: {e}")
        print("Cliente inválido detectado")

    # -----------------------------------------------------
    # 3. Servicio válido
    # -----------------------------------------------------

    try:
        sala = ReservaSala(
            "Sala Premium",
            80000,
            20
        )

        sistema.agregar_servicio(sala)

    except Exception as e:
        registrar_log(f"ERROR SERVICIO: {e}")

    # -----------------------------------------------------
    # 4. Servicio inválido
    # -----------------------------------------------------

    try:
        servicio_invalido = ReservaSala(
            "Sala Mala",
            -100,
            0
        )

        sistema.agregar_servicio(servicio_invalido)

    except Exception as e:
        registrar_log(f"ERROR SERVICIO INVÁLIDO: {e}")
        print("Servicio inválido detectado")

    # -----------------------------------------------------
    # 5. Segundo servicio válido
    # -----------------------------------------------------

    try:
        equipo = AlquilerEquipo("Computadores", 40000, "Portátiles")

        sistema.agregar_servicio(equipo)

    except Exception as e:
        registrar_log(f"ERROR: {e}")

    # -----------------------------------------------------
    # 6. Tercer servicio válido
    # -----------------------------------------------------

    try:
        asesoria = AsesoriaEspecializada(
            "Consultoría TI",
            120000,
            "Ingeniero Senior"
        )

        sistema.agregar_servicio(asesoria)

    except Exception as e:
        registrar_log(f"ERROR: {e}")

    # -----------------------------------------------------
    # 7. Reserva válida
    # -----------------------------------------------------

    try:
        reserva1 = Reserva(cliente1, sala, 3)

        sistema.crear_reserva(reserva1)

        reserva1.confirmar()

        print("Pago:", reserva1.procesar_pago())

    except Exception as e:
        registrar_log(f"ERROR RESERVA 1: {e}")

    # -----------------------------------------------------
    # 8. Reserva inválida
    # -----------------------------------------------------

    try:
        reserva2 = Reserva(cliente1, equipo, -5)

        sistema.crear_reserva(reserva2)

    except Exception as e:
        registrar_log(f"ERROR RESERVA INVÁLIDA: {e}")
        print("Reserva inválida detectada")

    # -----------------------------------------------------
    # 9. Cancelación de reserva
    # -----------------------------------------------------

    try:
        reserva1.cancelar()

    except Exception as e:
        registrar_log(f"ERROR CANCELACIÓN: {e}")

    # -----------------------------------------------------
    # 10. Confirmar reserva cancelada
    # -----------------------------------------------------

    try:
        reserva1.confirmar()

    except Exception as e:
        registrar_log(f"ERROR CONFIRMACIÓN: {e}")
        print("No se pudo confirmar reserva cancelada")

    # -----------------------------------------------------
    # MOSTRAR DATOS
    # -----------------------------------------------------

    sistema.mostrar_clientes()
    sistema.mostrar_servicios()
    sistema.mostrar_reservas()

    print("\nSistema ejecutado correctamente.")
    print(f"Logs guardados en: {LOG_FILE}")


# =========================================================
# EJECUCIÓN PRINCIPAL
# =========================================================

if __name__ == "__main__":

    simulacion()