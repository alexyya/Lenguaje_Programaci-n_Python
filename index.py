import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
# ===== PARADIGMA ORIENTADO A OBJETOS =====
class AnalizadordeDatos:
    def __init__(self):
        self.filepath = "Datos_excel.xlsx"    # archivo fijo
        self.df = pd.read_excel(self.filepath) # cargamos directamente
        self.results = {}                      # diccionario de resultados
        self.available_columns = tuple(self.df.columns) # columnas disponibles
        self.categoricas_especiales = ['Curso'] # Columnas especiales categóricas
        self.no_analizables = ['ID_Estudiante', 'Estudiante'] # Columnas no analizadas
        self.numericas_validas = [col for col in self.available_columns if col not in self.categoricas_especiales] # Columnas n# válidas

  # ===== Mostrar ruta de excel =====
    def mostrar_ruta(self):
        ruta_completa = os.path.abspath(self.filepath)
        print(f"La ruta completa del Excel es:\n{ruta_completa}")

# ===== Seleccionar columna para analizar =====
    def seleccionar_columna(self):
        print("\nColumnas habilitadas para análisis:")
        for col in self.numericas_validas + self.categoricas_especiales:
            print(f"- {col}")
        col = input("Ingrese el nombre de la columna a analizar: ").strip()
        if col in self.no_analizables:
            print(f"La columna '{col}' no puede ser analizada. Redirigiendo al menú principal...")
            return None  
        if col not in self.numericas_validas + self.categoricas_especiales:
            raise ValueError(f"La columna '{col}' no se puede analizar.")
        return col
# ===== ANALISIS COLUMNA NUMERICA =====
    def analizar_columna(self, col):
        if col in self.numericas_validas:
            series = pd.to_numeric(self.df[col], errors='coerce').dropna()
            if series.empty:
                raise ValueError("La columna no tiene datos numéricos válidos.")
            self.results['metrics'] = {
                'columna': col,
                'media': np.mean(series),
                'max': np.max(series),
                'min': np.min(series),
                'index_max': int(series.idxmax()),
                'index_min': int(series.idxmin())
            }
        elif col in self.categoricas_especiales:
            # Para columnas categóricas especiales, se muestra la moda
            counts = self.df[col].value_counts()
            top = counts.idxmax() if not counts.empty else None
            freq = counts.max() if not counts.empty else 0
            top3 = counts.head(3).to_dict()  # top 3 valores y sus frecuencias
            self.results['metrics'] = {
             'columna': col,
             'moda': top,
             'frecuencia': freq,
             'top3': top3
        }
        return self.results['metrics']
# ===== IDENTIFICACION DE VALORES CLAVE PARA CURSO =====
    def valores_clave_curso(self):
        if 'Curso' not in self.df.columns:
            return {}

        df = self.df.copy()

        # Curso con mejor promedio de Nota_Final
        if 'Nota_Final' in df.columns:
            promedio_notas = df.groupby('Curso')['Nota_Final'].mean()
            mejor_promedio_curso = promedio_notas.idxmax()
            valor_mejor_promedio = promedio_notas.max()
        else:
            mejor_promedio_curso = None
            valor_mejor_promedio = None

        # Curso que más estudiaron (Horas_Estudio_Semanal)
        if 'Horas_Estudio_Semanal' in df.columns:
            horas_curso = df.groupby('Curso')['Horas_Estudio_Semanal'].sum()
            curso_mas_horas = horas_curso.idxmax()
            valor_mas_horas = horas_curso.max()
        else:
            curso_mas_horas = None
            valor_mas_horas = None

        return {
            'mejor_promedio_notas': {'curso': mejor_promedio_curso, 'valor': valor_mejor_promedio},
            'curso_mas_estudio': {'curso': curso_mas_horas, 'valor': valor_mas_horas}
        }   

 # ===== IDENTIFICACION DE VALORES CLAVE =====
    def identificar_valores_clave(self, col):
        if col in self.numericas_validas:
            series = pd.to_numeric(self.df[col], errors='coerce').dropna()
            if series.empty:
                self.results['key_values'] = {}
                return self.results['key_values']
            # Mejor registro general
            idx_best = series.idxmax()
            best_row = self.df.loc[idx_best].to_dict()
            # Top 3 registros
            top3_idx = series.nlargest(3).index
            top3_rows = [self.df.loc[i].to_dict() for i in top3_idx]
            self.results['key_values'] = {
             'mejor_general': {
                   'fila_index': int(idx_best),
                    'valor': float(series.loc[idx_best]),
                    'registro': best_row
              },
              'top3': top3_rows
        }

        elif  col == 'Curso':

            counts = self.df[col].value_counts()
            key_values = {
                'moda': counts.idxmax() if not counts.empty else None,
                'frecuencia': counts.max() if not counts.empty else 0,
                'top3': counts.head(3).to_dict() if not counts.empty else {}
            }
            # Curso con mejor promedio de Nota_Final
            if 'Nota_Final' in self.df.columns:
                promedio_notas = self.df.groupby('Curso')['Nota_Final'].mean()
                key_values['mejor_promedio_notas'] = {
                    'curso': promedio_notas.idxmax(),
                    'valor': promedio_notas.max()
                }
            # Curso con más Horas_Estudio_Semanal
            if 'Horas_Estudio_Semanal' in self.df.columns:
                horas_estudio = self.df.groupby('Curso')['Horas_Estudio_Semanal'].sum()
                key_values['curso_mas_estudio'] = {
                    'curso': horas_estudio.idxmax(),
                    'valor': horas_estudio.max()
                }

            self.results['key_values'] = key_values
        else:
        # Para columnas no analizadas, no hay valores clave
            self.results['key_values'] = {}

        return self.results['key_values']    
  
