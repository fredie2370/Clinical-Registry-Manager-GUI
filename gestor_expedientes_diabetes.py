"""
Sistema de Gestión de Expedientes - Detección de Diabetes
Programa con GUI para registrar expedientes y verificar si tienen diabetes
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import pandas as pd
from datetime import datetime
import os


class SistemaExpedientes:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Gestión de Expedientes - Diabetes - Hecho por Manuel Gutiérrez Rodríguez")
        self.root.geometry("900x700")
        
        # Variables de datos
        self.lista_diabetes = []  # Lista de expedientes con diabetes
        self.ruta_lista_diabetes = None
        self.ruta_base_trabajo = None
        self.df_trabajo = None  # DataFrame de trabajo
        
        # Configurar estilo
        self.configurar_estilo()
        
        # Crear interfaz
        self.crear_interfaz()
        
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
        titulo = ttk.Label(main_frame, text="Sistema de Gestión de Expedientes", 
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
        frame = ttk.LabelFrame(parent, text="Archivos de Base de Datos", padding="10")
        frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        # Lista de diabetes
        ttk.Label(frame, text="Lista de Diabetes:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.lbl_diabetes = ttk.Label(frame, text="No cargada", foreground="red")
        self.lbl_diabetes.grid(row=0, column=1, sticky=tk.W, padx=5)
        btn_cargar_diabetes = ttk.Button(frame, text="Cargar Lista", 
                                        command=self.cargar_lista_diabetes)
        btn_cargar_diabetes.grid(row=0, column=2, padx=5)
        btn_actualizar = ttk.Button(frame, text="Actualizar y Re-cotejar", 
                                   command=self.actualizar_y_recotejar)
        btn_actualizar.grid(row=0, column=3, padx=5)
        
        # Base de trabajo
        ttk.Label(frame, text="Base de Trabajo:").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.lbl_trabajo = ttk.Label(frame, text="No cargada", foreground="red")
        self.lbl_trabajo.grid(row=1, column=1, sticky=tk.W, padx=5)
        btn_cargar_trabajo = ttk.Button(frame, text="Cargar/Crear Base", 
                                       command=self.cargar_base_trabajo)
        btn_cargar_trabajo.grid(row=1, column=2, padx=5)
        
    def crear_seccion_entrada(self, parent):
        """Crea la sección de entrada de datos"""
        frame = ttk.LabelFrame(parent, text="Ingreso de Expediente", padding="10")
        frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        # Número de expediente
        ttk.Label(frame, text="Número de Expediente:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.entry_expediente = ttk.Entry(frame, width=30)
        self.entry_expediente.grid(row=0, column=1, sticky=tk.W, padx=5)
        self.entry_expediente.bind('<Return>', lambda event: self.registrar_expediente())
        
        # Mes
        ttk.Label(frame, text="Mes:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.combo_mes = ttk.Combobox(frame, width=28, state='readonly')
        self.combo_mes['values'] = ('Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio',
                                     'Julio', 'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre')
        self.combo_mes.grid(row=1, column=1, sticky=tk.W, padx=5)
        self.combo_mes.current(datetime.now().month - 1)  # Mes actual por defecto
        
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
        btn_registrar = ttk.Button(frame, text="REGISTRAR EXPEDIENTE", 
                                  command=self.registrar_expediente,
                                  style='Accent.TButton')
        btn_registrar.grid(row=3, column=0, columnspan=2, pady=15)
        
    def crear_seccion_botones(self, parent):
        """Crea la sección de botones de acción"""
        frame = ttk.Frame(parent)
        frame.grid(row=3, column=0, columnspan=3, pady=10)
        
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
        
        self.agregar_mensaje("Sistema iniciado. Cargue las bases de datos para comenzar.", 'info')
        
    def agregar_mensaje(self, mensaje, tipo='info'):
        """Agrega un mensaje al área de información"""
        self.text_info.config(state='normal')
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.text_info.insert(tk.END, f"[{timestamp}] {mensaje}\n", tipo)
        self.text_info.see(tk.END)
        self.text_info.config(state='disabled')
        
    def cargar_lista_diabetes(self):
        """Carga la lista de expedientes con diabetes"""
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
                if pd.notna(valor):  # Ignorar valores nulos
                    # Convertir a string para manejar tanto números como texto
                    valor_str = str(valor).strip()
                    
                    # Si contiene "/" significa múltiples expedientes
                    if '/' in valor_str:
                        partes = valor_str.split('/')
                        for parte in partes:
                            exp = parte.strip()
                            if exp:
                                expedientes.append(exp)
                    else:
                        # Remover decimales innecesarios (ej: 90913.0 -> 90913)
                        if '.' in valor_str:
                            exp = valor_str.split('.')[0]
                        else:
                            exp = valor_str
                        expedientes.append(exp)
            
            self.lista_diabetes = list(set(expedientes))  # Eliminar duplicados
            self.ruta_lista_diabetes = archivo
            
            self.lbl_diabetes.config(text=f"Cargada ({len(self.lista_diabetes)} expedientes)", 
                                    foreground="green")
            self.agregar_mensaje(f"✓ Lista de diabetes cargada: {len(self.lista_diabetes)} expedientes", 
                               'success')
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar lista de diabetes:\n{str(e)}")
            self.agregar_mensaje(f"✗ Error al cargar lista de diabetes: {str(e)}", 'error')
            
    def cargar_base_trabajo(self):
        """Carga o crea la base de datos de trabajo"""
        archivo = filedialog.askopenfilename(
            title="Seleccionar base de trabajo (o Cancelar para crear nueva)",
            filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")]
        )
        
        if archivo and os.path.exists(archivo):
            # Cargar archivo existente
            try:
                self.df_trabajo = pd.read_excel(archivo)
                self.ruta_base_trabajo = archivo
                
                # Verificar columnas
                columnas_requeridas = ['Número de expediente', 'Mes', 
                                      'Se encontró/No se encontró', 'Con diabetes/Sin diabetes']
                if not all(col in self.df_trabajo.columns for col in columnas_requeridas):
                    raise ValueError("El archivo no tiene las columnas requeridas")
                
                self.lbl_trabajo.config(text=f"Cargada ({len(self.df_trabajo)} registros)", 
                                       foreground="green")
                self.agregar_mensaje(f"✓ Base de trabajo cargada: {len(self.df_trabajo)} registros", 
                                   'success')
                
            except Exception as e:
                messagebox.showerror("Error", f"Error al cargar base de trabajo:\n{str(e)}")
                self.agregar_mensaje(f"✗ Error al cargar base de trabajo: {str(e)}", 'error')
        else:
            # Crear nueva base
            archivo_nuevo = filedialog.asksaveasfilename(
                title="Guardar nueva base de trabajo",
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx")]
            )
            
            if archivo_nuevo:
                # Crear DataFrame vacío con columnas
                self.df_trabajo = pd.DataFrame(columns=[
                    'Número de expediente', 
                    'Mes', 
                    'Se encontró/No se encontró', 
                    'Con diabetes/Sin diabetes',
                    'Fecha de registro'
                ])
                self.ruta_base_trabajo = archivo_nuevo
                
                # Guardar archivo vacío
                self.df_trabajo.to_excel(self.ruta_base_trabajo, index=False)
                
                self.lbl_trabajo.config(text="Nueva base creada", foreground="green")
                self.agregar_mensaje(f"✓ Nueva base de trabajo creada: {archivo_nuevo}", 'success')
                
    def registrar_expediente(self):
        """Registra un nuevo expediente"""
        # Validar que las bases estén cargadas
        if self.lista_diabetes is None or len(self.lista_diabetes) == 0:
            messagebox.showwarning("Advertencia", 
                                  "Debe cargar la lista de diabetes primero")
            return
            
        if self.df_trabajo is None:
            messagebox.showwarning("Advertencia", 
                                  "Debe cargar o crear la base de trabajo primero")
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
            
        # Verificar si el expediente ya existe en la base de trabajo
        if len(self.df_trabajo) > 0:
            duplicado = self.df_trabajo[
                self.df_trabajo['Número de expediente'].astype(str) == num_expediente
            ]
            
            if not duplicado.empty:
                self.manejar_duplicado(num_expediente, mes, se_encontro, duplicado)
                return
        
        # Determinar estado de diabetes
        if se_encontro == "S":
            # Verificar si está en lista de diabetes
            tiene_diabetes = num_expediente in self.lista_diabetes
            estado_diabetes = "Con diabetes" if tiene_diabetes else "Sin diabetes"
            estado_encontrado = "Se encontró"
        else:
            estado_diabetes = "No se sabe si tiene diabetes"
            estado_encontrado = "No se encontró"
        
        # Crear nuevo registro
        nuevo_registro = {
            'Número de expediente': num_expediente,
            'Mes': mes,
            'Se encontró/No se encontró': estado_encontrado,
            'Con diabetes/Sin diabetes': estado_diabetes,
            'Fecha de registro': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        # Agregar a DataFrame
        self.df_trabajo = pd.concat([self.df_trabajo, pd.DataFrame([nuevo_registro])], 
                                    ignore_index=True)
        
        # Guardar
        self.guardar_base_trabajo()
        
        # Mensaje de éxito
        mensaje = f"✓ Expediente {num_expediente} registrado:\n"
        mensaje += f"  - Mes: {mes}\n"
        mensaje += f"  - {estado_encontrado}\n"
        mensaje += f"  - {estado_diabetes}"
        self.agregar_mensaje(mensaje, 'success')
        
        # Limpiar campos
        self.limpiar_campos()
        
        # Actualizar etiqueta
        self.lbl_trabajo.config(text=f"Cargada ({len(self.df_trabajo)} registros)")
        
    def manejar_duplicado(self, num_expediente, mes, se_encontro, duplicado):
        """Maneja el caso cuando se encuentra un expediente duplicado"""
        # Verificar si la metadata (excepto mes) es igual
        registro_anterior = duplicado.iloc[0]
        
        # Determinar estado de diabetes del nuevo registro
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
            # Solo difiere el mes, no es necesario actualizar
            mensaje = f"⚠ El expediente {num_expediente} ya está registrado con la misma información.\n"
            mensaje += f"No es necesario actualizar. Meses registrados: {registro_anterior['Mes']}"
            self.agregar_mensaje(mensaje, 'warning')
            messagebox.showinfo("Expediente Existente", 
                              f"El expediente {num_expediente} ya está registrado con la misma información.\n\n"
                              f"Mes anterior: {registro_anterior['Mes']}\n"
                              f"Mes que intenta registrar: {mes}\n\n"
                              "No es necesario actualizar.")
        else:
            # Metadata diferente, preguntar al usuario
            respuesta = messagebox.askyesno(
                "Expediente Duplicado con Datos Diferentes",
                f"El expediente {num_expediente} ya existe pero con información diferente:\n\n"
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
                # Actualizar registro
                indice = duplicado.index[0]
                self.df_trabajo.at[indice, 'Mes'] = mes
                self.df_trabajo.at[indice, 'Se encontró/No se encontró'] = nuevo_estado_encontrado
                self.df_trabajo.at[indice, 'Con diabetes/Sin diabetes'] = nuevo_estado_diabetes
                self.df_trabajo.at[indice, 'Fecha de registro'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                
                self.guardar_base_trabajo()
                self.agregar_mensaje(f"✓ Expediente {num_expediente} actualizado", 'success')
                self.limpiar_campos()
            else:
                self.agregar_mensaje(f"⚠ No se actualizó el expediente {num_expediente}", 'warning')
                
    def actualizar_y_recotejar(self):
        """Actualiza la lista de diabetes y re-coteja todos los registros"""
        if self.df_trabajo is None or len(self.df_trabajo) == 0:
            messagebox.showwarning("Advertencia", 
                                  "No hay registros en la base de trabajo para re-cotejar")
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
                self.agregar_mensaje(f"✓ Lista de diabetes actualizada: {len(self.lista_diabetes)} expedientes", 
                                   'success')
                
            except Exception as e:
                messagebox.showerror("Error", f"Error al actualizar lista de diabetes:\n{str(e)}")
                return
        else:
            messagebox.showwarning("Advertencia", "Debe cargar la lista de diabetes primero")
            return
        
        # Re-cotejar todos los registros
        actualizados = 0
        for idx, row in self.df_trabajo.iterrows():
            num_exp = str(row['Número de expediente'])
            estado_actual = row['Con diabetes/Sin diabetes']
            
            # Solo actualizar si estaba marcado como "Sin diabetes" y ahora está en la lista
            if estado_actual == "Sin diabetes" and num_exp in self.lista_diabetes:
                self.df_trabajo.at[idx, 'Con diabetes/Sin diabetes'] = "Con diabetes"
                actualizados += 1
                self.agregar_mensaje(f"  → Expediente {num_exp}: Sin diabetes → Con diabetes", 'info')
        
        if actualizados > 0:
            self.guardar_base_trabajo()
            messagebox.showinfo("Re-cotejo Completado", 
                              f"Se actualizaron {actualizados} expediente(s) a 'Con diabetes'")
            self.agregar_mensaje(f"✓ Re-cotejo completado: {actualizados} registros actualizados", 
                               'success')
        else:
            messagebox.showinfo("Re-cotejo Completado", 
                              "No se encontraron cambios. Todos los registros están actualizados.")
            self.agregar_mensaje("✓ Re-cotejo completado: No hay cambios", 'success')
            
    def guardar_base_trabajo(self):
        """Guarda la base de trabajo en el archivo"""
        try:
            self.df_trabajo.to_excel(self.ruta_base_trabajo, index=False)
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar base de trabajo:\n{str(e)}")
            
    def ver_historial(self):
        """Muestra el historial de registros"""
        if self.df_trabajo is None or len(self.df_trabajo) == 0:
            messagebox.showinfo("Historial", "No hay registros en la base de trabajo")
            return
        
        # Crear ventana de historial
        ventana = tk.Toplevel(self.root)
        ventana.title("Historial de Registros")
        ventana.geometry("900x500")
        
        # Frame con scrollbar
        frame = ttk.Frame(ventana)
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Crear Treeview
        tree = ttk.Treeview(frame, columns=list(self.df_trabajo.columns), show='headings')
        
        # Configurar columnas
        for col in self.df_trabajo.columns:
            tree.heading(col, text=col)
            tree.column(col, width=150)
        
        # Agregar datos
        for idx, row in self.df_trabajo.iterrows():
            tree.insert('', tk.END, values=list(row))
        
        # Scrollbars
        vsb = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        hsb = ttk.Scrollbar(frame, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        
        # Grid
        tree.grid(row=0, column=0, sticky=(tk.N, tk.S, tk.E, tk.W))
        vsb.grid(row=0, column=1, sticky=(tk.N, tk.S))
        hsb.grid(row=1, column=0, sticky=(tk.E, tk.W))
        
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)
        
        # Etiqueta de total
        ttk.Label(ventana, text=f"Total de registros: {len(self.df_trabajo)}", 
                 font=('Arial', 10, 'bold')).pack(pady=5)
        
    def buscar_expediente(self):
        """Busca un expediente en la base de trabajo"""
        if self.df_trabajo is None or len(self.df_trabajo) == 0:
            messagebox.showinfo("Búsqueda", "No hay registros en la base de trabajo")
            return
        
        # Crear ventana de búsqueda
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
        
    def exportar_reporte(self):
        """Exporta un reporte de la base de trabajo"""
        if self.df_trabajo is None or len(self.df_trabajo) == 0:
            messagebox.showinfo("Exportar", "No hay registros para exportar")
            return
        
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
                    # Crear reporte con estadísticas
                    with pd.ExcelWriter(archivo, engine='openpyxl') as writer:
                        # Hoja principal con todos los datos
                        self.df_trabajo.to_excel(writer, sheet_name='Registros', index=False)
                        
                        # Hoja de estadísticas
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
                
                messagebox.showinfo("Éxito", f"Reporte exportado exitosamente a:\n{archivo}")
                self.agregar_mensaje(f"✓ Reporte exportado: {archivo}", 'success')
                
            except Exception as e:
                messagebox.showerror("Error", f"Error al exportar reporte:\n{str(e)}")
                
    def limpiar_campos(self):
        """Limpia los campos de entrada"""
        self.entry_expediente.delete(0, tk.END)
        self.combo_mes.current(datetime.now().month - 1)
        self.var_encontrado.set("S")


def main():
    root = tk.Tk()
    app = SistemaExpedientes(root)
    root.mainloop()


if __name__ == "__main__":
    main()
