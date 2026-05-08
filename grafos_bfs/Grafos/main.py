"""
sinceroute/main.py
Interfaz de línea de comandos (CLI) — Proyecto SinceRoute
Ejecutar: python main.py
"""

import time
from graph import Graph, NODE_NAMES

ANCHO = 60
CSV_FILE = "sincelejo_edges.csv"


def encabezado():
    print("\n" + "=" * ANCHO)
    print("       SINCEROUTE — Rutas de Sincelejo")
    print("       Módulo: Grafo + BFS  |  Bloque B  |  S3")
    print("=" * ANCHO)


def menu():
    print("\n  ¿Qué deseas hacer?")
    print("  [1] Mostrar lista de adyacencia")
    print("  [2] Ejecutar BFS desde un nodo elegido")
    print("  [3] Analizar componentes conexas")
    print("  [4] Escenario: eliminar Av. Alfonso López (N08)")
    print("  [5] Medir tiempo real de ejecución (perf_counter)")
    print("  [6] Encontrar camino más corto entre dos nodos")
    print("  [7] Salir")
    return input("\n  Opción: ").strip()


def construir_grafo(csv_file: str) -> Graph:
    """Carga el grafo desde CSV y mide el tiempo."""
    t0 = time.perf_counter()
    g = Graph()
    g.load_from_csv(csv_file)
    t1 = time.perf_counter()
    print(f"\n  ✓ Grafo cargado en {(t1 - t0) * 1_000_000:.2f} µs")
    print(f"    Nodos: {len(g.adjacency_list)}  |  "
          f"Aristas: {sum(len(v) for v in g.adjacency_list.values()) // 2}")
    return g


def opcion_adyacencia(g: Graph):
    g.print_adjacency_list()


def seleccionar_nodo(g: Graph, prompt: str = "Ingresa nodo: ") -> str | None:
    """
    Permite al usuario seleccionar un nodo válido del grafo.
    Retorna el nodo o None si la entrada no es válida.
    """
    print(f"\n  Nodos disponibles: {', '.join(sorted(g.adjacency_list.keys()))}")
    nodo = input(f"  {prompt}").strip().upper()
    
    if nodo not in g.adjacency_list:
        print(f"  ✗ El nodo '{nodo}' no existe en el grafo.")
        return None
    return nodo


def reconstruir_camino(bfs_tree: dict[str, str | None], start: str, end: str) -> list[str] | None:
    """
    Reconstruye el camino desde start hasta end usando el árbol BFS.
    Retorna la ruta o None si no existe camino.
    """
    # Verificar si el nodo final fue alcanzado durante BFS
    if end not in bfs_tree:
        return None
    
    # Reconstruir el camino desde end hacia start siguiendo los padres
    camino = []
    actual = end
    while actual is not None:
        camino.append(actual)
        actual = bfs_tree[actual]
    
    camino.reverse()  # Invertir para que vaya de start a end
    return camino


def opcion_camino_corto(g: Graph):
    """
    Encuentra el camino más corto entre dos nodos usando BFS.
    """
    print("\n" + "=" * ANCHO)
    print("  ENCONTRAR CAMINO MÁS CORTO")
    print("=" * ANCHO)
    
    nodo_inicio = seleccionar_nodo(g, "Nodo de inicio: ")
    if nodo_inicio is None:
        return
    
    nodo_final = seleccionar_nodo(g, "Nodo de final: ")
    if nodo_final is None:
        return
    
    # Ejecutar BFS desde el nodo inicial
    try:
        order, tree = g.bfs(nodo_inicio)
    except ValueError as e:
        print(f"  ✗ Error: {e}")
        return
    
    # Reconstruir el camino
    camino = reconstruir_camino(tree, nodo_inicio, nodo_final)
    
    if camino is None:
        print(f"\n  ✗ No existe camino entre {nodo_inicio} y {nodo_final}.")
        return
    
    # Mostrar el camino encontrado
    print(f"\n  ✓ Camino encontrado (distancia: {len(camino) - 1} aristas):")
    print("\n  " + " → ".join([f"{n}\n    ({NODE_NAMES.get(n, n)})" if i > 0 else f"{n} ({NODE_NAMES.get(n, n)})" 
                              for i, n in enumerate(camino)]))
    print("\n" + "=" * ANCHO)


def opcion_bfs(g: Graph):
    nodo_inicio = seleccionar_nodo(g, "Nodo de inicio para BFS: ")
    if nodo_inicio is None:
        return
    
    t0 = time.perf_counter()
    order, tree = g.bfs(nodo_inicio)
    t1 = time.perf_counter()

    g.print_bfs_tree(tree, order)

    print(f"\n  Orden de visita completo:")
    print("  " + " → ".join(order))
    print(f"\n  Tiempo BFS: {(t1 - t0) * 1_000_000:.2f} µs")
    print(f"  Complejidad teórica: O(V + E) = O({len(g.adjacency_list)} + "
          f"{sum(len(v) for v in g.adjacency_list.values()) // 2}) = "
          f"O({len(g.adjacency_list) + sum(len(v) for v in g.adjacency_list.values()) // 2})")