# ===== REPORTE =====
    def imprimir_reporte(self,col):
        metrics = self.results.get('metrics', {})
        kv = self.results.get('key_values', {})
        print("\n" + "="*50)
        print(f"Reporte para la columna: {col}")
        print("="*50)
        # Métricas
        if col in self.numericas_validas:
         print("Análisis de métricas estadísticas:")
         print(f"Media Aritmética: {metrics.get('media', 'N/A'):.4f}")
         print(f"Valor Máximo: {metrics.get('max', 'N/A')}")
         print(f"Valor Mínimo: {metrics.get('min', 'N/A')}")
        elif col in self.categoricas_especiales:
         print("Análisis de métricas estadísticas:")
         print(f"Moda: {metrics.get('moda', 'N/A')}")
         print(f"Frecuencia: {metrics.get('frecuencia', 'N/A')}")
         print("Top 3 más frecuentes:")
         for i, (val, freq) in enumerate(metrics.get('top3', {}).items(), 1):
            print(f"{i}. {val} - {freq} veces")

        print("-"*50)

        # Valores clave
        print("Valores clave:")
        if col in self.numericas_validas and 'mejor_general' in kv:
            mg = kv['mejor_general']
            est_id = mg['registro'].get('ID_Estudiante', 'N/A')
            est_name = mg['registro'].get('Estudiante', 'N/A')
            print(f"Mejor registro general: fila {mg['fila_index']}, ID: {est_id}, Estudiante: {est_name}, Valor: {mg['valor']}")
            print("\nTop 3 registros generales:")
            for i, row in enumerate(kv['top3'], 1):
                est_id = row.get('ID_Estudiante', 'N/A')
                est_name = row.get('Estudiante', 'N/A')
                val = row.get(col)
                print(f"{i}. ID: {est_id}, Estudiante: {est_name}, Valor: {val}")

        elif col in self.categoricas_especiales:
            print(f"Curso con mejor promedio de Nota_Final: {kv.get('mejor_promedio_notas', {}).get('curso', 'N/A')} "
                f"(promedio {kv.get('mejor_promedio_notas', {}).get('valor', 'N/A'):.2f})")
            print(f"Curso con más Horas_Estudio_Semanal: {kv.get('curso_mas_estudio', {}).get('curso', 'N/A')} "
                f"(total {kv.get('curso_mas_estudio', {}).get('valor', 'N/A')})")

    print("="*50 + "\n")

# ===== GRAFICAS OPCIONALES =====
    def graficar_columna(self, col):
        if col in self.numericas_validas:
            series = pd.to_numeric(self.df[col], errors='coerce').dropna()
            if series.empty:
                print("No hay datos válidos para graficar.")
                return
            plt.figure()
            plt.hist(series, bins=10)
            plt.title(f'Histograma de {col}')
            plt.xlabel(col)
            plt.ylabel('Frecuencia')
            plt.show()
            
        else:
            counts = self.df[col].value_counts()
            plt.figure()
            counts.plot(kind='bar')
            plt.title(f'Moda de {col}')
            plt.xlabel(col)
            plt.ylabel('Frecuencia')
            plt.show()

# ===== MENU INTERACTIVO =====
def menu_interactivo():
    analizador = AnalizadordeDatos()
    columna_actual = None

    while True:
        print("\n=== MENU ANALIZADOR DE DATOS ===")
        print("1. Mostrar datos del Excel")
        print("2. Mostrar ruta del archivo")
        print("3. Seleccionar columna a analizar")
        print("4. Salir")

        opcion = input("Ingrese una opción (1-4): ").strip()

        if opcion == '1':
            while True:
                print("\n--- Mostrar datos del Excel ---")
                print("1.1 Primeras 10 filas")
                print("1.2 Últimas 10 filas")
                print("1.3 Volver al menú principal")
                subop = input("Ingrese opción (1.1-1.3): ").strip()
                if subop == '1.1':
                    print(analizador.df.head(10))
                elif subop == '1.2':
                    print(analizador.df.tail(10))
                elif subop == '1.3':
                    break
                else:
                    print("Opción inválida.")

        elif opcion == '2':
            analizador.mostrar_ruta()

        elif opcion == '3':
            try:
                columna_actual = analizador.seleccionar_columna()
                if columna_actual is None:
                    continue
                print(f"Columna '{columna_actual}' seleccionada.")

                # Submenú 3.x
                while True:
                    print(f"\n--- Submenú para columna '{columna_actual}' ---")
                    print(f"3.1 Reporte para la columna '{columna_actual}' ")
                    print(f"3.2 Grafico para la columna '{columna_actual}'")
                    print("3.3 Regresar al menú principal")
                    sub = input("Ingrese opción (3.1-3.4): ").strip()
                    if sub == '3.1':
                        try:
                                analizador.analizar_columna(columna_actual)
                                analizador.identificar_valores_clave(columna_actual)
                                analizador.imprimir_reporte(columna_actual)
                        except ValueError as e:
                                print(e)
                   
                    elif sub == '3.2':
                        analizador.graficar_columna(columna_actual)
                    elif sub == '3.3':
                        break
                    else:
                        print("Opción inválida.")
            except Exception as e:
                print(e)

        elif opcion == '4':
            print("Saliendo del programa...")
            break
        else:
            print("Opción inválida.")

if __name__ == "__main__":
    menu_interactivo()