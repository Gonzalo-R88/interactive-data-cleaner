import pandas as pd
import numpy as np
import os
import chardet
import unicodedata
import re
from datetime import datetime
import tkinter as tk
from tkinter import filedialog
import sys

def seleccionar_archivo():
    """Abre un cuadro de diálogo para seleccionar el archivo de entrada."""
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    ruta = filedialog.askopenfilename(
        title="Selecciona el dataset (CSV o Excel)",
        filetypes=[("Archivos de datos", "*.csv *.xlsx *.xls"), ("Todos", "*.*")]
    )
    root.destroy()
    return ruta

def seleccionar_destino_guardado(nombre_sugerido):
    """Abre un cuadro de diálogo para seleccionar dónde guardar el archivo."""
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    ruta = filedialog.asksaveasfilename(
        title="Guardar archivo limpio como",
        initialfile=nombre_sugerido,
        defaultextension=".csv",
        filetypes=[("Archivo CSV", "*.csv"), ("Todos", "*.*")]
    )
    root.destroy()
    return ruta

def detectar_encoding(ruta):
    """Detecta la codificación de un archivo CSV."""
    with open(ruta, 'rb') as f:
        resultado = chardet.detect(f.read(10000))
    return resultado['encoding']

def cargar_datos(ruta):
    """Carga datos manejando encodings y separadores automáticos."""
    ext = os.path.splitext(ruta)[1].lower()
    if ext in ['.xlsx', '.xls']:
        return pd.read_excel(ruta)
    
    encoding = detectar_encoding(ruta)
    separadores = [',', ';', '\t']
    
    for sep in separadores:
        try:
            df = pd.read_csv(ruta, sep=sep, encoding=encoding)
            if len(df.columns) > 1:
                print(f"--- Archivo cargado exitosamente con separador '{sep}' y encoding '{encoding}' ---")
                return df
        except Exception:
            continue
            
    raise ValueError("No se pudo determinar el separador del CSV.")

def normalizar_columnas(df):
    """Convierte columnas a snake_case, quita acentos y caracteres especiales."""
    def limpiar_texto(texto):
        texto = str(texto)
        texto = unicodedata.normalize('NFD', texto).encode('ascii', 'ignore').decode('utf-8')
        texto = re.sub(r'[^a-zA-Z0-9\s]', '', texto)
        return texto.strip().lower().replace(' ', '_')

    df.columns = [limpiar_texto(col) for col in df.columns]
    return df

def optimizar_tipos(df):
    """Optimiza memoria y detecta fechas automáticamente."""
    for col in df.columns:
        # 1. Limpieza de strings
        if df[col].dtype == 'object':
            df[col] = df[col].astype(str).str.strip()
            
            # 2. Intento de conversión a fecha
            if any(key in col.lower() for key in ['fecha', 'date', 'ano', 'month', 'periodo']):
                try:
                    df[col] = pd.to_datetime(df[col], errors='ignore')
                except: pass

        # 3. Optimización numérica
        if pd.api.types.is_numeric_dtype(df[col]):
            if pd.api.types.is_integer_dtype(df[col]):
                df[col] = pd.to_numeric(df[col], downcast='integer')
            else:
                df[col] = pd.to_numeric(df[col], downcast='float')
        
        # 4. Categorización (baja cardinalidad)
        if df[col].dtype == 'object' and df[col].nunique() / len(df) < 0.05:
            df[col] = df[col].astype('category')
            
    return df

def manejar_nulos(df, umbral=0.9):
    """Interacción para decidir qué hacer con valores nulos y umbral automático."""
    # 1. Eliminar columnas con demasiados nulos automáticamente
    for col in df.columns:
        pct = df[col].isnull().sum() / len(df)
        if pct > umbral:
            print(f"--- Columna '{col}' eliminada automáticamente (>{umbral*100}% nulos) ---")
            df.drop(columns=[col], inplace=True)

    cols_con_nulos = df.columns[df.isnull().any()].tolist()
    if not cols_con_nulos:
        print("No se encontraron valores nulos.")
        return df

    for col in cols_con_nulos:
        nulos = df[col].isnull().sum()
        pct = (nulos / len(df)) * 100
        print(f"\nColumna '{col}': {nulos} nulos ({pct:.2f}%)")
        print("1. Eliminar filas con nulos")
        print("2. Llenar con la Media (Númerico) o Moda (Texto)")
        print("3. Llenar con valor específico (ej. 'Desconocido', 0)")
        print("4. Eliminar columna completa")
        print("5. No hacer nada")
        
        opcion = input("Selecciona una opción (1-5): ")
        
        if opcion == '1':
            df.dropna(subset=[col], inplace=True)
        elif opcion == '2':
            if pd.api.types.is_numeric_dtype(df[col]):
                df[col].fillna(df[col].mean(), inplace=True)
            else:
                df[col].fillna(df[col].mode()[0], inplace=True)
        elif opcion == '3':
            valor = input(f"Introduce el valor para '{col}': ")
            df[col].fillna(valor, inplace=True)
        elif opcion == '4':
            df.drop(columns=[col], inplace=True)
            
    return df

