import redis
import json
import os
from dotenv import load_dotenv
from redis.exceptions import RedisError, ConnectionError

# Configuración de KeyDB
load_dotenv()

HOST = os.getenv("KEYDB_HOST", "localhost")
PUERTO = int(os.getenv("KEYDB_PORT", 6379))
CONTRASENA = os.getenv("KEYDB_PASSWORD") or None

cliente = redis.Redis(
    host=HOST,
    port=PUERTO,
    password=CONTRASENA,
    decode_responses=True
)


# Clase principal
class Biblioteca:

    def __init__(self):
        pass

    def agregar_libro(self, titulo, autor, genero, estado):

        try:
            id_libro = cliente.incr("libro:contador")

            libro = {
                "id": id_libro,
                "titulo": titulo,
                "autor": autor,
                "genero": genero,
                "estado": estado
            }

            cliente.set(
                f"libro:{id_libro}",
                json.dumps(libro, ensure_ascii=False)
            )

            print("\nLibro agregado correctamente.")
            print("ID asignado:", id_libro)

        except RedisError as e:
            print("Error al agregar el libro:", e)

    def listar_libros(self):

        print("\nLista de libros\n")

        try:
            encontrado = False

            for clave in cliente.scan_iter(match="libro:*"):

                if clave == "libro:contador":
                    continue

                datos = cliente.get(clave)

                if datos is None:
                    continue

                libro = json.loads(datos)
                encontrado = True

                print("ID:", libro["id"])
                print("Título:", libro["titulo"])
                print("Autor:", libro["autor"])
                print("Género:", libro["genero"])
                print("Estado:", libro["estado"])
                print("---------------------------------------")

            if not encontrado:
                print("No hay libros registrados.")

        except (RedisError, ValueError, KeyError) as e:
            print("Error al listar los libros:", e)

    def buscar_libros(self, termino):

        print("\nResultados\n")

        try:
            encontrado = False
            termino = termino.lower()

            for clave in cliente.scan_iter(match="libro:*"):

                if clave == "libro:contador":
                    continue

                datos = cliente.get(clave)

                if datos is None:
                    continue

                libro = json.loads(datos)

                if (
                    termino in libro["titulo"].lower()
                    or termino in libro["autor"].lower()
                    or termino in libro["genero"].lower()
                ):

                    encontrado = True

                    print("ID:", libro["id"])
                    print("Título:", libro["titulo"])
                    print("Autor:", libro["autor"])
                    print("Género:", libro["genero"])
                    print("Estado:", libro["estado"])
                    print("---------------------------------------")

            if not encontrado:
                print("No se encontraron libros.")

        except (RedisError, ValueError, KeyError) as e:
            print("Error al buscar libros:", e)

    def obtener_libro(self, id_libro):

        try:
            datos = cliente.get(f"libro:{id_libro}")

            if datos is None:
                return None

            libro = json.loads(datos)

            return (
                libro["id"],
                libro["titulo"],
                libro["autor"],
                libro["genero"],
                libro["estado"]
            )

        except (RedisError, ValueError, KeyError) as e:
            print("Error al obtener el libro:", e)
            return None

    def actualizar_libro(self, id_libro, titulo, autor, genero, estado):

        try:
            clave = f"libro:{id_libro}"
            datos = cliente.get(clave)

            if datos is None:
                print("No existe un libro con ese ID.")
                return

            libro = json.loads(datos)

            libro["titulo"] = titulo
            libro["autor"] = autor
            libro["genero"] = genero
            libro["estado"] = estado

            cliente.set(
                clave,
                json.dumps(libro, ensure_ascii=False)
            )

            print("Libro actualizado correctamente.")

        except (RedisError, ValueError, KeyError) as e:
            print("Error al actualizar el libro:", e)

    def eliminar_libro(self, id_libro):

        try:
            resultado = cliente.delete(f"libro:{id_libro}")

            if resultado == 0:
                print("No existe un libro con ese ID.")
                return

            print("Libro eliminado correctamente.")

        except RedisError as e:
            print("Error al eliminar el libro:", e)

    def cerrar(self):
        cliente.close()