def opcion_componentes(g: Graph):
    components = g.connected_components()
    g.print_components(components)


def opcion_sin_n08():
    """
    Simulación de Escenario: ¿Qué sucede si se bloquea una vía principal?
    
    Este método demuestra la vulnerabilidad de la red. Elimina el nodo N08 
    (Av. Alfonso López) y verifica si el resto de la ciudad sigue conectada 
    o si se crean áreas aisladas.
    """
    print("\n" + "=" * ANCHO)
    print("  ESCENARIO: Eliminar N08 (Av. Alfonso López)")
    print("=" * ANCHO)

    # Creamos una copia de trabajo del grafo
    g2 = Graph()
    g2.load_from_csv(CSV_FILE)

    # Lógica de eliminación manual del nodo:
    if "N08" in g2.adjacency_list:
        # 1. Obtener quiénes eran sus vecinos
        vecinos_n08 = [v for v, _ in g2.adjacency_list["N08"]]
        
        # 2. Borrar la entrada de N08 en el diccionario
        del g2.adjacency_list["N08"]
        
        # 3. Borrar a N08 de las listas de sus antiguos vecinos
        for vecino in vecinos_n08:
            g2.adjacency_list[vecino] = [
                (v, via) for v, via in g2.adjacency_list[vecino]
                if v != "N08"
            ]

    print(f"\n  Grafo sin N08: {len(g2.adjacency_list)} nodos, "
          f"{sum(len(v) for v in g2.adjacency_list.values()) // 2} aristas")

    # Analizar si el grafo se rompió en pedazos
    components = g2.connected_components()
    g2.print_components(components)

    if len(components) > 1:
        print("\n  ANÁLISIS:")
        print("  Al eliminar N08, el grafo se FRAGMENTA.")
        print("  Nodos que quedan desconectados de N01 (UAJS):")
        # Identificamos las islas que NO tienen acceso al punto de partida N01
        for comp in components:
            if "N01" not in comp:
                for n in comp:
                    print(f"    • {n} — {NODE_NAMES.get(n, n)}")
    else:
        print("\n  El grafo sigue siendo conexo sin N08.")

    # Intentamos ejecutar un BFS en el grafo dañado para ver el nuevo alcance
    print("\n  Nuevas rutas desde N01 en el grafo reducido:")
    try:
        order2, tree2 = g2.bfs("N01")
        g2.print_bfs_tree(tree2, order2)
        print(f"\n  Resumen: Ahora solo son alcanzables {len(order2)} de {len(g2.adjacency_list)} nodos.")
    except ValueError as e:
        print(f"  Error: {e}")


def opcion_benchmark(g: Graph):
    """
    Mide el tiempo real de ejecución de BFS con perf_counter.
    Ejecuta 1000 repeticiones para promediar.
    """
    repeticiones = 1_000
    print(f"\n  Ejecutando BFS x{repeticiones} para medir tiempo real...")

    tiempos = []
    for _ in range(repeticiones):
        t0 = time.perf_counter()
        g.bfs("N01")
        t1 = time.perf_counter()
        tiempos.append(t1 - t0)

    promedio_us = (sum(tiempos) / len(tiempos)) * 1_000_000
    minimo_us   = min(tiempos) * 1_000_000
    maximo_us   = max(tiempos) * 1_000_000

    V = len(g.adjacency_list)
    E = sum(len(v) for v in g.adjacency_list.values()) // 2

    print("\n" + "=" * ANCHO)
    print("  ANÁLISIS DE COMPLEJIDAD — BFS SinceRoute")
    print("=" * ANCHO)
    print(f"  Nodos (V)        : {V}")
    print(f"  Aristas (E)      : {E}")
    print(f"  V + E            : {V + E}")
    print(f"  Complejidad Big-O: O(V + E) = O({V + E})")
    print(f"\n  Tiempo promedio  : {promedio_us:.4f} µs")
    print(f"  Tiempo mínimo    : {minimo_us:.4f} µs")
    print(f"  Tiempo máximo    : {maximo_us:.4f} µs")
    print(f"\n  El tiempo real ({promedio_us:.2f} µs) es proporcional a")
    print(f"  O(V+E) = O({V+E}), lo que confirma la complejidad lineal.")
    print("=" * ANCHO)


def main():
    encabezado()

    try:
        g = construir_grafo(CSV_FILE)
    except FileNotFoundError:
        print(f"\n  ERROR: No se encontró '{CSV_FILE}'.")
        print("  Asegúrate de que el CSV esté en el mismo directorio.")
        return

    while True:
        opcion = menu()

        if opcion == "1":
            opcion_adyacencia(g)
        elif opcion == "2":
            opcion_bfs(g)
        elif opcion == "3":
            opcion_componentes(g)
        elif opcion == "4":
            opcion_sin_n08()
        elif opcion == "5":
            opcion_benchmark(g)
        elif opcion == "6":
            opcion_camino_corto(g)
        elif opcion == "7":
            print("\n  Hasta luego. ¡Éxitos en la sustentación!\n")
            break
        else:
            print("  Opción no válida. Intenta de nuevo.")


if __name__ == "__main__":
    main()
