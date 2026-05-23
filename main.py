#!/usr/bin/env python3
"""AutoFlow - AI 自动化工作流引擎"""
from __future__ import annotations
import asyncio
import argparse
import json
import sys
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from agent import Agent, Task, Workflow, Memory
from tools import (
    file_read, file_write, file_list, file_move,
    web_search, http_get,
    data_process, csv_analyze, json_transform,
)
from workflows import get_workflow, list_workflows, save_workflow
from workflows.templates import DEMO_WORKFLOW
from config import config

console = Console()

BANNER = """
[bold cyan]
    _                    _   _____ ____
   / \   __ _  ___ _ __ | | |__  /|  _ \\
  / _ \ / _` |/ _ \ '_ \| |   / / | |_) |
 / ___ \ (_| |  __/ |_) | |  / /_ |  _ <
/_/   \_\__, |\___| .__/|_| /____||_| \_\\
        |___/      |_|
[/bold cyan]
[dim]AI 自动化工作流引擎 v1.0[/dim]
"""


def register_tools(agent: Agent):
    agent.register_tool("file_read", file_read)
    agent.register_tool("file_write", file_write)
    agent.register_tool("file_list", file_list)
    agent.register_tool("file_move", file_move)
    agent.register_tool("web_search", web_search)
    agent.register_tool("http_get", http_get)
    agent.register_tool("data_process", data_process)
    agent.register_tool("csv_analyze", csv_analyze)
    agent.register_tool("json_transform", json_transform)


def create_workflow_from_tasks(tasks: list[dict]) -> Workflow:
    workflow = Workflow(name="custom", description="Custom workflow")
    for t in tasks:
        task = Task(
            id=t["id"],
            name=t.get("name", t["id"]),
            description=t.get("description", ""),
            tool=t.get("tool"),
            params=t.get("params", {}),
            depends_on=t.get("depends_on", []),
        )
        workflow.add_task(task)
    return workflow


async def run_workflow(agent: Agent, workflow_def: dict):
    workflow = Workflow(
        name=workflow_def["name"],
        description=workflow_def.get("description", ""),
    )

    for t in workflow_def["tasks"]:
        task = Task(
            id=t["id"],
            name=t.get("name", t["id"]),
            description=t.get("description", ""),
            tool=t.get("tool"),
            params=t.get("params", {}),
            depends_on=t.get("depends_on", []),
        )
        workflow.add_task(task)

    await agent.execute(workflow)


async def interactive_mode(agent: Agent):
    console.print(Panel("[bold]交互模式[/bold] - 输入任务描述，AI 会自动规划并执行\n输入 [cyan]quit[/cyan] 退出", border_style="cyan"))

    while True:
        try:
            user_input = Prompt.ask("\n[bold cyan]>[/bold cyan]")
        except (KeyboardInterrupt, EOFError):
            break

        if user_input.lower() in ("quit", "exit", "q"):
            break

        if not user_input.strip():
            continue

        console.print("\n[dim]Planning...[/dim]")
        tasks = await agent.plan(user_input)

        if not tasks:
            console.print("[red]Failed to create plan[/red]")
            continue

        workflow = create_workflow_from_tasks(tasks)

        console.print(f"\n[bold]Plan:[/bold] {len(workflow.tasks)} tasks")
        workflow.print_status()

        confirm = Prompt.ask("Execute?", choices=["y", "n"], default="y")
        if confirm == "y":
            await agent.execute(workflow)

        memory = Memory()
        memory.save("execution", {
            "objective": user_input,
            "tasks": len(workflow.tasks),
            "completed": sum(1 for t in workflow.tasks if t.status.value == "completed"),
        })


async def main():
    console.print(BANNER)

    parser = argparse.ArgumentParser(description="AutoFlow - AI 自动化工作流引擎")
    parser.add_argument("--workflow", "-w", help="运行指定工作流")
    parser.add_argument("--prompt", "-p", help="从自然语言创建工作流")
    parser.add_argument("--list", "-l", action="store_true", help="列出可用工作流")
    parser.add_argument("--interactive", "-i", action="store_true", help="交互模式")
    args = parser.parse_args()

    agent = Agent(model=config.model)
    register_tools(agent)

    if args.list:
        workflows = list_workflows()
        console.print("\n[bold]Available workflows:[/bold]")
        for w in workflows:
            console.print(f"  - {w}")
        return

    if args.workflow:
        try:
            workflow_def = get_workflow(args.workflow)
            await run_workflow(agent, workflow_def)
        except FileNotFoundError:
            console.print(f"[red]Workflow not found: {args.workflow}[/red]")
            console.print("Use --list to see available workflows")
        return

    if args.prompt:
        console.print(f"\n[bold cyan]Objective:[/bold cyan] {args.prompt}\n")
        tasks = await agent.plan(args.prompt)
        if tasks:
            workflow = create_workflow_from_tasks(tasks)
            await agent.execute(workflow)
        return

    if args.interactive:
        await interactive_mode(agent)
        return

    await interactive_mode(agent)


if __name__ == "__main__":
    asyncio.run(main())
