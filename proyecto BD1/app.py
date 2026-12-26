# app.py - Sistema de Inventario completo y funcional
import os
import sqlite3
import hashlib
import datetime
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk

# -------------------- Rutas seguras --------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "InventarioBD.db")
LOGO_PATH = os.path.join(BASE_DIR, "logo.png")


# -------------------- Conexión --------------------
def conectar():
    return sqlite3.connect(DB_PATH)


# -------------------- Variables globales de sesión --------------------
usuario_global = None
rol_global = None


# -------------------- Función helper para permisos --------------------
def tiene_permiso(roles_permitidos):
    """Verifica si el usuario actual tiene alguno de los roles permitidos"""
    return rol_global in roles_permitidos


# -------------------- Login / Roles --------------------
def validar_login(usuario, clave):
    """
    Valida con MD5 (compatible con la BD actual).
    Si coincide, setea usuario_global y rol_global.
    """
    global usuario_global, rol_global
    if not usuario or not clave:
        return False

    clave_hash = hashlib.md5(clave.encode()).hexdigest()

    with conectar() as conn:
        cur = conn.cursor()
        cur.execute(
            "SELECT rol FROM usuarios WHERE nombre=? AND password=?",
            (usuario, clave_hash),
        )
        fila = cur.fetchone()

    if fila:
        usuario_global = usuario
        rol_global = fila[0]
        actualizar_ultimo_inicio(usuario_global)
        return True
    return False


def actualizar_ultimo_inicio(usuario):
    ahora = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with conectar() as conn:
        cur = conn.cursor()
        cur.execute(
            "UPDATE usuarios SET fecha_hora_ultimo_inicio=? WHERE nombre=?",
            (ahora, usuario),
        )
        conn.commit()


# -------------------- Frame: Inicio --------------------
class InicioFrame(tk.Frame):
    def __init__(self, parent, cambiar_vista, cerrar_sesion):
        super().__init__(parent)
        self.cambiar_vista = cambiar_vista
        self.cerrar_sesion = cerrar_sesion
        self._build()

    def _build(self):
        container = tk.Frame(self)
        container.pack(expand=True)

        # Logo circular con manejo de error si falta la imagen
        canvas = tk.Canvas(container, width=160, height=160, highlightthickness=0)
        canvas.create_oval(5, 5, 155, 155, fill="#7fb3ff", outline="")

        try:
            img = Image.open(LOGO_PATH)
            img = img.resize((120, 120))
            logo_img = ImageTk.PhotoImage(img)
            canvas.create_image(80, 80, image=logo_img)
            canvas.logo_img = logo_img  # evitar que el recolector de basura la borre
        except FileNotFoundError:
            canvas.create_text(80, 80, text="INV", font=("Arial", 24, "bold"), fill="white")

        canvas.pack(pady=8)

        tk.Label(container, text="Sistema de Inventario", font=("Arial", 20, "bold")).pack(pady=6)
        tk.Label(container, text="Autor: Jesús Esquer", font=("Arial", 12)).pack(pady=4)
        tk.Label(
            container,
            text=f"Sesión: {usuario_global} ({rol_global})",
            font=("Arial", 10),
            fg="blue",
        ).pack(pady=2)

        botones = tk.Frame(container)
        botones.pack(pady=18)

        tk.Button(botones, text="Inicio", width=20, command=lambda: self.cambiar_vista("inicio")).pack(pady=6)
        tk.Button(botones, text="Productos", width=20, command=lambda: self.cambiar_vista("productos")).pack(pady=6)
        tk.Button(botones, text="Almacenes", width=20, command=lambda: self.cambiar_vista("almacenes")).pack(pady=6)
        tk.Button(botones, text="Cerrar sesión", width=20, command=self.cerrar_sesion).pack(pady=12)


