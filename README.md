# Interactive Data Cleaning Tool | Herramienta Interactiva de Limpieza de Datos

[🇬🇧 English Version](#english-version) | [🇪🇸 Versión en Español](#versión-en-español)

---

## English Version

### 🚀 Overview
A professional-grade, interactive Python script designed to clean and optimize datasets (CSV and Excel) with a user-friendly command-line interface and Windows file dialogs.

### ✨ Key Features
- **Interactive File Selection**: Uses `tkinter` to browse for files and select where to save the results.
- **Robust I/O**: 
    - Auto-detects encoding (UTF-8, ISO-8859-1, etc.) using `chardet`.
    - Automatically identifies separators (`,`, `;`, `\t`).
- **Data Standardization**:
    - Normalizes column names to `snake_case`.
    - Removes accents and special characters automatically.
    - Drops columns with >90% null values automatically.
- **Smart Data Types**:
    - Auto-detects date columns based on keywords.
    - Memory optimization (downcasting and categorization).
    - Unified string cleaning (`strip` and `lower`).
- **Interactive Imputation**: Choose how to handle nulls column by column (Mean, Mode, Constant, or Drop).
- **Outlier Management**: Uses the Interquartile Range ($IQR$) method to detect outliers and lets you choose whether to cap, drop, or mark them.
- **Quality Profiling**: Provides a comprehensive summary of changes and dataset health at the end of the process.

### 🛠️ Installation
1. Ensure you have Python 3.x installed.
2. Install the required libraries:
   ```bash
   pip install pandas numpy chardet openpyxl
   ```

### 📋 Usage
1. Run the script:
   ```bash
   python data_cleaning_tool.py
   ```
2. Select your dataset through the file explorer.
3. Follow the terminal prompts to decide on nulls and outliers.
4. Choose the destination and name for the cleaned CSV file.

---

## Versión en Español

### 🚀 Descripción General
Un script de Python profesional e interactivo diseñado para limpiar y optimizar conjuntos de datos (CSV y Excel) con una interfaz de comando amigable y diálogos de archivos de Windows.

### ✨ Características Principales
- **Selección Interactiva**: Utiliza `tkinter` para buscar archivos y seleccionar dónde guardar los resultados.
- **E/S Robusta**: 
    - Detecta automáticamente la codificación (`chardet`).
    - Identifica automáticamente el separador del archivo (`,`, `;`, `\t`).
- **Estandarización de Datos**:
    - Normaliza nombres de columnas a `snake_case`.
    - Elimina acentos y caracteres especiales automáticamente.
    - Elimina columnas con más del 90% de nulos automáticamente.
- **Tipos de Datos Inteligentes**:
    - Detección automática de fechas por palabras clave.
    - Optimización de memoria (reducción de tipos numéricos y categorización).
    - Limpieza unificada de cadenas de texto (`strip` y `lower`).
- **Imputación Interactiva**: Decide cómo manejar nulos columna por columna (Media, Moda, Constante o Eliminar).
- **Gestión de Outliers**: Utiliza el método del Rango Intercuartílico ($IQR$) y te permite elegir entre capear, eliminar o marcar los valores atípicos.
- **Perfil de Calidad**: Ofrece un resumen detallado de los cambios y la salud del dataset al finalizar.

### 🛠️ Instalación
1. Asegúrate de tener Python 3.x instalado.
2. Instala las librerías necesarias:
   ```bash
   pip install pandas numpy chardet openpyxl
   ```

### 📋 Uso
1. Ejecuta el script:
   ```bash
   python data_cleaning_tool.py
   ```
2. Selecciona tu dataset a través del explorador de archivos.
3. Sigue las instrucciones en la terminal para decidir sobre nulos y outliers.
4. Elige el destino y nombre para el CSV limpio final.