def mostrar_menu():

    print("\nBiblioteca")
    print("1. Agregar nuevo libro")
    print("2. Actualizar información de un libro")
    print("3. Eliminar libro")
    print("4. Ver listado de libros")
    print("5. Buscar libros")
    print("6. Salir")


def agregar_libro(biblioteca):

    print("\nDatos del libro que desea agregar")

    titulo = input("Título: ").strip()
    autor = input("Autor: ").strip()
    genero = input("Género: ").strip()

    print("\nEstado de lectura:")
    print("1. Leído")
    print("2. No leído")

    opcion = input("Seleccione una opción: ").strip()

    if opcion == "1":
        estado = "leído"

    elif opcion == "2":
        estado = "no leído"

    else:
        print("Opción de estado inválida.")
        return

    if titulo == "" or autor == "" or genero == "":
        print("Todos los campos son obligatorios.")
        return

    biblioteca.agregar_libro(titulo, autor, genero, estado)


def actualizar_libro(biblioteca):

    print("\nActualizar libro")

    id_libro = input("ID del libro: ").strip()

    libro = biblioteca.obtener_libro(id_libro)

    if libro is None:
        print("No existe ese libro o el ID es inválido.")
        return

    print("\nDatos actuales:")
    print("Título:", libro[1])
    print("Autor:", libro[2])
    print("Género:", libro[3])
    print("Estado:", libro[4])

    print("\nPresione ENTER para mantener el dato actual.")

    titulo = input("Nuevo título: ").strip()
    autor = input("Nuevo autor: ").strip()
    genero = input("Nuevo género: ").strip()

    print("\nEstado:")
    print("1. Leído")
    print("2. No leído")

    opcion = input("Nuevo estado: ").strip()

    if titulo == "":
        titulo = libro[1]

    if autor == "":
        autor = libro[2]

    if genero == "":
        genero = libro[3]

    if opcion == "1":
        estado = "leído"

    elif opcion == "2":
        estado = "no leído"

    elif opcion == "":
        estado = libro[4]

    else:
        print("Opción de estado inválida.")
        return

    biblioteca.actualizar_libro(
        id_libro, titulo, autor, genero, estado
    )


def eliminar_libro(biblioteca):

    print("\nEliminar libro")

    id_libro = input("ID del libro: ").strip()

    libro = biblioteca.obtener_libro(id_libro)

    if libro is None:
        print("No existe un libro con ese ID.")
        return

    print("\nLibro seleccionado:", libro[1])

    confirmacion = input(
        "¿Está seguro de eliminarlo? (s/n): "
    ).lower()

    if confirmacion == "s":
        biblioteca.eliminar_libro(id_libro)

    else:
        print("No se eliminó el libro.")


def buscar_libros(biblioteca):

    print("\nBuscar libros")

    termino = input(
        "Ingrese título, autor o género: "
    ).strip()

    if termino == "":
        print("Debe ingresar un término de búsqueda.")
        return

    biblioteca.buscar_libros(termino)


def main():

    biblioteca = None

    try:
        # Comprobar conexión con KeyDB
        cliente.ping()

        print("Conexión con KeyDB establecida.")

        biblioteca = Biblioteca()

        while True:

            mostrar_menu()

            opcion = input(
                "Seleccione una opción: "
            ).strip()

            if opcion == "1":
                agregar_libro(biblioteca)

            elif opcion == "2":
                actualizar_libro(biblioteca)

            elif opcion == "3":
                eliminar_libro(biblioteca)

            elif opcion == "4":
                biblioteca.listar_libros()

            elif opcion == "5":
                buscar_libros(biblioteca)

            elif opcion == "6":
                print("\nAdiós.")
                break

            else:
                print("Opción inválida.")

    except KeyboardInterrupt:
        print("\nPrograma interrumpido.")

    except ConnectionError as e:
        print("\nNo se pudo conectar con KeyDB:", e)

    except RedisError as e:
        print("\nError en KeyDB:", e)

    finally:
        if biblioteca is not None:
            biblioteca.cerrar()
        else:
            cliente.close()

        print("Conexión con la base de datos cerrada.")


if __name__ == "__main__":
    main()

