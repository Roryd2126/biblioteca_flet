import flet as ft

def main(page: ft.Page):
    page.title = "Sistema de Control de Biblioteca"
    page.window_width = 1000
    page.window_height = 750
    page.scroll = ft.ScrollMode.AUTO
    page.padding = 20

    libros = []
    clientes = []

    titulo_input = ft.TextField(label="Título", width=220)
    autor_input = ft.TextField(label="Autor", width=220)
    isbn_input = ft.TextField(label="ISBN", width=180)

    inventario_view = ft.ListView(height=220, spacing=6)

    nombre_input = ft.TextField(label="Nombre", width=180)
    apellido_input = ft.TextField(label="Apellido", width=180)
    cedula_input = ft.TextField(label="Cédula / ID", width=180)

    clientes_view = ft.ListView(height=220, spacing=6)

    libro_dropdown = ft.Dropdown(label="Libro disponible", width=320)
    cliente_dropdown = ft.Dropdown(label="Cliente", width=320)
    devolver_dropdown = ft.Dropdown(label="Libro prestado", width=320)

    prestamos_view = ft.ListView(height=220, spacing=6)

    mensaje = ft.Text("")

    def actualizar_inventario():
        inventario_view.controls.clear()
        for libro in libros:
            prestado_a = ""
            if libro["cliente_id"] is not None:
                cliente = next((c for c in clientes if c["cedula"] == libro["cliente_id"]), None)
                if cliente:
                    prestado_a = f" | Prestado a: {cliente['nombre']} {cliente['apellido']}"

            inventario_view.controls.append(
                ft.Container(
                    content=ft.Text(
                        f"Título: {libro['titulo']} | Autor: {libro['autor']} | ISBN: {libro['isbn']} | Estado: {libro['estado']}{prestado_a}"
                    ),
                    padding=8,
                    border=ft.border.all(1, ft.Colors.GREY_400),
                    border_radius=8,
                )
            )

    def actualizar_clientes():
        clientes_view.controls.clear()
        for cliente in clientes:
            clientes_view.controls.append(
                ft.Container(
                    content=ft.Text(
                        f"Nombre: {cliente['nombre']} {cliente['apellido']} | Cédula: {cliente['cedula']}"
                    ),
                    padding=8,
                    border=ft.border.all(1, ft.Colors.GREY_400),
                    border_radius=8,
                )
            )

    def actualizar_dropdowns():
        libro_dropdown.options.clear()
        cliente_dropdown.options.clear()
        devolver_dropdown.options.clear()

        for libro in libros:
            if libro["estado"] == "Disponible":
                libro_dropdown.options.append(
                    ft.dropdown.Option(
                        key=libro["isbn"],
                        text=f"{libro['titulo']} ({libro['isbn']})"
                    )
                )
            else:
                devolver_dropdown.options.append(
                    ft.dropdown.Option(
                        key=libro["isbn"],
                        text=f"{libro['titulo']} ({libro['isbn']})"
                    )
                )

        for cliente in clientes:
            cliente_dropdown.options.append(
                ft.dropdown.Option(
                    key=cliente["cedula"],
                    text=f"{cliente['nombre']} {cliente['apellido']} ({cliente['cedula']})"
                )
            )

    def actualizar_prestamos():
        prestamos_view.controls.clear()
        activos = [l for l in libros if l["estado"] == "Prestado"]

        if not activos:
            prestamos_view.controls.append(ft.Text("No hay préstamos activos."))
            return

        for libro in activos:
            cliente = next((c for c in clientes if c["cedula"] == libro["cliente_id"]), None)
            if cliente:
                nombre_cliente = f"{cliente['nombre']} {cliente['apellido']}"
            else:
                nombre_cliente = "Desconocido"

            prestamos_view.controls.append(
                ft.Container(
                    content=ft.Text(
                        f"Libro: {libro['titulo']} | ISBN: {libro['isbn']} | Cliente: {nombre_cliente}"
                    ),
                    padding=8,
                    border=ft.border.all(1, ft.Colors.GREY_400),
                    border_radius=8,
                )
            )

    def registrar_libro(e):
        titulo = titulo_input.value.strip()
        autor = autor_input.value.strip()
        isbn = isbn_input.value.strip()

        if not titulo or not autor or not isbn:
            mensaje.value = "Completa todos los campos del libro."
            mensaje.color = ft.Colors.RED
            page.update()
            return

        if any(libro["isbn"] == isbn for libro in libros):
            mensaje.value = "Ya existe un libro con ese ISBN."
            mensaje.color = ft.Colors.RED
            page.update()
            return

        libros.append({
            "titulo": titulo,
            "autor": autor,
            "isbn": isbn,
            "estado": "Disponible",
            "cliente_id": None
        })

        titulo_input.value = ""
        autor_input.value = ""
        isbn_input.value = ""

        mensaje.value = "Libro registrado correctamente."
        mensaje.color = ft.Colors.GREEN

        actualizar_inventario()
        actualizar_dropdowns()
        actualizar_prestamos()
        page.update()

    def registrar_cliente(e):
        nombre = nombre_input.value.strip()
        apellido = apellido_input.value.strip()
        cedula = cedula_input.value.strip()

        if not nombre or not apellido or not cedula:
            mensaje.value = "Completa todos los campos del cliente."
            mensaje.color = ft.Colors.RED
            page.update()
            return

        if any(cliente["cedula"] == cedula for cliente in clientes):
            mensaje.value = "Ya existe un cliente con esa cédula."
            mensaje.color = ft.Colors.RED
            page.update()
            return

        clientes.append({
            "nombre": nombre,
            "apellido": apellido,
            "cedula": cedula
        })

        nombre_input.value = ""
        apellido_input.value = ""
        cedula_input.value = ""

        mensaje.value = "Cliente registrado correctamente."
        mensaje.color = ft.Colors.GREEN

        actualizar_clientes()
        actualizar_dropdowns()
        page.update()

    def prestar_libro(e):
        isbn = libro_dropdown.value
        cedula = cliente_dropdown.value

        if not isbn or not cedula:
            mensaje.value = "Selecciona un libro y un cliente."
            mensaje.color = ft.Colors.RED
            page.update()
            return

        libro = next((l for l in libros if l["isbn"] == isbn), None)

        if libro is None:
            mensaje.value = "Libro no encontrado."
            mensaje.color = ft.Colors.RED
            page.update()
            return

        if libro["estado"] != "Disponible":
            mensaje.value = "Ese libro no está disponible."
            mensaje.color = ft.Colors.RED
            page.update()
            return

        libro["estado"] = "Prestado"
        libro["cliente_id"] = cedula

        libro_dropdown.value = None
        cliente_dropdown.value = None

        mensaje.value = "Préstamo realizado correctamente."
        mensaje.color = ft.Colors.GREEN

        actualizar_inventario()
        actualizar_dropdowns()
        actualizar_prestamos()
        page.update()

    def devolver_libro(e):
        isbn = devolver_dropdown.value

        if not isbn:
            mensaje.value = "Selecciona un libro prestado."
            mensaje.color = ft.Colors.RED
            page.update()
            return

        libro = next((l for l in libros if l["isbn"] == isbn), None)

        if libro is None:
            mensaje.value = "Libro no encontrado."
            mensaje.color = ft.Colors.RED
            page.update()
            return

        libro["estado"] = "Disponible"
        libro["cliente_id"] = None

        devolver_dropdown.value = None

        mensaje.value = "Libro devuelto correctamente."
        mensaje.color = ft.Colors.GREEN

        actualizar_inventario()
        actualizar_dropdowns()
        actualizar_prestamos()
        page.update()

    btn_libro = ft.ElevatedButton("Registrar libro", on_click=registrar_libro)
    btn_cliente = ft.ElevatedButton("Registrar cliente", on_click=registrar_cliente)
    btn_prestar = ft.ElevatedButton("Realizar préstamo", on_click=prestar_libro)
    btn_devolver = ft.ElevatedButton("Devolver libro", on_click=devolver_libro)

    seccion_libros = ft.Container(
        content=ft.Column([
            ft.Text("1. Gestión de Libros", size=22, weight=ft.FontWeight.BOLD),
            ft.Row([titulo_input, autor_input, isbn_input, btn_libro], wrap=True),
            ft.Text("Inventario", weight=ft.FontWeight.BOLD),
            inventario_view
        ]),
        padding=15,
        border=ft.border.all(1, ft.Colors.BLUE_200),
        border_radius=12
    )

    seccion_clientes = ft.Container(
        content=ft.Column([
            ft.Text("2. Gestión de Clientes", size=22, weight=ft.FontWeight.BOLD),
            ft.Row([nombre_input, apellido_input, cedula_input, btn_cliente], wrap=True),
            ft.Text("Clientes registrados", weight=ft.FontWeight.BOLD),
            clientes_view
        ]),
        padding=15,
        border=ft.border.all(1, ft.Colors.GREEN_200),
        border_radius=12
    )

    seccion_prestamos = ft.Container(
        content=ft.Column([
            ft.Text("3. Préstamo de Libros", size=22, weight=ft.FontWeight.BOLD),
            ft.Row([libro_dropdown, cliente_dropdown, btn_prestar], wrap=True),
            ft.Row([devolver_dropdown, btn_devolver], wrap=True),
            ft.Text("Préstamos activos", weight=ft.FontWeight.BOLD),
            prestamos_view
        ]),
        padding=15,
        border=ft.border.all(1, ft.Colors.ORANGE_200),
        border_radius=12
    )

    page.add(
        ft.Text("Sistema de Control de Biblioteca con Flet", size=28, weight=ft.FontWeight.BOLD),
        mensaje,
        seccion_libros,
        seccion_clientes,
        seccion_prestamos
    )

ft.run(main)