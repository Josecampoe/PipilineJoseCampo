"""
CI/CD Simulator - Main orchestrator that wires together all data structures.
"""
from backend.agent import AgentPool
from backend.job_queue import JobQueue, Job
from backend.deployment_stack import DeploymentStack, DeploymentVersion
from backend.pipeline import Pipeline
from backend.log_manager import LogManager


class CICDSimulator:
    """
    Orchestrates the full CI/CD simulation:
    - AgentPool (array) manages available runners
    - JobQueue (queue) holds pending jobs
    - DeploymentStack (stack) tracks production versions for rollback
    - Pipeline (linked list) defines ordered execution stages
    - LogManager (list) records all events
    """

    def __init__(self):
        self.agent_pool = AgentPool()
        self.job_queue = JobQueue()
        self.deployment_stack = DeploymentStack()
        self.pipeline = Pipeline()
        self.log_manager = LogManager()
        self._version_counter = 1
        self.history: list[dict] = []  # execution history log

    def submit_job(self, job_name: str, developer: str, repository: str) -> str:
        job = Job(name=job_name, developer=developer, repository=repository)
        self.job_queue.enqueue(job)
        self.log_manager.append(
            f"Job '{job_name}' enviado por {developer} desde '{repository}'", "INFO"
        )
        return f"Job '{job_name}' agregado a la cola."

    def run_next_job(self) -> dict:
        """
        Dequeues the next job, assigns it to an available agent,
        runs the pipeline, and pushes to deployment stack on success.
        """
        result = {
            "success": False,
            "message": "",
            "job": None,
            "agent": None,
            "failed_stage": None,
        }

        if self.job_queue.is_empty():
            result["message"] = "No hay jobs en la cola."
            return result

        agent = self.agent_pool.get_available_agent()
        if agent is None:
            result["message"] = "No hay agentes disponibles. Todos están ocupados."
            return result

        job = self.job_queue.dequeue()
        agent.assign_job(job.name)
        result["job"] = job
        result["agent"] = agent

        self.log_manager.append(
            f"Agente '{agent.name}' ({agent.os_type}) tomó el job '{job.name}'", "INFO"
        )

        def log(msg: str):
            level = "ERROR" if "FALLIDO" in msg else "SUCCESS" if "exitosamente" in msg else "INFO"
            self.log_manager.append(msg, level)

        success, last_stage = self.pipeline.run(log)

        agent.release()

        if success:
            version_tag = f"1.{self._version_counter}.0"
            self._version_counter += 1
            deployment = DeploymentVersion(
                version=version_tag,
                job_name=job.name,
                notes=f"Desplegado por {job.developer}",
            )
            self.deployment_stack.push(deployment)
            job.status = "completado"
            result["success"] = True
            result["version"] = version_tag
            result["message"] = f"Pipeline completado. Versión {version_tag} en producción."
            self.log_manager.append(
                f"Despliegue exitoso: versión {version_tag} en producción", "SUCCESS"
            )
        else:
            job.status = "fallido"
            result["failed_stage"] = last_stage
            result["message"] = f"Pipeline fallido en la etapa '{last_stage}'."
            self.log_manager.append(
                f"Job '{job.name}' falló en la etapa '{last_stage}'", "ERROR"
            )

        # Record in history
        from datetime import datetime
        self.history.append({
            "job": job.name,
            "developer": job.developer,
            "agent": agent.name,
            "os": agent.os_type,
            "success": result["success"],
            "failed_stage": result.get("failed_stage"),
            "version": result.get("version", "—"),
            "time": datetime.now().strftime("%H:%M:%S"),
        })

        return result

    def emergency_rollback(self) -> dict:
        """Pops current version and restores the previous one."""
        removed, restored = self.deployment_stack.rollback()
        if removed is None:
            msg = "No hay versiones para hacer rollback."
            self.log_manager.append(msg, "WARNING")
            return {"success": False, "message": msg}

        if restored:
            msg = f"Rollback: v{removed.version} revertida. Versión activa: v{restored.version}"
        else:
            msg = f"Rollback: v{removed.version} eliminada. No hay versión previa activa."

        self.log_manager.append(msg, "WARNING")
        return {"success": True, "message": msg, "removed": removed, "restored": restored}
