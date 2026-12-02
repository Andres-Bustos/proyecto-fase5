# =============================================================================
# PROYECTO: Cazador de Contraseñas 
# CURSO: Programación - Fase 5
# =============================================================================

import random
import string
import tkinter as tk
from tkinter import messagebox
import os

# =============================================================================
# 1. EXCEPCIONES PERSONALIZADAS
# =============================================================================

class LongitudInvalidaError(Exception):
    pass

class DatoNoNumericoError(Exception):
    pass

class ContrasenaInvalidaError(Exception):
    pass

class LongitudMaximaError(Exception):
    """Se lanza cuando el usuario pide una longitud mayor a la capacidad del sistema."""
    pass

# =============================================================================
# 2. CLASE CONTRASEÑA 
#  

class Contrasena:
    def __init__(self, longitud):
        self.longitud = longitud
        self.valor = ""
        self.especiales = "¿i?=(/••*+-%&$#!"

    def generar(self):
        # 1. Aseguramos los 4 caracteres obligatorios
        mayuscula = random.choice(string.ascii_uppercase)
        minuscula = random.choice(string.ascii_lowercase)
        numero = random.choice(string.digits)
        especial = random.choice(self.especiales)

        # 2. Creamos una lista con todos los caracteres posibles 
        # (Mayúsculas, minúsculas, números y especiales)
        universo_caracteres = list(string.ascii_letters + string.digits + self.especiales)
        
        # 3. Filtramos los caracteres obligatorios que ya elegimos para no repetirlos
        universo_caracteres = [c for c in universo_caracteres if c not in [mayuscula, minuscula, numero, especial]]
        
        # 4. Revolvemos la bolsa de caracteres sobrantes
        random.shuffle(universo_caracteres)
        
        # 5. Tomamos exactamente los que nos faltan
        faltantes = self.longitud - 4
        relleno = universo_caracteres[:faltantes]
        
        # 6. Juntamos todo y lo revolvemos para que no sea predecible
        todos_los_caracteres = [mayuscula, minuscula, numero, especial] + relleno
        random.shuffle(todos_los_caracteres)

        self.valor = "".join(todos_los_caracteres)
        return self.valor

    def validar(self):
        if len(self.valor) != self.longitud:
            raise ContrasenaInvalidaError("La longitud no coincide.")
        if len(set(self.valor)) != len(self.valor):
            raise ContrasenaInvalidaError("La contraseña tiene caracteres repetidos.")
        if not any(c.isupper() for c in self.valor):
            raise ContrasenaInvalidaError("Falta una letra mayúscula.")
        if not any(c.islower() for c in self.valor):
            raise ContrasenaInvalidaError("Falta una letra minúscula.")
        if not any(c.isdigit() for c in self.valor):
            raise ContrasenaInvalidaError("Falta un número.")
        if not any(c in self.especiales for c in self.valor):
            raise ContrasenaInvalidaError("Falta un carácter especial.")
        return True

# =============================================================================
# 3. CLASES COFRE
# =============================================================================

class Cofre:
    def __init__(self, nombre, puntos):
        self.nombre = nombre
        self.puntos = puntos

    def obtener_descripcion(self):
        if self.puntos > 0:
            return f"Cofre {self.nombre} (+{self.puntos} pts)"
        else:
            return f"Cofre {self.nombre} ({self.puntos} pts)"

class CofreComun(Cofre):
    def __init__(self): super().__init__("Común", 10)

class CofreRaro(Cofre):
    def __init__(self): super().__init__("Raro", 25)

class CofreLegendario(Cofre):
    def __init__(self): super().__init__("Legendario", 50)

class CofreMaldito(Cofre):
    def __init__(self): super().__init__("Maldito", -20)

# =============================================================================
# 4. CLASE JUEGO CAZADOR
# =============================================================================