# -------------------- Frame: Productos --------------------
class ProductosFrame(tk.Frame):
    def __init__(self, parent, cambiar_vista):
        super().__init__(parent)
        self.cambiar_vista = cambiar_vista
        self._build()

    def _build(self):
        header = tk.Frame(self)
        header.pack(fill="x", pady=6)
        tk.Label(header, text="Productos", font=("Arial", 16, "bold")).pack(side="left", padx=8)
        tk.Button(header, text="Inicio", command=lambda: self.cambiar_vista("inicio")).pack(side="right", padx=8)

        user_info = tk.Frame(self)
        user_info.pack(fill="x", pady=4)
        tk.Label(
            user_info,
            text=f"Usuario: {usuario_global} | Rol: {rol_global}",
            font=("Arial", 10),
            fg="blue",
        ).pack(side="left", padx=8)

        # Filtros
        filtros = tk.LabelFrame(self, text="Filtros", padx=8, pady=8)
        filtros.pack(fill="x", padx=10, pady=6)

        tk.Label(filtros, text="Nombre:").grid(row=0, column=0, sticky="e", padx=4, pady=4)
        self.nombre_f = tk.Entry(filtros, width=20)
        self.nombre_f.grid(row=0, column=1, padx=4, pady=4)

        tk.Label(filtros, text="Departamento:").grid(row=0, column=2, sticky="e", padx=4, pady=4)
        self.depart_f = tk.Entry(filtros, width=20)
        self.depart_f.grid(row=0, column=3, padx=4, pady=4)

        tk.Label(filtros, text="Almacén:").grid(row=0, column=4, sticky="e", padx=4, pady=4)
        self.almacen_f = tk.Entry(filtros, width=20)
        self.almacen_f.grid(row=0, column=5, padx=4, pady=4)

        tk.Label(filtros, text="Precio min:").grid(row=1, column=0, sticky="e", padx=4, pady=4)
        self.precio_min = tk.Entry(filtros, width=12)
        self.precio_min.grid(row=1, column=1, padx=4, pady=4)

        tk.Label(filtros, text="Precio max:").grid(row=1, column=2, sticky="e", padx=4, pady=4)
        self.precio_max = tk.Entry(filtros, width=12)
        self.precio_max.grid(row=1, column=3, padx=4, pady=4)

        tk.Label(filtros, text="Cantidad min:").grid(row=2, column=0, sticky="e", padx=4, pady=4)
        self.cant_min = tk.Entry(filtros, width=12)
        self.cant_min.grid(row=2, column=1, padx=4, pady=4)

        tk.Label(filtros, text="Cantidad max:").grid(row=2, column=2, sticky="e", padx=4, pady=4)
        self.cant_max = tk.Entry(filtros, width=12)
        self.cant_max.grid(row=2, column=3, padx=4, pady=4)

        tk.Button(filtros, text="Aplicar filtros", command=self.aplicar_filtros, width=16).grid(
            row=3, column=0, columnspan=2, pady=8, padx=4
        )
        tk.Button(filtros, text="Limpiar filtros", command=self.limpiar_filtros, width=16).grid(
            row=3, column=2, columnspan=2, pady=8, padx=4
        )

        # Tabla
        tabla_frame = tk.Frame(self)
        tabla_frame.pack(fill="both", expand=True, padx=10, pady=6)

        cols = ("ID", "Nombre", "Precio", "Cantidad", "Departamento", "Almacén")
        self.tree = ttk.Treeview(tabla_frame, columns=cols, show="headings", height=16)
        vs = ttk.Scrollbar(tabla_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vs.set)
        vs.pack(side="right", fill="y")
        self.tree.pack(fill="both", expand=True, side="left")

        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, anchor="center", width=130)

        # Botones CRUD
        botones = tk.Frame(self)
        botones.pack(pady=10)

        if tiene_permiso(("ADMIN", "PRODUCTOS")):
            tk.Button(botones, text="Agregar", width=14, command=self.abrir_agregar).pack(side="left", padx=10)
            tk.Button(botones, text="Modificar", width=14, command=self.abrir_modificar).pack(side="left", padx=10)
            tk.Button(botones, text="Eliminar", width=14, command=self.eliminar).pack(side="left", padx=10)
        else:
            tk.Label(botones, text="Sin permisos para modificar productos", fg="red").pack()

        self.cargar()

    def cargar(self):
        for r in self.tree.get_children():
            self.tree.delete(r)

        query = """
        SELECT p.id, p.nombre, p.precio, p.cantidad, p.departamento, IFNULL(a.nombre, '')
        FROM productos p
        LEFT JOIN almacenes a ON p.almacen = a.id
        ORDER BY p.id ASC
        """
        with conectar() as conn:
            cur = conn.cursor()
            cur.execute(query)
            for row in cur.fetchall():
                self.tree.insert("", "end", values=row)

    def aplicar_filtros(self):
        q = []
        vals = []

        if self.nombre_f.get().strip():
            q.append(" AND p.nombre LIKE ?")
            vals.append("%" + self.nombre_f.get().strip() + "%")
        if self.depart_f.get().strip():
            q.append(" AND p.departamento LIKE ?")
            vals.append("%" + self.depart_f.get().strip() + "%")
        if self.almacen_f.get().strip():
            q.append(" AND a.nombre LIKE ?")
            vals.append("%" + self.almacen_f.get().strip() + "%")

        if self.precio_min.get().strip():
            try:
                float(self.precio_min.get().strip())
                q.append(" AND p.precio >= ?")
                vals.append(self.precio_min.get().strip())
            except ValueError:
                messagebox.showwarning("Filtro", "Precio min debe ser numérico")
                return
        if self.precio_max.get().strip():
            try:
                float(self.precio_max.get().strip())
                q.append(" AND p.precio <= ?")
                vals.append(self.precio_max.get().strip())
            except ValueError:
                messagebox.showwarning("Filtro", "Precio max debe ser numérico")
                return

        if self.cant_min.get().strip():
            try:
                int(self.cant_min.get().strip())
                q.append(" AND p.cantidad >= ?")
                vals.append(self.cant_min.get().strip())
            except ValueError:
                messagebox.showwarning("Filtro", "Cantidad min debe ser entero")
                return
        if self.cant_max.get().strip():
            try:
                int(self.cant_max.get().strip())
                q.append(" AND p.cantidad <= ?")
                vals.append(self.cant_max.get().strip())
            except ValueError:
                messagebox.showwarning("Filtro", "Cantidad max debe ser entero")
                return

        where_clause = "".join(q)
        base_query = (
            """
        SELECT p.id, p.nombre, p.precio, p.cantidad, p.departamento, IFNULL(a.nombre, '')
        FROM productos p
        LEFT JOIN almacenes a ON p.almacen = a.id
        WHERE 1=1
        """
            + where_clause
            + " ORDER BY p.id ASC"
        )

        with conectar() as conn:
            cur = conn.cursor()
            cur.execute(base_query, vals)
            rows = cur.fetchall()

        for r in self.tree.get_children():
            self.tree.delete(r)
        for row in rows:
            self.tree.insert("", "end", values=row)

    def limpiar_filtros(self):
        self.nombre_f.delete(0, tk.END)
        self.depart_f.delete(0, tk.END)
        self.almacen_f.delete(0, tk.END)
        self.precio_min.delete(0, tk.END)
        self.precio_max.delete(0, tk.END)
        self.cant_min.delete(0, tk.END)
        self.cant_max.delete(0, tk.END)
        self.cargar()

    def abrir_agregar(self):
        self._abrir_form(modo="Agregar")

    def abrir_modificar(self):
        sel = self.tree.focus()
        if not sel:
            messagebox.showwarning("Seleccionar", "Selecciona un producto para modificar")
            return
        pid = self.tree.item(sel)["values"][0]
        self._abrir_form(modo="Modificar", producto_id=pid)

    def _abrir_form(self, modo="Agregar", producto_id=None):
        win = tk.Toplevel(self)
        win.transient(self)
        win.grab_set()
        win.title(f"{modo} Producto")
        win.geometry("420x420")

        tk.Label(win, text=f"{modo} Producto", font=("Arial", 14)).pack(pady=8)

        tk.Label(win, text="Nombre:").pack(anchor="w", padx=10)
        ent_nombre = tk.Entry(win, width=40)
        ent_nombre.pack(padx=10, pady=4)

        tk.Label(win, text="Precio:").pack(anchor="w", padx=10)
        ent_precio = tk.Entry(win, width=20)
        ent_precio.pack(padx=10, pady=4)

        tk.Label(win, text="Cantidad:").pack(anchor="w", padx=10)
        ent_cantidad = tk.Entry(win, width=20)
        ent_cantidad.pack(padx=10, pady=4)

        tk.Label(win, text="Departamento:").pack(anchor="w", padx=10)
        ent_depart = tk.Entry(win, width=30)
        ent_depart.pack(padx=10, pady=4)

        tk.Label(win, text="Almacén:").pack(anchor="w", padx=10)
        combo_alm = ttk.Combobox(win, state="readonly", width=30)
        combo_alm.pack(padx=10, pady=4)

        with conectar() as conn:
            cur = conn.cursor()
            cur.execute("SELECT id, nombre FROM almacenes ORDER BY nombre")
            almacs = cur.fetchall()

        combo_map = {}
        vals = []
        for aid, an in almacs:
            key = f"{aid} - {an}"
            vals.append(key)
            combo_map[key] = aid
        combo_alm["values"] = vals

        if modo == "Modificar" and producto_id:
            with conectar() as conn:
                cur = conn.cursor()
                cur.execute(
                    "SELECT nombre, precio, cantidad, departamento, almacen FROM productos WHERE id=?",
                    (producto_id,),
                )
                row = cur.fetchone()
            if row:
                ent_nombre.insert(0, row[0])
                ent_precio.insert(0, row[1])
                ent_cantidad.insert(0, row[2])
                ent_depart.insert(0, row[3] if row[3] else "")
                if row[4]:
                    for k, v in combo_map.items():
                        if v == row[4]:
                            combo_alm.set(k)
                            break

        def guardar():
            nombre = ent_nombre.get().strip()
            if not nombre:
                messagebox.showwarning("Error", "Nombre requerido")
                return
            try:
                precio = float(ent_precio.get().strip())
            except ValueError:
                messagebox.showwarning("Error", "Precio debe ser numérico")
                return
            try:
                cantidad = int(ent_cantidad.get().strip())
            except ValueError:
                messagebox.showwarning("Error", "Cantidad debe ser entero")
                return
            departamento = ent_depart.get().strip() or None
            almacen_sel = combo_alm.get().strip()
            almacen_id = combo_map.get(almacen_sel, None)

            with conectar() as conn:
                cur = conn.cursor()
                if modo == "Agregar":
                    cur.execute(
                        """
                        INSERT INTO productos (nombre, precio, cantidad, departamento, almacen)
                        VALUES (?, ?, ?, ?, ?)
                        """,
                        (nombre, precio, cantidad, departamento, almacen_id),
                    )
                else:
                    cur.execute(
                        """
                        UPDATE productos SET nombre=?, precio=?, cantidad=?, departamento=?, almacen=?
                        WHERE id=?
                        """,
                        (nombre, precio, cantidad, departamento, almacen_id, producto_id),
                    )
                conn.commit()
            win.destroy()
            self.cargar()

        tk.Button(win, text="Guardar", width=16, command=guardar).pack(pady=12)

    def eliminar(self):
        sel = self.tree.focus()
        if not sel:
            messagebox.showwarning("Seleccionar", "Selecciona un producto para eliminar")
            return
        datos = self.tree.item(sel)["values"]
        pid, nombre = datos[0], datos[1]
        if messagebox.askyesno("Confirmar", f"¿Eliminar producto '{nombre}' (ID {pid})?"):
            with conectar() as conn:
                cur = conn.cursor()
                cur.execute("DELETE FROM productos WHERE id=?", (pid,))
                conn.commit()
            self.cargar()


