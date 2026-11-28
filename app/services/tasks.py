from threading import Lock

from fastapi import HTTPException

from app.schemas.task import TaskCreate, TaskRead


class TaskService:
    def __init__(self):
        self.tasks: dict[int, TaskRead] = {}
        self.next_id = 1
        self.lock = Lock()

    def list(self):
        with self.lock:
            return list(self.tasks.values())

    def get(self, task_id: int):
        with self.lock:
            return self._get(task_id)

    def _get(self, task_id: int):
        if task_id not in self.tasks:
            raise HTTPException(404, 'Task not found')
        return self.tasks[task_id]

    def create(self, data: TaskCreate):
        with self.lock:
            task = TaskRead(id=self.next_id, **data.model_dump())
            self.tasks[task.id] = task
            self.next_id += 1
            return task

    def update(self, task_id: int, data: TaskCreate):
        with self.lock:
            self._get(task_id)
            task = TaskRead(id=task_id, **data.model_dump())
            self.tasks[task_id] = task
            return task

    def delete(self, task_id: int):
        with self.lock:
            self._get(task_id)
            del self.tasks[task_id]


service = TaskService()