class JuegoCazador:
    def __init__(self):
        self.puntaje = 0
        self.rondas_jugadas = 0

    def seleccionar_cofre_aleatorio(self):
        opciones = [CofreComun(), CofreRaro(), CofreLegendario()]
        return random.choice(opciones)

    def procesar_ronda(self, entrada_longitud):
        self.rondas_jugadas += 1
        
        try:
            entrada_limpia = entrada_longitud.strip()
            if not entrada_limpia.isdigit():
                raise DatoNoNumericoError("Debes ingresar un número entero válido.")
            
            longitud = int(entrada_limpia)
            
            if longitud < 8:
                raise LongitudInvalidaError("La longitud debe ser mínimo de 8 caracteres.")
            
            # Validación de seguridad (límite máximo del universo de caracteres)
            if longitud > 80:
                raise LongitudMaximaError("La longitud máxima permitida es 80 caracteres.")
            
            contrasena = Contrasena(longitud)
            contrasena.generar()
            contrasena.validar()
            
            cofre = self.seleccionar_cofre_aleatorio()
            self.puntaje += cofre.puntos
            
            mensaje = (f"Contraseña generada: {contrasena.valor}\n\n"
                       f"Resultado: {cofre.obtener_descripcion()}\n"
                       f"Puntaje acumulado: {self.puntaje}")
            return mensaje, "exito"

        except (DatoNoNumericoError, LongitudInvalidaError, LongitudMaximaError) as e:
            cofre_maldito = CofreMaldito()
            self.puntaje += cofre_maldito.puntos
            mensaje = (f"Error: {e}\n\n"
                       f"Resultado: {cofre_maldito.obtener_descripcion()}\n"
                       f"Puntaje acumulado: {self.puntaje}")
            return mensaje, "error"

        except ContrasenaInvalidaError as e:
            cofre_maldito = CofreMaldito()
            self.puntaje += cofre_maldito.puntos
            mensaje = (f"Contraseña inválida: {e}\n\n"
                       f"Resultado: {cofre_maldito.obtener_descripcion()}\n"
                       f"Puntaje acumulado: {self.puntaje}")
            return mensaje, "error"

# =============================================================================
# 5. INTERFAZ GRAFICA CON TKINTER
# =============================================================================