# -------------------- Frame: Almacenes --------------------
class AlmacenesFrame(tk.Frame):
    def __init__(self, parent, cambiar_vista):
        super().__init__(parent)
        self.cambiar_vista = cambiar_vista
        self._build()

    def _build(self):
        header = tk.Frame(self)
        header.pack(fill="x", pady=6)
        tk.Label(header, text="Almacenes", font=("Arial", 16, "bold")).pack(side="left", padx=8)
        tk.Button(header, text="Inicio", command=lambda: self.cambiar_vista("inicio")).pack(side="right", padx=8)

        user_info = tk.Frame(self)
        user_info.pack(fill="x", pady=4)
        tk.Label(
            user_info,
            text=f"Usuario: {usuario_global} | Rol: {rol_global}",
            font=("Arial", 10),
            fg="blue",
        ).pack(side="left", padx=8)

        tabla_frame = tk.Frame(self)
        tabla_frame.pack(fill="both", expand=True, padx=10, pady=6)

        self.tree = ttk.Treeview(tabla_frame, columns=("ID", "Nombre"), show="headings", height=16)
        vs = ttk.Scrollbar(tabla_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vs.set)
        vs.pack(side="right", fill="y")
        self.tree.pack(fill="both", expand=True, side="left")

        self.tree.heading("ID", text="ID")
        self.tree.column("ID", width=120, anchor="center")
        self.tree.heading("Nombre", text="Nombre")
        self.tree.column("Nombre", width=360, anchor="center")

        botones = tk.Frame(self)
        botones.pack(pady=10)

        if tiene_permiso(("ADMIN", "ALMACENES")):
            tk.Button(botones, text="Agregar", width=14, command=self.abrir_agregar).pack(side="left", padx=8)
            tk.Button(botones, text="Modificar", width=14, command=self.abrir_modificar).pack(side="left", padx=8)
            tk.Button(botones, text="Eliminar", width=14, command=self.eliminar).pack(side="left", padx=8)
        else:
            tk.Label(botones, text="Sin permisos para modificar almacenes", fg="red").pack()

        self.cargar()

    def cargar(self):
        for r in self.tree.get_children():
            self.tree.delete(r)
        with conectar() as conn:
            cur = conn.cursor()
            cur.execute("SELECT id, nombre FROM almacenes ORDER BY id")
            for row in cur.fetchall():
                self.tree.insert("", "end", values=row)

    def abrir_agregar(self):
        self._abrir_form(modo="Agregar")

    def abrir_modificar(self):
        sel = self.tree.focus()
        if not sel:
            messagebox.showwarning("Seleccionar", "Selecciona un almacén para modificar")
            return
        aid = self.tree.item(sel)["values"][0]
        self._abrir_form(modo="Modificar", almacen_id=aid)

    def _abrir_form(self, modo="Agregar", almacen_id=None):
        win = tk.Toplevel(self)
        win.transient(self)
        win.grab_set()
        win.title(f"{modo} Almacén")
        win.geometry("360x160")

        tk.Label(win, text=f"{modo} Almacén", font=("Arial", 14)).pack(pady=8)
        tk.Label(win, text="Nombre:").pack(anchor="w", padx=10)
        ent = tk.Entry(win, width=40)
        ent.pack(padx=10, pady=6)

        if modo == "Modificar" and almacen_id:
            with conectar() as conn:
                cur = conn.cursor()
                cur.execute("SELECT nombre FROM almacenes WHERE id=?", (almacen_id,))
                r = cur.fetchone()
            if r:
                ent.insert(0, r[0])

        def guardar():
            nombre = ent.get().strip()
            if not nombre:
                messagebox.showwarning("Error", "Nombre requerido")
                return
            with conectar() as conn:
                cur = conn.cursor()
                if modo == "Agregar":
                    cur.execute("INSERT INTO almacenes (nombre) VALUES (?)", (nombre,))
                else:
                    cur.execute("UPDATE almacenes SET nombre=? WHERE id=?", (nombre, almacen_id))
                conn.commit()
            win.destroy()
            self.cargar()

        tk.Button(win, text="Guardar", width=14, command=guardar).pack(pady=8)

    def eliminar(self):
        sel = self.tree.focus()
        if not sel:
            messagebox.showwarning("Seleccionar", "Selecciona un almacén para eliminar")
            return
        aid, aname = self.tree.item(sel)["values"]
        if messagebox.askyesno("Confirmar", f"¿Eliminar almacén '{aname}' (ID {aid})?"):
            with conectar() as conn:
                cur = conn.cursor()
                cur.execute("SELECT COUNT(*) FROM productos WHERE almacen=?", (aid,))
                cnt = cur.fetchone()[0]
                if cnt > 0:
                    if not messagebox.askyesno("Atención", f"Este almacén tiene {cnt} productos. ¿Eliminar igual?"):
                        return
                cur.execute("DELETE FROM almacenes WHERE id=?", (aid,))
                conn.commit()
            self.cargar()


