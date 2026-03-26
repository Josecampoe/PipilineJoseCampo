"""
Pipeline module - uses a Singly Linked List to define ordered stages.
Each stage node can only invoke the next stage after completing successfully.
"""
from __future__ import annotations
import random
import time


class StageNode:
    """A single node in the pipeline linked list representing one CI/CD stage."""

    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
        self.next: StageNode | None = None
        self.status: str = "pendiente"  # pendiente | ejecutando | exitoso | fallido

    def execute(self, log_callback) -> bool:
        """Simulates stage execution. Returns True on success, False on failure."""
        self.status = "ejecutando"
        log_callback(f"[{self.name}] Iniciando: {self.description}")
        time.sleep(0.3)  # simulate work

        # Random failure chance (10%) to simulate real CI/CD behavior
        if random.random() < 0.10:
            self.status = "fallido"
            log_callback(f"[{self.name}] FALLIDO - Error durante la ejecución")
            return False

        self.status = "exitoso"
        log_callback(f"[{self.name}] Completado exitosamente")
        return True

    def reset(self):
        self.status = "pendiente"

    def __repr__(self):
        return f"Stage({self.name}, {self.status})"


class Pipeline:
    """Singly linked list of pipeline stages executed sequentially."""

    def __init__(self):
        self.head: StageNode | None = None
        self._build_default_stages()

    def _build_default_stages(self):
        stages = [
            StageNode("Checkout", "Clonar repositorio y preparar workspace"),
            StageNode("Instalar Dependencias", "Instalar paquetes y librerías requeridas"),
            StageNode("Linter", "Analizar código en busca de errores de estilo"),
            StageNode("Pruebas Unitarias", "Ejecutar suite de pruebas automatizadas"),
            StageNode("Despliegue", "Publicar artefacto en entorno de producción"),
        ]
        self.head = stages[0]
        current = self.head
        for stage in stages[1:]:
            current.next = stage
            current = stage

    def reset_all(self):
        current = self.head
        while current:
            current.reset()
            current = current.next

    def get_all_stages(self) -> list[StageNode]:
        stages = []
        current = self.head
        while current:
            stages.append(current)
            current = current.next
        return stages

    def run(self, log_callback) -> tuple[bool, str]:
        """
        Traverses the linked list executing each stage.
        Stops on first failure. Returns (success, last_stage_name).
        """
        self.reset_all()
        current = self.head
        while current:
            success = current.execute(log_callback)
            if not success:
                return False, current.name
            current = current.next
        return True, "Despliegue"
