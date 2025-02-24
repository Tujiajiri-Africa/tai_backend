from .workflow import WorkflowEngine
from tai_backend.models.schema import WorkflowCreate
from typing import Dict, Any

class WorkflowExecutor:
    def __init__(self):
        self.engine = WorkflowEngine()
        
    async def execute_workflow(self, workflow: WorkflowCreate) -> Dict[str, Any]:
        graph = self.engine.create_workflow_graph(workflow.workflow_type)
        
        initial_state = {
            "workflow_id": str(workflow.id),
            "strategy_id": str(workflow.strategy_id),
            "parameters": workflow.parameters,
            "results": {},
            "errors": []
        }
        
        try:
            final_state = await graph.run(initial_state)
            return final_state
        except Exception as e:
            # Handle errors and logging
            raise