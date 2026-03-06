# Sistema de Gestión de Expedientes - Detección de Diabetes

## 📋 Descripción
Programa con interfaz gráfica (GUI) para registrar expedientes médicos y verificar automáticamente si los pacientes tienen diabetes mediante cotejo con una base de datos maestra.

## ✨ Características Principales

### 1. Gestión de Bases de Datos
- **Carga de Lista de Diabetes**: Importa archivo Excel con expedientes de pacientes diabéticos
- **Base de Trabajo**: Crea o carga la base donde se registran todos los expedientes procesados
- **Actualización y Re-cotejo**: Actualiza la lista maestra y re-verifica automáticamente todos los registros

### 2. Registro de Expedientes
- Campos de entrada: Número de expediente, Mes, Estado (Encontrado/No encontrado)
- Verificación automática contra lista de diabetes
- Detección inteligente de duplicados
- Comparación de metadata y opción de actualización

### 3. Funcionalidades Avanzadas
- **Historial completo**: Visualiza todos los registros en formato tabla
- **Búsqueda de expedientes**: Localiza rápidamente cualquier expediente
- **Exportación de reportes**: Genera reportes en Excel con estadísticas
- **Re-cotejo automático**: Actualiza automáticamente expedientes cuando se actualiza la lista maestra

## 🚀 Instalación

### Requisitos Previos
- Python 3.7 o superior
- pip (gestor de paquetes de Python)

### Instalación de Dependencias

#### En Windows:
```bash
pip install pandas openpyxl
```

#### En Linux/Mac:
```bash
pip3 install pandas openpyxl
```

## 📖 Guía de Uso

### 1. Iniciar el Programa
Ejecuta el programa con:
```bash
python gestor_expedientes_diabetes.py
```

### 2. Configuración Inicial

#### Paso 1: Cargar Lista de Diabetes
1. Haz clic en **"Cargar Lista"**
2. Selecciona el archivo Excel que contiene los expedientes con diabetes
   - El programa busca en la segunda hoja del archivo
   - Lee los números de expediente de la columna B, desde la fila 3
   - Maneja automáticamente expedientes múltiples separados por "/"

#### Paso 2: Crear/Cargar Base de Trabajo
1. Haz clic en **"Cargar/Crear Base"**
2. Opciones:
   - **Cargar existente**: Selecciona un archivo .xlsx existente
   - **Crear nueva**: Haz clic en "Cancelar" y luego elige ubicación para nueva base

### 3. Registrar Expedientes

1. **Número de Expediente**: Ingresa el número (solo números)
2. **Mes**: Selecciona del menú desplegable (por defecto: mes actual)
3. **¿Se encontró?**: Selecciona "Sí" o "No"
4. Haz clic en **"REGISTRAR EXPEDIENTE"**

#### Lógica de Registro:
- **Si se encontró (S)**:
  - El sistema verifica automáticamente si está en la lista de diabetes
  - Marca como "Con diabetes" o "Sin diabetes" según corresponda

- **Si NO se encontró (N)**:
  - Registra el intento
  - Marca como "No se encontró"
  - Estado de diabetes: "No se sabe si tiene diabetes"

### 4. Manejo de Duplicados

Cuando intentas registrar un expediente que ya existe:

#### Caso 1: Metadata Idéntica (solo difiere el mes)
- El sistema informa que ya está registrado
- No requiere actualización
- Muestra los meses registrados

#### Caso 2: Metadata Diferente
- El sistema muestra un diálogo comparativo:
  - Información del registro anterior
  - Información del nuevo registro
- Opciones:
  - **Sí**: Actualiza con la nueva información
  - **No**: Conserva el registro anterior

### 5. Actualizar y Re-cotejar

Usa esta función cuando actualices la lista maestra de diabetes:

1. Actualiza el archivo Excel de la lista de diabetes
2. Haz clic en **"Actualizar y Re-cotejar"**
3. El sistema:
   - Recarga la lista de diabetes
   - Revisa TODOS los registros en la base de trabajo
   - Actualiza automáticamente expedientes que ahora aparecen en la lista
   - Cambia "Sin diabetes" → "Con diabetes" donde corresponda

### 6. Funciones Adicionales

#### Ver Historial
- Muestra todos los registros en formato tabla
- Incluye todas las columnas de información
- Contador de total de registros

#### Buscar Expediente
- Ingresa número de expediente
- Muestra toda la información registrada
- Útil para verificación rápida

#### Exportar Reporte
- Genera archivo Excel con:
  - **Hoja 1**: Todos los registros completos
  - **Hoja 2**: Estadísticas generales
    - Total de registros
    - Expedientes encontrados/no encontrados
    - Distribución de diabetes
- Opción de exportar como CSV

## 📊 Estructura de la Base de Trabajo

El archivo Excel generado contiene las siguientes columnas:

| Columna | Descripción |
|---------|-------------|
| Número de expediente | Identificador único del paciente |
| Mes | Mes en que se procesó |
| Se encontró/No se encontró | Estado del expediente físico |
| Con diabetes/Sin diabetes | Estado de diabetes del paciente |
| Fecha de registro | Timestamp del registro |

## 🎯 Casos de Uso Comunes

### Escenario 1: Registro Diario de Expedientes
1. Abrir programa
2. Verificar que ambas bases estén cargadas
3. Ingresar expedientes uno por uno
4. El sistema verifica automáticamente diabetes
5. Limpiar campos entre registros

### Escenario 2: Actualización Mensual
1. Recibir lista actualizada de diabetes
2. Reemplazar archivo original
3. Abrir programa
4. Clic en "Actualizar y Re-cotejar"
5. Revisar cambios en el área de información
6. Exportar reporte actualizado

### Escenario 3: Auditoría de Datos
1. Abrir programa
2. Cargar base de trabajo
3. Usar "Ver Historial" para revisión general
4. Usar "Buscar Expediente" para casos específicos
5. Exportar reporte para análisis externo

## 🔧 Solución de Problemas

### Error: "Debe cargar la lista de diabetes primero"
**Solución**: Haz clic en "Cargar Lista" y selecciona el archivo correcto

### Error: "El archivo no tiene las columnas requeridas"
**Solución**: Verifica que el archivo tenga las columnas correctas o crea una nueva base

### El programa no inicia
**Solución**: 
1. Verifica que Python esté instalado: `python --version`
2. Instala dependencias: `pip install pandas openpyxl`

### Los expedientes no se encuentran en la lista
**Solución**: 
1. Verifica que el archivo de diabetes sea el correcto
2. Confirma que los expedientes estén en la columna B, fila 3+
3. Usa "Actualizar y Re-cotejar" después de actualizar el archivo

## 📝 Notas Importantes

1. **Formato de Expedientes**: El programa maneja números con o sin decimales
2. **Expedientes Múltiples**: Reconoce formato "12345 / 67890"
3. **Backup**: Se recomienda hacer copias de seguridad de las bases periódicamente
4. **Actualización**: Los cambios se guardan automáticamente al registrar

## 🔒 Seguridad de Datos

- Los datos se guardan localmente en tu equipo
- No se envía información a servidores externos
- Realiza backups regulares de tus archivos Excel
- Usa rutas accesibles y con permisos de escritura

## 📞 Soporte

Para reportar problemas o sugerencias:
- Revisa este README
- Verifica los mensajes en el área de "Información y Estado"
- Consulta el código fuente para detalles técnicos

## 📄 Licencia

Este programa es de uso libre para fines académicos y de investigación.

---

**Versión**: 1.0  
**Última actualización**: 2025  
**Desarrollado para**: Proyecto de tesis - Gestión de expedientes médicos
