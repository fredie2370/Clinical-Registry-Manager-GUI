"""
Sistema de Gestión de Expedientes - Detección de Diabetes
Versión con Google Sheets para trabajo colaborativo en tiempo real
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import pandas as pd
from datetime import datetime
import os
import gspread
from google.oauth2.service_account import Credentials
import time


class SistemaExpedientes:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Gestión de Expedientes - Diabetes (Cloud)")
        self.root.geometry("900x700")
        
        # Variables de datos
        self.lista_diabetes = []  # Lista de expedientes con diabetes (local)
        self.ruta_lista_diabetes = None
        self.gc = None  # Cliente de Google Sheets
        self.sheet = None  # Hoja de Google Sheets
        self.df_trabajo = None  # DataFrame de trabajo (sincronizado con Google Sheets)
        self.credenciales_path = None
        
        # Configurar estilo
        self.configurar_estilo()
        
        # Crear interfaz
        self.crear_interfaz()
        
        # Timer para auto-refresh
        self.auto_refresh_activo = False
        
    def configurar_estilo(self):
        """Configura el estilo de la interfaz"""
        style = ttk.Style()
        style.theme_use('clam')
        
    def crear_interfaz(self):
        """Crea todos los elementos de la interfaz"""
        # Frame principal
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Título
        titulo = ttk.Label(main_frame, text="Sistema de Gestión de Expedientes (Cloud)", 
                          font=('Arial', 16, 'bold'))
        titulo.grid(row=0, column=0, columnspan=3, pady=10)
        
        # Sección de carga de archivos
        self.crear_seccion_archivos(main_frame)
        
        # Sección de entrada de datos
        self.crear_seccion_entrada(main_frame)
        
        # Sección de botones de acción
        self.crear_seccion_botones(main_frame)
        
        # Sección de información y estado
        self.crear_seccion_info(main_frame)
        
    def crear_seccion_archivos(self, parent):
        """Crea la sección de carga de archivos"""
        frame = ttk.LabelFrame(parent, text="Configuración de Bases de Datos", padding="10")
        frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        # Credenciales Google
        ttk.Label(frame, text="Credenciales Google:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.lbl_credenciales = ttk.Label(frame, text="No cargadas", foreground="red")
        self.lbl_credenciales.grid(row=0, column=1, sticky=tk.W, padx=5)
        btn_credenciales = ttk.Button(frame, text="Cargar Credenciales", 
                                      command=self.cargar_credenciales)
        btn_credenciales.grid(row=0, column=2, padx=5)
        
        # Google Sheets
        ttk.Label(frame, text="Google Sheets (Trabajo):").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.lbl_sheets = ttk.Label(frame, text="No conectado", foreground="red")
        self.lbl_sheets.grid(row=1, column=1, sticky=tk.W, padx=5)
        btn_conectar = ttk.Button(frame, text="Conectar/Crear Sheet", 
                                 command=self.conectar_google_sheets)
        btn_conectar.grid(row=1, column=2, padx=5)
        
        # Auto-refresh
        self.var_auto_refresh = tk.BooleanVar(value=True)
        chk_refresh = ttk.Checkbutton(frame, text="Auto-actualizar cada 10 seg", 
                                     variable=self.var_auto_refresh,
                                     command=self.toggle_auto_refresh)
        chk_refresh.grid(row=1, column=3, padx=5)
        
        # Lista de diabetes (local)
        ttk.Label(frame, text="Lista de Diabetes (Local):").grid(row=2, column=0, sticky=tk.W, pady=2)
        self.lbl_diabetes = ttk.Label(frame, text="No cargada", foreground="red")
        self.lbl_diabetes.grid(row=2, column=1, sticky=tk.W, padx=5)
        btn_cargar_diabetes = ttk.Button(frame, text="Cargar Lista", 
                                        command=self.cargar_lista_diabetes)
        btn_cargar_diabetes.grid(row=2, column=2, padx=5)
        btn_actualizar = ttk.Button(frame, text="Actualizar y Re-cotejar", 
                                   command=self.actualizar_y_recotejar)
        btn_actualizar.grid(row=2, column=3, padx=5)
        
    def crear_seccion_entrada(self, parent):
        """Crea la sección de entrada de datos"""
        frame = ttk.LabelFrame(parent, text="Ingreso de Expediente", padding="10")
        frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        # Número de expediente
        ttk.Label(frame, text="Número de Expediente:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.entry_expediente = ttk.Entry(frame, width=30)
        self.entry_expediente.grid(row=0, column=1, sticky=tk.W, padx=5)
        # NUEVO: Agregar funcionalidad de Enter
        self.entry_expediente.bind('<Return>', lambda event: self.registrar_expediente())
        
        # Mes
        ttk.Label(frame, text="Mes:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.combo_mes = ttk.Combobox(frame, width=28, state='readonly')
        self.combo_mes['values'] = ('Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio',
                                     'Julio', 'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre')
        self.combo_mes.grid(row=1, column=1, sticky=tk.W, padx=5)
        self.combo_mes.current(datetime.now().month - 1)  # Mes actual por defecto
        # NUEVO: Agregar funcionalidad de Enter también al combo
        self.combo_mes.bind('<Return>', lambda event: self.registrar_expediente())
        
        # Se encontró
        ttk.Label(frame, text="¿Se encontró el expediente?").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.var_encontrado = tk.StringVar(value="S")
        frame_radio = ttk.Frame(frame)
        frame_radio.grid(row=2, column=1, sticky=tk.W, padx=5)
        ttk.Radiobutton(frame_radio, text="Sí", variable=self.var_encontrado, 
                       value="S").pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(frame_radio, text="No", variable=self.var_encontrado, 
                       value="N").pack(side=tk.LEFT, padx=5)
        
        # Botón de registrar
        btn_registrar = ttk.Button(frame, text="REGISTRAR EXPEDIENTE (Enter)", 
                                  command=self.registrar_expediente,
                                  style='Accent.TButton')
        btn_registrar.grid(row=3, column=0, columnspan=2, pady=15)
        
        # Focus en campo de expediente al inicio
        self.entry_expediente.focus()
        
    def crear_seccion_botones(self, parent):
        """Crea la sección de botones de acción"""
        frame = ttk.Frame(parent)
        frame.grid(row=3, column=0, columnspan=3, pady=10)
        
        ttk.Button(frame, text="🔄 Actualizar Ahora", 
                  command=self.actualizar_desde_sheets).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame, text="Ver Historial", 
                  command=self.ver_historial).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame, text="Buscar Expediente", 
                  command=self.buscar_expediente).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame, text="Exportar Reporte", 
                  command=self.exportar_reporte).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame, text="Limpiar Campos", 
                  command=self.limpiar_campos).pack(side=tk.LEFT, padx=5)
        
    def crear_seccion_info(self, parent):
        """Crea la sección de información y estado"""
        frame = ttk.LabelFrame(parent, text="Información y Estado", padding="10")
        frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        
        # Área de texto para mensajes
        self.text_info = scrolledtext.ScrolledText(frame, width=100, height=15, 
                                                   wrap=tk.WORD, state='disabled')
        self.text_info.pack(fill=tk.BOTH, expand=True)
        
        # Configurar tags para colores
        self.text_info.tag_config('success', foreground='green')
        self.text_info.tag_config('error', foreground='red')
        self.text_info.tag_config('warning', foreground='orange')
        self.text_info.tag_config('info', foreground='blue')
        self.text_info.tag_config('cloud', foreground='purple')
        
        self.agregar_mensaje("Sistema iniciado. Configure Google Sheets para comenzar.", 'info')
        self.agregar_mensaje("💡 Presione Enter en el campo de expediente para registrar rápidamente", 'cloud')
        
    def agregar_mensaje(self, mensaje, tipo='info'):
        """Agrega un mensaje al área de información"""
        self.text_info.config(state='normal')
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.text_info.insert(tk.END, f"[{timestamp}] {mensaje}\n", tipo)
        self.text_info.see(tk.END)
        self.text_info.config(state='disabled')
        
    def cargar_credenciales(self):
        """Carga las credenciales de Google API"""
        archivo = filedialog.askopenfilename(
            title="Seleccionar archivo de credenciales JSON",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if not archivo:
            return
            
        try:
            # Configurar credenciales
            scope = ['https://spreadsheets.google.com/feeds',
                    'https://www.googleapis.com/auth/drive']
            creds = Credentials.from_service_account_file(archivo, scopes=scope)
            self.gc = gspread.authorize(creds)
            self.credenciales_path = archivo
            
            self.lbl_credenciales.config(text="Cargadas ✓", foreground="green")
            self.agregar_mensaje("✓ Credenciales de Google cargadas correctamente", 'success')
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar credenciales:\n{str(e)}")
            self.agregar_mensaje(f"✗ Error al cargar credenciales: {str(e)}", 'error')
            
    def conectar_google_sheets(self):
        """Conecta o crea una Google Sheet"""
        if not self.gc:
            messagebox.showwarning("Advertencia", 
                                  "Debe cargar las credenciales de Google primero")
            return
        
        # Preguntar si quiere abrir existente o crear nueva
        respuesta = messagebox.askyesno(
            "Conectar Google Sheets",
            "¿Desea conectarse a una hoja existente?\n\n"
            "Sí: Ingresará el nombre/URL de una hoja existente\n"
            "No: Se creará una nueva hoja"
        )
        
        try:
            if respuesta:
                # Conectar a hoja existente
                nombre = tk.simpledialog.askstring(
                    "Nombre de la Hoja",
                    "Ingrese el nombre de la Google Sheet:"
                )
                
                if nombre:
                    self.sheet = self.gc.open(nombre).sheet1
                    self.agregar_mensaje(f"✓ Conectado a '{nombre}'", 'success')
            else:
                # Crear nueva hoja
                nombre = tk.simpledialog.askstring(
                    "Nueva Hoja",
                    "Ingrese el nombre para la nueva Google Sheet:",
                    initialvalue="Expedientes_Diabetes"
                )
                
                if nombre:
                    spreadsheet = self.gc.create(nombre)
                    self.sheet = spreadsheet.sheet1
                    
                    # Compartir con el usuario
                    email = tk.simpledialog.askstring(
                        "Compartir Hoja",
                        "Ingrese el email con el que quiere compartir la hoja\n"
                        "(puede dejar en blanco y compartir manualmente después):"
                    )
                    
                    if email:
                        spreadsheet.share(email, perm_type='user', role='writer')
                        self.agregar_mensaje(f"✓ Hoja compartida con {email}", 'success')
                    
                    # Inicializar columnas
                    self.sheet.update('A1:E1', [[
                        'Número de expediente',
                        'Mes',
                        'Se encontró/No se encontró',
                        'Con diabetes/Sin diabetes',
                        'Fecha de registro'
                    ]])
                    
                    self.agregar_mensaje(f"✓ Nueva hoja creada: '{nombre}'", 'success')
                    self.agregar_mensaje(f"🔗 URL: {spreadsheet.url}", 'cloud')
            
            # Cargar datos iniciales
            self.actualizar_desde_sheets()
            
            self.lbl_sheets.config(text="Conectado ✓", foreground="green")
            
            # Iniciar auto-refresh si está activado
            if self.var_auto_refresh.get():
                self.iniciar_auto_refresh()
                
        except Exception as e:
            messagebox.showerror("Error", f"Error al conectar Google Sheets:\n{str(e)}")
            self.agregar_mensaje(f"✗ Error: {str(e)}", 'error')
            
    def actualizar_desde_sheets(self):
        """Actualiza los datos locales desde Google Sheets"""
        if not self.sheet:
            return
            
        try:
            # Obtener todos los datos
            datos = self.sheet.get_all_values()
            
            if len(datos) > 1:  # Hay datos además del encabezado
                # Crear DataFrame
                self.df_trabajo = pd.DataFrame(datos[1:], columns=datos[0])
                
                self.agregar_mensaje(f"🔄 Actualizado desde la nube: {len(self.df_trabajo)} registros", 'cloud')
            else:
                # Hoja vacía, crear DataFrame vacío
                self.df_trabajo = pd.DataFrame(columns=[
                    'Número de expediente',
                    'Mes',
                    'Se encontró/No se encontró',
                    'Con diabetes/Sin diabetes',
                    'Fecha de registro'
                ])
                self.agregar_mensaje("🔄 Hoja vacía, lista para usar", 'cloud')
                
        except Exception as e:
            self.agregar_mensaje(f"⚠ Error al actualizar: {str(e)}", 'warning')
            
    def toggle_auto_refresh(self):
        """Activa/desactiva la actualización automática"""
        if self.var_auto_refresh.get():
            self.iniciar_auto_refresh()
        else:
            self.auto_refresh_activo = False
            
    def iniciar_auto_refresh(self):
        """Inicia el ciclo de actualización automática"""
        if not self.sheet:
            return
            
        self.auto_refresh_activo = True
        self.ciclo_auto_refresh()
        
    def ciclo_auto_refresh(self):
        """Ciclo de actualización automática cada 10 segundos"""
        if self.auto_refresh_activo and self.var_auto_refresh.get():
            self.actualizar_desde_sheets()
            # Programar próxima actualización
            self.root.after(10000, self.ciclo_auto_refresh)  # 10000 ms = 10 seg
            
    def cargar_lista_diabetes(self):
        """Carga la lista de expedientes con diabetes (local)"""
        archivo = filedialog.askopenfilename(
            title="Seleccionar lista de diabetes",
            filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")]
        )
        
        if not archivo:
            return
            
        try:
            # Leer la segunda hoja (DIABETICOS)
            df = pd.read_excel(archivo, sheet_name=1, header=None)
            
            # Extraer expedientes de la columna B (índice 1) desde fila 3 (índice 2)
            expedientes = []
            for valor in df.iloc[2:, 1]:
                if pd.notna(valor):
                    valor_str = str(valor).strip()
                    
                    if '/' in valor_str:
                        partes = valor_str.split('/')
                        for parte in partes:
                            exp = parte.strip()
                            if exp:
                                expedientes.append(exp)
                    else:
                        if '.' in valor_str:
                            exp = valor_str.split('.')[0]
                        else:
                            exp = valor_str
                        expedientes.append(exp)
            
            self.lista_diabetes = list(set(expedientes))
            self.ruta_lista_diabetes = archivo
            
            self.lbl_diabetes.config(text=f"Cargada ({len(self.lista_diabetes)} expedientes)", 
                                    foreground="green")
            self.agregar_mensaje(f"✓ Lista de diabetes cargada: {len(self.lista_diabetes)} expedientes", 
                               'success')
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar lista de diabetes:\n{str(e)}")
            self.agregar_mensaje(f"✗ Error al cargar lista: {str(e)}", 'error')
            
    def registrar_expediente(self):
        """Registra un nuevo expediente en Google Sheets"""
        # Validar conexiones
        if not self.sheet:
            messagebox.showwarning("Advertencia", 
                                  "Debe conectarse a Google Sheets primero")
            return
            
        if not self.lista_diabetes or len(self.lista_diabetes) == 0:
            messagebox.showwarning("Advertencia", 
                                  "Debe cargar la lista de diabetes primero")
            return
        
        # Obtener datos
        num_expediente = self.entry_expediente.get().strip()
        mes = self.combo_mes.get()
        se_encontro = self.var_encontrado.get()
        
        # Validar entrada
        if not num_expediente:
            messagebox.showwarning("Advertencia", "Debe ingresar un número de expediente")
            return
            
        if not mes:
            messagebox.showwarning("Advertencia", "Debe seleccionar un mes")
            return
        
        # Actualizar desde sheets primero para detectar duplicados
        self.actualizar_desde_sheets()
        
        # Verificar duplicados
        if len(self.df_trabajo) > 0:
            duplicado = self.df_trabajo[
                self.df_trabajo['Número de expediente'].astype(str) == num_expediente
            ]
            
            if not duplicado.empty:
                self.manejar_duplicado(num_expediente, mes, se_encontro, duplicado)
                return
        
        # Determinar estado de diabetes
        if se_encontro == "S":
            tiene_diabetes = num_expediente in self.lista_diabetes
            estado_diabetes = "Con diabetes" if tiene_diabetes else "Sin diabetes"
            estado_encontrado = "Se encontró"
        else:
            estado_diabetes = "No se sabe si tiene diabetes"
            estado_encontrado = "No se encontró"
        
        # Crear nuevo registro
        nuevo_registro = [
            num_expediente,
            mes,
            estado_encontrado,
            estado_diabetes,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ]
        
        try:
            # Agregar a Google Sheets
            self.sheet.append_row(nuevo_registro)
            
            # Actualizar DataFrame local
            self.actualizar_desde_sheets()
            
            # Mensaje de éxito
            mensaje = f"☁️ Expediente {num_expediente} registrado en la nube:\n"
            mensaje += f"  - Mes: {mes}\n"
            mensaje += f"  - {estado_encontrado}\n"
            mensaje += f"  - {estado_diabetes}"
            self.agregar_mensaje(mensaje, 'success')
            
            # Limpiar campos y poner focus en expediente
            self.limpiar_campos()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al registrar en Google Sheets:\n{str(e)}")
            self.agregar_mensaje(f"✗ Error al registrar: {str(e)}", 'error')
            
    def manejar_duplicado(self, num_expediente, mes, se_encontro, duplicado):
        """Maneja el caso cuando se encuentra un expediente duplicado"""
        registro_anterior = duplicado.iloc[0]
        
        # Determinar estado del nuevo registro
        if se_encontro == "S":
            tiene_diabetes = num_expediente in self.lista_diabetes
            nuevo_estado_diabetes = "Con diabetes" if tiene_diabetes else "Sin diabetes"
            nuevo_estado_encontrado = "Se encontró"
        else:
            nuevo_estado_diabetes = "No se sabe si tiene diabetes"
            nuevo_estado_encontrado = "No se encontró"
        
        # Comparar metadata
        metadata_igual = (
            registro_anterior['Se encontró/No se encontró'] == nuevo_estado_encontrado and
            registro_anterior['Con diabetes/Sin diabetes'] == nuevo_estado_diabetes
        )
        
        if metadata_igual:
            mensaje = f"⚠ El expediente {num_expediente} ya está registrado con la misma información.\n"
            mensaje += f"No es necesario actualizar. Mes registrado: {registro_anterior['Mes']}"
            self.agregar_mensaje(mensaje, 'warning')
            messagebox.showinfo("Expediente Existente", 
                              f"El expediente {num_expediente} ya está registrado.\n\n"
                              f"Mes anterior: {registro_anterior['Mes']}\n"
                              f"Mes que intenta registrar: {mes}\n\n"
                              "No es necesario actualizar.")
        else:
            respuesta = messagebox.askyesno(
                "Expediente Duplicado",
                f"El expediente {num_expediente} ya existe con información diferente:\n\n"
                f"REGISTRO ANTERIOR:\n"
                f"  Mes: {registro_anterior['Mes']}\n"
                f"  Estado: {registro_anterior['Se encontró/No se encontró']}\n"
                f"  Diabetes: {registro_anterior['Con diabetes/Sin diabetes']}\n\n"
                f"NUEVO REGISTRO:\n"
                f"  Mes: {mes}\n"
                f"  Estado: {nuevo_estado_encontrado}\n"
                f"  Diabetes: {nuevo_estado_diabetes}\n\n"
                "¿Desea actualizar con la nueva información?"
            )
            
            if respuesta:
                try:
                    # Encontrar fila en Google Sheets (índice + 2 porque empieza en 1 y hay header)
                    fila = duplicado.index[0] + 2
                    
                    # Actualizar en Google Sheets (los valores deben ser matrices)
                    self.sheet.update(f'B{fila}', [[mes]])
                    self.sheet.update(f'C{fila}', [[nuevo_estado_encontrado]])
                    self.sheet.update(f'D{fila}', [[nuevo_estado_diabetes]])
                    self.sheet.update(f'E{fila}', [[datetime.now().strftime("%Y-%m-%d %H:%M:%S")]])
                    
                    self.actualizar_desde_sheets()
                    self.agregar_mensaje(f"☁️ Expediente {num_expediente} actualizado en la nube", 'success')
                    self.limpiar_campos()
                    
                except Exception as e:
                    messagebox.showerror("Error", f"Error al actualizar:\n{str(e)}")
            else:
                self.agregar_mensaje(f"⚠ No se actualizó el expediente {num_expediente}", 'warning')
                
    def actualizar_y_recotejar(self):
        """Actualiza la lista de diabetes y re-coteja todos los registros"""
        if self.df_trabajo is None or len(self.df_trabajo) == 0:
            messagebox.showwarning("Advertencia", 
                                  "No hay registros para re-cotejar")
            return
        
        # Recargar lista de diabetes
        if self.ruta_lista_diabetes:
            try:
                df = pd.read_excel(self.ruta_lista_diabetes, sheet_name=1, header=None)
                
                expedientes = []
                for valor in df.iloc[2:, 1]:
                    if pd.notna(valor):
                        valor_str = str(valor).strip()
                        if '/' in valor_str:
                            partes = valor_str.split('/')
                            for parte in partes:
                                exp = parte.strip()
                                if exp:
                                    expedientes.append(exp)
                        else:
                            if '.' in valor_str:
                                exp = valor_str.split('.')[0]
                            else:
                                exp = valor_str
                            expedientes.append(exp)
                
                self.lista_diabetes = list(set(expedientes))
                self.agregar_mensaje(f"✓ Lista actualizada: {len(self.lista_diabetes)} expedientes", 'success')
                
            except Exception as e:
                messagebox.showerror("Error", f"Error al actualizar lista:\n{str(e)}")
                return
        else:
            messagebox.showwarning("Advertencia", "Debe cargar la lista de diabetes primero")
            return
        
        # Re-cotejar
        actualizados = 0
        for idx, row in self.df_trabajo.iterrows():
            num_exp = str(row['Número de expediente'])
            estado_actual = row['Con diabetes/Sin diabetes']
            
            if estado_actual == "Sin diabetes" and num_exp in self.lista_diabetes:
                # Actualizar en Google Sheets (los valores deben ser matrices)
                fila = idx + 2
                self.sheet.update(f'D{fila}', [["Con diabetes"]])
                actualizados += 1
                self.agregar_mensaje(f"  → {num_exp}: Sin diabetes → Con diabetes", 'info')
        
        if actualizados > 0:
            self.actualizar_desde_sheets()
            messagebox.showinfo("Re-cotejo Completado", 
                              f"Se actualizaron {actualizados} expediente(s)")
            self.agregar_mensaje(f"☁️ Re-cotejo completado: {actualizados} actualizados", 'success')
        else:
            messagebox.showinfo("Re-cotejo Completado", "No hay cambios")
            self.agregar_mensaje("✓ Re-cotejo: No hay cambios", 'success')
            
    def ver_historial(self):
        """Muestra el historial de registros"""
        if self.df_trabajo is None or len(self.df_trabajo) == 0:
            messagebox.showinfo("Historial", "No hay registros")
            return
        
        # Actualizar antes de mostrar
        self.actualizar_desde_sheets()
        
        ventana = tk.Toplevel(self.root)
        ventana.title("Historial de Registros (Google Sheets)")
        ventana.geometry("900x500")
        
        frame = ttk.Frame(ventana)
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tree = ttk.Treeview(frame, columns=list(self.df_trabajo.columns), show='headings')
        
        for col in self.df_trabajo.columns:
            tree.heading(col, text=col)
            tree.column(col, width=150)
        
        for idx, row in self.df_trabajo.iterrows():
            tree.insert('', tk.END, values=list(row))
        
        vsb = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        hsb = ttk.Scrollbar(frame, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        
        tree.grid(row=0, column=0, sticky=(tk.N, tk.S, tk.E, tk.W))
        vsb.grid(row=0, column=1, sticky=(tk.N, tk.S))
        hsb.grid(row=1, column=0, sticky=(tk.E, tk.W))
        
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)
        
        ttk.Label(ventana, text=f"☁️ Total: {len(self.df_trabajo)} registros (sincronizado)", 
                 font=('Arial', 10, 'bold')).pack(pady=5)
        
    def buscar_expediente(self):
        """Busca un expediente"""
        if self.df_trabajo is None or len(self.df_trabajo) == 0:
            messagebox.showinfo("Búsqueda", "No hay registros")
            return
        
        # Actualizar antes de buscar
        self.actualizar_desde_sheets()
        
        ventana = tk.Toplevel(self.root)
        ventana.title("Buscar Expediente")
        ventana.geometry("400x300")
        
        ttk.Label(ventana, text="Ingrese número de expediente:", 
                 font=('Arial', 10)).pack(pady=10)
        
        entry_buscar = ttk.Entry(ventana, width=30)
        entry_buscar.pack(pady=5)
        
        text_resultado = scrolledtext.ScrolledText(ventana, width=45, height=10, wrap=tk.WORD)
        text_resultado.pack(pady=10, padx=10)
        
        def realizar_busqueda():
            num_exp = entry_buscar.get().strip()
            if not num_exp:
                return
            
            resultado = self.df_trabajo[
                self.df_trabajo['Número de expediente'].astype(str) == num_exp
            ]
            
            text_resultado.delete(1.0, tk.END)
            
            if resultado.empty:
                text_resultado.insert(tk.END, f"No se encontró el expediente {num_exp}")
            else:
                text_resultado.insert(tk.END, f"Expediente encontrado:\n\n")
                for col in resultado.columns:
                    valor = resultado.iloc[0][col]
                    text_resultado.insert(tk.END, f"{col}: {valor}\n")
        
        ttk.Button(ventana, text="Buscar", command=realizar_busqueda).pack(pady=5)
        
        # Enter para buscar
        entry_buscar.bind('<Return>', lambda e: realizar_busqueda())
        entry_buscar.focus()
        
    def exportar_reporte(self):
        """Exporta un reporte"""
        if self.df_trabajo is None or len(self.df_trabajo) == 0:
            messagebox.showinfo("Exportar", "No hay registros")
            return
        
        # Actualizar antes de exportar
        self.actualizar_desde_sheets()
        
        archivo = filedialog.asksaveasfilename(
            title="Guardar reporte",
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx"), ("CSV files", "*.csv")]
        )
        
        if archivo:
            try:
                if archivo.endswith('.csv'):
                    self.df_trabajo.to_csv(archivo, index=False)
                else:
                    with pd.ExcelWriter(archivo, engine='openpyxl') as writer:
                        self.df_trabajo.to_excel(writer, sheet_name='Registros', index=False)
                        
                        stats = pd.DataFrame({
                            'Métrica': [
                                'Total de registros',
                                'Expedientes encontrados',
                                'Expedientes no encontrados',
                                'Con diabetes',
                                'Sin diabetes',
                                'No se sabe'
                            ],
                            'Cantidad': [
                                len(self.df_trabajo),
                                len(self.df_trabajo[self.df_trabajo['Se encontró/No se encontró'] == 'Se encontró']),
                                len(self.df_trabajo[self.df_trabajo['Se encontró/No se encontró'] == 'No se encontró']),
                                len(self.df_trabajo[self.df_trabajo['Con diabetes/Sin diabetes'] == 'Con diabetes']),
                                len(self.df_trabajo[self.df_trabajo['Con diabetes/Sin diabetes'] == 'Sin diabetes']),
                                len(self.df_trabajo[self.df_trabajo['Con diabetes/Sin diabetes'] == 'No se sabe si tiene diabetes'])
                            ]
                        })
                        stats.to_excel(writer, sheet_name='Estadísticas', index=False)
                
                messagebox.showinfo("Éxito", f"Reporte exportado:\n{archivo}")
                self.agregar_mensaje(f"✓ Reporte exportado: {archivo}", 'success')
                
            except Exception as e:
                messagebox.showerror("Error", f"Error al exportar:\n{str(e)}")
                
    def limpiar_campos(self):
        """Limpia los campos y pone focus en expediente"""
        self.entry_expediente.delete(0, tk.END)
        self.combo_mes.current(datetime.now().month - 1)
        self.var_encontrado.set("S")
        self.entry_expediente.focus()  # Poner focus para continuar rápido


def main():
    root = tk.Tk()
    app = SistemaExpedientes(root)
    root.mainloop()


if __name__ == "__main__":
    main()