def manejar_outliers(df):
    """Detecta y maneja outliers usando IQR."""
    cols_num = df.select_dtypes(include=[np.number]).columns
    for col in cols_num:
        Q1 = df[col].quantile(0.25)
        Q3 = df[col].quantile(0.75)
        IQR = Q3 - Q1
        inf = Q1 - 1.5 * IQR
        sup = Q3 + 1.5 * IQR
        
        outliers = df[(df[col] < inf) | (df[col] > sup)]
        if not outliers.empty:
            print(f"\nDetectados {len(outliers)} outliers en '{col}' (Límites: {inf:.2f} a {sup:.2f})")
            print("1. Eliminar outliers")
            print("2. Capear (sustituir por los límites)")
            print("3. Crear columna indicadora")
            print("4. No hacer nada")
            
            opcion = input("Selecciona una opción (1-4): ")
            if opcion == '1':
                df = df[(df[col] >= inf) & (df[col] <= sup)]
            elif opcion == '2':
                df[col] = np.clip(df[col], inf, sup)
            elif opcion == '3':
                df[f'{col}_outlier'] = ((df[col] < inf) | (df[col] > sup)).astype(int)
    return df

def reporte_calidad(df_ini, df_fin):
    """Muestra un resumen de los cambios realizados."""
    print("\n" + "="*40)
    print("      REPORTE DE CALIDAD DE DATOS")
    print("="*40)
    print(f"Filas originales: {len(df_ini)} | Finales: {len(df_fin)}")
    print(f"Columnas originales: {len(df_ini.columns)} | Finales: {len(df_fin.columns)}")
    
    nulos_ini = df_ini.isnull().sum().sum()
    nulos_fin = df_fin.isnull().sum().sum()
    print(f"Nulos totales: {nulos_ini} -> {nulos_fin}")
    
    duplicados = len(df_ini) - len(df_ini.drop_duplicates())
    print(f"Duplicados eliminados (automático): {duplicados}")
    print("="*40)

def main():
    print("--- Iniciando Proceso de Limpieza Genérica ---")
    ruta = seleccionar_archivo()
    if not ruta:
        print("No se seleccionó ningún archivo.")
        return

    # 1. Carga
    df_original = cargar_datos(ruta)
    df = df_original.copy()
    
    # 2. Limpieza básica automática e interactiva
    dups = df.duplicated().sum()
    if dups > 0:
        print(f"\nSe encontraron {dups} filas duplicadas.")
        resp = input("¿Deseas eliminarlas? (s/n): ").lower()
        if resp == 's':
            df.drop_duplicates(inplace=True)
    
    df = normalizar_columnas(df)
    
    # 3. Optimización y tipos
    df = optimizar_tipos(df)
    
    # 4. Interacción: Nulos
    df = manejar_nulos(df)
    
    # 5. Interacción: Outliers
    df = manejar_outliers(df)
    
    # 6. Reporte y Guardado
    reporte_calidad(df_original, df)
    
    ts = datetime.now().strftime("%Y%m%d_%H%M")
    nombre_base = os.path.splitext(os.path.basename(ruta))[0]
    nombre_sugerido = f"{nombre_base}_limpio_{ts}.csv"
    
    ruta_salida = seleccionar_destino_guardado(nombre_sugerido)
    
    if ruta_salida:
        df.to_csv(ruta_salida, index=False)
        print(f"\nArchivo guardado con éxito en: {ruta_salida}")
    else:
        print("\nGuardado cancelado por el usuario.")
 
if __name__ == "__main__":
    main()
