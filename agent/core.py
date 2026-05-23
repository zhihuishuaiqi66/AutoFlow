from __future__ import annotations
import asyncio
import json
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable, Optional
from rich.console import Console
from rich.table import Table

console = Console()

class TaskStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"

@dataclass
class Task:
    id: str
    name: str
    description: str
    tool: Optional[str] = None
    params: dict = field(default_factory=dict)
    depends_on: list[str] = field(default_factory=list)
    status: TaskStatus = TaskStatus.PENDING
    result: Any = None
    error: Optional[str] = None
    retries: int = 0

@dataclass
class Workflow:
    name: str
    description: str
    tasks: list[Task] = field(default_factory=list)

    def add_task(self, task: Task):
        self.tasks.append(task)

    def get_task(self, task_id: str) -> Optional[Task]:
        for task in self.tasks:
            if task.id == task_id:
                return task
        return None

    def get_ready_tasks(self) -> list[Task]:
        ready = []
        for task in self.tasks:
            if task.status != TaskStatus.PENDING:
                continue
            deps_met = all(
                self.get_task(dep).status == TaskStatus.COMPLETED
                for dep in task.depends_on
                if self.get_task(dep)
            )
            if deps_met:
                ready.append(task)
        return ready

    def is_complete(self) -> bool:
        return all(
            t.status in (TaskStatus.COMPLETED, TaskStatus.SKIPPED)
            for t in self.tasks
        )

    def print_status(self):
        table = Table(title=f"Workflow: {self.name}")
        table.add_column("Task", style="cyan")
        table.add_column("Status", style="green")
        table.add_column("Description")

        status_colors = {
            TaskStatus.PENDING: "dim",
            TaskStatus.RUNNING: "yellow",
            TaskStatus.COMPLETED: "green",
            TaskStatus.FAILED: "red",
            TaskStatus.SKIPPED: "dim",
        }

        for task in self.tasks:
            color = status_colors[task.status]
            table.add_row(
                task.name,
                f"[{color}]{task.status.value}[/{color}]",
                task.description[:50]
            )

        console.print(table)


class Agent:
    def __init__(self, tools: dict[str, Callable] = None, model: str = "MiMo-7B-RL"):
        self.tools = tools or {}
        self.model = model
        self.memory: list[dict] = []

    def register_tool(self, name: str, func: Callable):
        self.tools[name] = func

    async def plan(self, objective: str) -> list[dict]:
        console.print(f"\n[bold cyan]Planning:[/bold cyan] {objective}\n")

        prompt = f"""你是一个任务规划助手。请将以下目标分解为具体步骤：

目标：{objective}

请返回 JSON 格式的任务列表，每个任务包含：
- id: 任务唯一标识
- name: 任务名称
- description: 任务描述
- tool: 可用工具名称（file_read, file_write, web_search, data_process, shell）
- params: 工具参数
- depends_on: 依赖的前置任务 id 列表

可用工具：{list(self.tools.keys())}

只返回 JSON，不要其他文字。"""

        response = await self._call_llm(prompt)

        try:
            tasks = json.loads(response)
            if isinstance(tasks, dict) and "tasks" in tasks:
                tasks = tasks["tasks"]
            return tasks
        except json.JSONDecodeError:
            return [{"id": "task_1", "name": "执行任务", "description": objective, "tool": None, "params": {}, "depends_on": []}]

    async def execute(self, workflow: Workflow):
        console.print(f"\n[bold green]Executing workflow:[/bold green] {workflow.name}\n")
        workflow.print_status()

        while not workflow.is_complete():
            ready_tasks = workflow.get_ready_tasks()
            if not ready_tasks:
                if any(t.status == TaskStatus.RUNNING for t in workflow.tasks):
                    await asyncio.sleep(0.1)
                    continue
                console.print("[bold red]No ready tasks and none running. Stuck![/bold red]")
                break

            tasks_to_run = ready_tasks[:5]
            running = [self._run_task(task, workflow) for task in tasks_to_run]
            await asyncio.gather(*running)

        workflow.print_status()

        completed = sum(1 for t in workflow.tasks if t.status == TaskStatus.COMPLETED)
        failed = sum(1 for t in workflow.tasks if t.status == TaskStatus.FAILED)
        console.print(f"\n[bold]Results:[/bold] {completed} completed, {failed} failed\n")

    async def _run_task(self, task: Task, workflow: Workflow):
        task.status = TaskStatus.RUNNING
        console.print(f"[yellow]Running:[/yellow] {task.name}")

        for attempt in range(3):
            try:
                if task.tool and task.tool in self.tools:
                    task.result = await self.tools[task.tool](**task.params)
                elif task.tool:
                    prompt = f"请完成以下任务：{task.description}\n参数：{json.dumps(task.params, ensure_ascii=False)}"
                    task.result = await self._call_llm(prompt)
                else:
                    task.result = f"Task '{task.name}' completed"

                task.status = TaskStatus.COMPLETED
                console.print(f"[green]Completed:[/green] {task.name}")
                return

            except Exception as e:
                task.error = str(e)
                task.retries += 1
                if task.retries >= 3:
                    task.status = TaskStatus.FAILED
                    console.print(f"[red]Failed:[/red] {task.name} - {e}")
                    return
                await asyncio.sleep(1)

    async def _call_llm(self, prompt: str) -> str:
        await asyncio.sleep(0.1)
        self.memory.append({"role": "user", "content": prompt})

        response = f"[LLM Response to: {prompt[:50]}...]"
        self.memory.append({"role": "assistant", "content": response})
        return response