# -------------------- App principal --------------------
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Inventario")
        self.geometry("1000x650")
        self.container = tk.Frame(self)
        self.container.pack(fill="both", expand=True)
        self.frames = {}

    def cambiar_vista(self, nombre):
        for w in self.container.winfo_children():
            w.destroy()

        if nombre == "inicio":
            frame = InicioFrame(self.container, self.cambiar_vista, self.cerrar_sesion)
        elif nombre == "productos":
            frame = ProductosFrame(self.container, self.cambiar_vista)
        elif nombre == "almacenes":
            frame = AlmacenesFrame(self.container, self.cambiar_vista)
        else:
            frame = InicioFrame(self.container, self.cambiar_vista, self.cerrar_sesion)

        frame.pack(fill="both", expand=True)
        self.frames[nombre] = frame

    def cerrar_sesion(self):
        global usuario_global, rol_global
        usuario_global = None
        rol_global = None
        self.destroy()
        login_window()

    def cargar_vistas(self):
        self.cambiar_vista("inicio")


# -------------------- Ventana de login --------------------
def login_window():
    login_win = tk.Tk()
    login_win.title("Login")
    login_win.geometry("360x260")
    login_win.resizable(False, False)

    tk.Label(login_win, text="Iniciar sesión", font=("Arial", 16, "bold")).pack(pady=10)

    tk.Label(login_win, text="Usuario:").pack(anchor="w", padx=20)
    usuario_entry = tk.Entry(login_win)
    usuario_entry.pack(padx=20, pady=4)
    usuario_entry.focus()

    tk.Label(login_win, text="Contraseña:").pack(anchor="w", padx=20)
    pass_entry = tk.Entry(login_win, show="*")
    pass_entry.pack(padx=20, pady=4)

    def intentar(event=None):
        usuario = usuario_entry.get().strip()
        clave = pass_entry.get()
        if validar_login(usuario, clave):
            login_win.destroy()
            app = App()
            app.cargar_vistas()
            app.mainloop()
        else:
            messagebox.showerror("Error", "Usuario o contraseña incorrectos")

    pass_entry.bind("<Return>", intentar)
    tk.Button(login_win, text="Ingresar", width=16, command=intentar).pack(pady=16)
    login_win.mainloop()


# -------------------- Ejecución --------------------
if __name__ == "__main__":
    login_window()