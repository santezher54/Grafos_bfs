"""
sinceroute/graph.py
Módulo: Grafo + BFS — Proyecto SinceRoute
Lenguaje: Python 3
Estructura: Lista de adyacencia (dict de listas)
"""

import csv
from collections import deque
import time


# ──────────────────────────────────────────────
# Nombres descriptivos de cada nodo
# ──────────────────────────────────────────────
NODE_NAMES = {
    "N01": "UAJS Sede C",
    "N02": "Parque Santander",
    "N03": "Terminal de Transportes",
    "N04": "Clínica Las Peñitas",
    "N05": "Hospital Universitario",
    "N06": "C.C. Guatapurí",
    "N07": "Estadio Jaraguay",
    "N08": "Av. Alfonso López",
    "N09": "Parque Olaya Herrera",
    "N10": "Barrio El Toro",
    "N11": "Urb. Villa Mady",
    "N12": "Barrio La Campiña",
}


class Graph:
    """
    Grafo no dirigido representado mediante una Lista de Adyacencia.
    
    Esta estructura utiliza un diccionario donde:
    - La CLAVE es el identificador del nodo (str).
    - El VALOR es una lista de tuplas (vecino, nombre_via).
    
    Ventaja: Es muy eficiente para grafos dispersos (donde hay pocas aristas
    en comparación con el máximo posible).
    
    Complejidad Espacial: O(V + E)
      V = Número de vértices (nodos)
      E = Número de aristas (conexiones)
    """

    def __init__(self):
        # El diccionario almacena la estructura principal del grafo.
        # Ejemplo: {"N01": [("N02", "Calle 1"), ("N03", "Av 2")], ...}
        self.adjacency_list: dict[str, list[tuple[str, str]]] = {}

    # ── Construcción del grafo ──────────────────

    def add_node(self, node: str) -> None:
        """Agrega un nodo si aún no existe. O(1) amortizado."""
        if node not in self.adjacency_list:
            self.adjacency_list[node] = []

    def add_edge(self, node1: str, node2: str, via: str = "") -> None:
        """
        Agrega una arista no dirigida entre node1 y node2.
        O(1) amortizado.
        """
        self.add_node(node1)
        self.add_node(node2)
        self.adjacency_list[node1].append((node2, via))
        self.adjacency_list[node2].append((node1, via))

    def load_from_csv(self, filename: str) -> None:
        """
        Importa nodos y aristas desde un CSV con columnas:
            nodo1, nodo2, nombre_via
        La primera fila (encabezado) se omite automáticamente.

        Complejidad: O(E) donde E = número de aristas en el archivo.
        """
        with open(filename, newline="", encoding="utf-8") as f:
            reader = csv.reader(f)
            next(reader)  # saltar encabezado
            for row in reader:
                if len(row) < 2:
                    continue
                n1 = row[0].strip()
                n2 = row[1].strip()
                via = row[2].strip() if len(row) > 2 else ""
                self.add_edge(n1, n2, via)

    # ── Algoritmo BFS ──────────────────────────

    def bfs(self, start: str) -> tuple[list[str], dict[str, str | None]]:
        """
        Algoritmo de Búsqueda en Anchura (Breadth-First Search).
        
        Propósito: Recorrer el grafo "por niveles". Primero visita todos los 
        vecinos directos, luego los vecinos de los vecinos, y así sucesivamente.
        
        Es ideal para encontrar el camino más corto (en número de saltos) en 
        grafos no pesados.

        Retorna:
          - order   : Lista con el orden cronológico en que se visitaron los nodos.
          - bfs_tree: Diccionario de precedencia {hijo: padre}. Sirve para reconstruir
                      rutas y calcular niveles.
        
        Complejidad Temporal: O(V + E)
        """
        # Validación: El nodo inicial debe existir en el grafo.
        if start not in self.adjacency_list:
            raise ValueError(f"El nodo '{start}' no existe en el grafo.")

        # Estructuras necesarias:
        # 1. visited: Para no entrar en bucles infinitos.
        # 2. queue  : Usamos deque para que popleft() sea O(1).
        # 3. tree   : Mapea cada nodo con quien lo "descubrió".
        visited: set[str] = {start}
        queue: deque[str] = deque([start])
        order: list[str] = []
        bfs_tree: dict[str, str | None] = {start: None}

        while queue:
            # Extraemos el nodo más antiguo de la cola (FIFO)
            node = queue.popleft()
            order.append(node)

            # Exploramos los vecinos del nodo actual
            # Ordenamos por ID para que la salida sea siempre igual (determinista)
            neighbors = sorted(
                [vecino for vecino, _ in self.adjacency_list[node]]
            )
            for neighbor in neighbors:
                if neighbor not in visited:
                    visited.add(neighbor)      # Marcar como visitado
                    queue.append(neighbor)     # Añadir a la cola para explorar después
                    bfs_tree[neighbor] = node  # Registrar el padre para el árbol

        return order, bfs_tree

    # ── Componentes conexas ─────────────────────

    def connected_components(self) -> list[list[str]]:
        """
        Identifica las "islas" o componentes aisladas del grafo.
        
        Lógica:
        1. Empezamos con un conjunto de nodos visitados vacío.
        2. Iteramos por todos los nodos del grafo.
        3. Si un nodo NO ha sido visitado, significa que pertenece a una nueva 
           componente. Ejecutamos un BFS desde ahí para encontrar a todos sus 
           "parientes" conectados.
        
        Retorna: Una lista de listas, donde cada sublista es una componente.
        """
        visited: set[str] = set()
        components: list[list[str]] = []

        # Recorremos todos los nodos registrados
        for node in sorted(self.adjacency_list.keys()):
            if node not in visited:
                # Si encontramos un nodo no visitado, descubrimos una nueva isla
                order, _ = self.bfs(node)
                components.append(order)
                visited.update(order) # Marcamos toda la isla como visitada

        return components

    # ── Utilidades de impresión ─────────────────

    def print_adjacency_list(self) -> None:
        """Imprime la lista de adyacencia completa en consola. O(V + E)."""
        ancho = 60
        print("\n" + "=" * ancho)
        print("  LISTA DE ADYACENCIA — SinceRoute Sincelejo")
        print("=" * ancho)
        for node in sorted(self.adjacency_list.keys()):
            nombre = NODE_NAMES.get(node, node)
            vecinos = [v for v, _ in self.adjacency_list[node]]
            print(f"  {node} ({nombre})")
            print(f"       → {', '.join(sorted(vecinos))}")
        print("=" * ancho)

    def print_bfs_tree(
        self,
        bfs_tree: dict[str, str | None],
        order: list[str],
    ) -> None:
        """
        Imprime el árbol BFS con niveles y nombres de nodos.
        Calcula el nivel de cada nodo a partir del árbol.
        """
        # Calcular nivel de cada nodo
        levels: dict[str, int] = {}
        for node in order:
            parent = bfs_tree[node]
            if parent is None:
                levels[node] = 0
            else:
                levels[node] = levels[parent] + 1

        max_level = max(levels.values())

        ancho = 60
        print("\n" + "=" * ancho)
        print("  ÁRBOL BFS — desde N01 (UAJS Sede C)")
        print("=" * ancho)

        for lvl in range(max_level + 1):
            nodos_nivel = [n for n in order if levels[n] == lvl]
            print(f"\n  Nivel {lvl}:")
            for n in nodos_nivel:
                padre = bfs_tree[n]
                nombre = NODE_NAMES.get(n, n)
                if padre is None:
                    print(f"    {n} ({nombre})  ← RAÍZ")
                else:
                    nombre_padre = NODE_NAMES.get(padre, padre)
                    print(f"    {n} ({nombre})  ← {padre} ({nombre_padre})")
        print("=" * ancho)

    def print_components(self, components: list[list[str]]) -> None:
        """Informa si el grafo es conexo o tiene partes aisladas."""
        ancho = 60
        print("\n" + "=" * ancho)
        print("  ANÁLISIS DE CONECTIVIDAD")
        print("=" * ancho)
        if len(components) == 1:
            print(f"  ✓ El grafo ES CONEXO ({len(self.adjacency_list)} nodos, 1 componente).")
        else:
            print(f"  ✗ El grafo NO es conexo: {len(components)} componentes aisladas.")
            for i, comp in enumerate(components, 1):
                nombres = [f"{n}({NODE_NAMES.get(n,n)})" for n in comp]
                print(f"    Componente {i}: {', '.join(nombres)}")
        print("=" * ancho)