class AplicacionCazador:
    def __init__(self, root):
        self.root = root
        self.root.title("Cazador de Contraseñas")
        self.root.geometry("550x600")
        self.root.configure(bg="#2C3E50")
        self.root.resizable(False, False)

        self.juego = JuegoCazador()
        self.archivo_historial = "historial_puntajes.txt"
        
        self.crear_widgets()

    def crear_widgets(self):
        frame = tk.Frame(self.root, bg="#2C3E50")
        frame.pack(pady=20, padx=20, fill="both", expand=True)

        titulo = tk.Label(frame, text="CAZADOR DE CONTRASEÑAS", 
                          font=("Arial", 18, "bold"), bg="#2C3E50", fg="#ECF0F1")
        titulo.pack(pady=(0, 10))

        self.lbl_puntaje = tk.Label(frame, text="Puntaje: 0", 
                                    font=("Arial", 16, "bold"), bg="#2C3E50", fg="#F1C40F")
        self.lbl_puntaje.pack(pady=5)

        lbl_instruccion = tk.Label(frame, text="Ingresa la longitud de la contraseña (mínimo 8):", 
                                   font=("Arial", 11), bg="#2C3E50", fg="#ECF0F1")
        lbl_instruccion.pack(pady=(15, 5))

        self.entry_longitud = tk.Entry(frame, font=("Arial", 12), justify="center", width=15,
                                       bg="white", fg="black", insertbackground="black")
        self.entry_longitud.pack(pady=5)

        btn_generar = tk.Button(frame, text="GENERAR CONTRASEÑA", 
                                font=("Arial", 11, "bold"), 
                                bg="#27AE60", fg="white", 
                                activebackground="#2ECC71", activeforeground="white",
                                cursor="hand2", width=25,
                                command=self.generar_contrasena)
        btn_generar.pack(pady=15)

        self.txt_resultado = tk.Text(frame, height=8, width=55, 
                                     font=("Consolas", 12, "bold"), 
                                     bg="#1A252F", fg="#FFFFFF",
                                     wrap="word", state="disabled",
                                     relief="flat", padx=10, pady=10)
        self.txt_resultado.pack(pady=10)

        frame_botones = tk.Frame(frame, bg="#2C3E50")
        frame_botones.pack(pady=5)

        btn_reiniciar = tk.Button(frame_botones, text="REINICIAR", 
                                  font=("Arial", 10, "bold"), 
                                  bg="#E74C3C", fg="white", 
                                  activebackground="#C0392B", activeforeground="white",
                                  cursor="hand2", width=12,
                                  command=self.reiniciar_juego)
        btn_reiniciar.grid(row=0, column=0, padx=5)

        btn_historial = tk.Button(frame_botones, text="VER HISTORIAL", 
                                  font=("Arial", 10, "bold"), 
                                  bg="#3498DB", fg="white", 
                                  activebackground="#2980B9", activeforeground="white",
                                  cursor="hand2", width=14,
                                  command=self.mostrar_historial)
        btn_historial.grid(row=0, column=1, padx=5)

        btn_salir = tk.Button(frame_botones, text="SALIR Y GUARDAR", 
                              font=("Arial", 10, "bold"), 
                              bg="#7F8C8D", fg="white", 
                              activebackground="#95A5A6", activeforeground="white",
                              cursor="hand2", width=15,
                              command=self.salir_y_guardar)
        btn_salir.grid(row=0, column=2, padx=5)

    def mostrar_mensaje(self, mensaje, tipo):
        self.txt_resultado.config(state="normal")
        self.txt_resultado.delete("1.0", tk.END)
        
        if tipo == "exito": self.txt_resultado.config(fg="#2ECC71")
        elif tipo == "error": self.txt_resultado.config(fg="#E74C3C")
        else: self.txt_resultado.config(fg="#FFFFFF")
            
        self.txt_resultado.insert(tk.END, mensaje)
        self.txt_resultado.config(state="disabled")

    def actualizar_puntaje(self):
        self.lbl_puntaje.config(text=f"Puntaje: {self.juego.puntaje}")

    def generar_contrasena(self):
        entrada = self.entry_longitud.get().strip()
        
        if not entrada:
            messagebox.showwarning("Campo vacío", "Por favor, ingresa un valor.")
            return

        mensaje, tipo = self.juego.procesar_ronda(entrada)
        self.mostrar_mensaje(mensaje, tipo)
        self.actualizar_puntaje()
        
        self.entry_longitud.delete(0, tk.END)
        self.entry_longitud.focus()

    def reiniciar_juego(self):
        if self.juego.puntaje > 0:
            guardar = messagebox.askyesno("Reiniciar", "El puntaje actual se perderá. ¿Deseas guardarlo en el historial antes de reiniciar?")
            if guardar:
                self.guardar_puntaje_en_archivo(self.juego.puntaje)

        self.juego = JuegoCazador()
        self.actualizar_puntaje()
        self.mostrar_mensaje("Juego reiniciado. Puntaje: 0", "info")
        self.entry_longitud.delete(0, tk.END)
        self.entry_longitud.focus()

    def guardar_puntaje_en_archivo(self, puntaje):
        try:
            with open(self.archivo_historial, "a", encoding="utf-8") as archivo:
                archivo.write(f"{puntaje}\n")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar el historial: {e}")

    def salir_y_guardar(self):
        if self.juego.puntaje != 0:
            respuesta = messagebox.askyesno("Salir", f"Tu puntaje final es {self.juego.puntaje}. ¿Deseas guardarlo en el historial?")
            if respuesta:
                self.guardar_puntaje_en_archivo(self.juego.puntaje)
        
        self.root.destroy()

    def mostrar_historial(self):
        ventana_historial = tk.Toplevel(self.root)
        ventana_historial.title("Historial de Puntajes")
        ventana_historial.geometry("300x400")
        ventana_historial.configure(bg="#2C3E50")
        ventana_historial.resizable(False, False)

        lbl_titulo = tk.Label(ventana_historial, text="MEJORES PUNTAJES", 
                              font=("Arial", 14, "bold"), bg="#2C3E50", fg="#F1C40F")
        lbl_titulo.pack(pady=10)

        txt_historial = tk.Text(ventana_historial, font=("Consolas", 12), 
                                bg="#1A252F", fg="white", state="disabled",
                                relief="flat", padx=10, pady=10)
        txt_historial.pack(fill="both", expand=True, padx=15, pady=10)

        if os.path.exists(self.archivo_historial):
            try:
                with open(self.archivo_historial, "r", encoding="utf-8") as archivo:
                    puntajes = [int(linea.strip()) for linea in archivo if linea.strip().isdigit()]
                
                if puntajes:
                    puntajes.sort(reverse=True)
                    top_puntajes = puntajes[:10]
                    
                    txt_historial.config(state="normal")
                    for i, p in enumerate(top_puntajes, 1):
                        txt_historial.insert(tk.END, f"{i}. {p} puntos\n")
                    txt_historial.config(state="disabled")
                else:
                    txt_historial.config(state="normal")
                    txt_historial.insert(tk.END, "No hay puntajes guardados aún.")
                    txt_historial.config(state="disabled")
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo leer el historial: {e}")
        else:
            txt_historial.config(state="normal")
            txt_historial.insert(tk.END, "No hay historial creado aún.")
            txt_historial.config(state="disabled")

# =============================================================================
# 6. PUNTO DE ENTRADA DEL PROGRAMA
# =============================================================================

if __name__ == "__main__":
    root = tk.Tk()
    app = AplicacionCazador(root)
    root.mainloop()