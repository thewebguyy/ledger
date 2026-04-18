import typer
import json
from rich.console import Console
from rich.table import Table
from db.session import SessionLocal
from core.models import Prompt, Execution
from use_cases.prompt_use_cases import PromptUseCases
from core.config_manager import config_manager
from plugins.registry import registry
import os

app = typer.Typer(
    name="ledger",
    help="⚖️ Ledger: Production-grade prompt management and execution system.",
    rich_markup_mode="rich"
)
console = Console()

def apply_config():
    """Load config into environment variables"""
    config = config_manager.load_config()
    def flatten_config(d, prefix=""):
        for k, v in d.items():
            new_key = f"{prefix}{k}".upper().replace(".", "_")
            if isinstance(v, dict):
                flatten_config(v, f"{prefix}{k}_")
            else:
                os.environ[new_key] = str(v)
    flatten_config(config)

@app.command()
def config_set(key: str, value: str):
    """Set a configuration value (e.g., openai.api_key)"""
    config_manager.set(key, value)
    console.print(f"[green]Set {key} = {value}[/green]")

@app.command()
def plugins():
    """List all installed plugins and their details"""
    table = Table(title="Installed Plugins")
    table.add_column("Plugin", style="cyan")
    table.add_column("Version", style="magenta")
    table.add_column("Author", style="green")
    table.add_column("Description", style="white")

    for plugin_name in registry.list_plugins():
        description = "No description"
        author = "Unknown"
        version = "Unknown"
        
        manifest_path = os.path.join("plugins_official", plugin_name, "manifest.json")
        if os.path.exists(manifest_path):
            with open(manifest_path, "r") as f:
                data = json.load(f)
                description = data.get("description", description)
                author = data.get("author", author)
                version = data.get("version", version)
        else:
            try:
                p = registry.get(plugin_name)
                version = getattr(p, "version", version)
            except:
                pass

        table.add_row(plugin_name, version, author, description)
    
    console.print(table)

@app.command()
def create_prompt(
    name: str = typer.Argument(..., help="Unique name for the prompt"),
    template: str = typer.Argument(..., help="Prompt template with {variables}"),
    provider: str = typer.Option("mock", help="Provider plugin (mock, openai)"),
    params: str = typer.Option("{}", help="JSON string of parameters")
):
    """Create a new prompt template"""
    try:
        parameters = json.loads(params)
    except json.JSONDecodeError:
        console.print("[red]❌ Error: Invalid JSON for params[/red]")
        console.print("→ Fix: Ensure params is a valid JSON string like '{\"model\": \"gpt-4\"}'")
        raise typer.Exit(1)

    db = SessionLocal()
    try:
        use_cases = PromptUseCases(db)
        prompt = use_cases.create_prompt(name, template, provider, parameters)
        console.print(f"[green]✔ Prompt '{prompt.name}' created (Version {prompt.version})[/green]")
    finally:
        db.close()

@app.command()
def list(all: bool = typer.Option(False, "--all", help="List all versions of prompts")):
    """List prompt templates"""
    db = SessionLocal()
    try:
        use_cases = PromptUseCases(db)
        prompts = use_cases.list_prompts() if not all else db.query(Prompt).all()
        
        table = Table(title="Prompt Templates")
        table.add_column("ID", style="cyan")
        table.add_column("Name", style="magenta")
        table.add_column("Ver", style="blue")
        table.add_column("Provider", style="green")
        table.add_column("Latest", style="white")
        table.add_column("Created At", style="yellow")

        for p in prompts:
            table.add_row(
                str(p.id), 
                p.name, 
                str(p.version), 
                p.provider, 
                "YES" if p.is_latest else "NO",
                p.created_at.strftime("%Y-%m-%d %H:%M:%S")
            )
        
        console.print(table)
    finally:
        db.close()

@app.command()
def run(
    name: str = typer.Argument(..., help="Name of the prompt to run"),
    input: str = typer.Option("{}", help="JSON string of input data"),
    version: int = typer.Option(None, "--version", "-v", help="Specific version to run")
):
    """Run a prompt and log execution"""
    apply_config()
    try:
        input_data = json.loads(input)
    except json.JSONDecodeError:
        console.print("[red]❌ Error: Invalid JSON for input[/red]")
        console.print("→ Fix: Ensure input is a valid JSON string like '{\"name\": \"Alice\"}'")
        raise typer.Exit(1)

    db = SessionLocal()
    try:
        use_cases = PromptUseCases(db)
        execution = use_cases.run_prompt(name, input_data, version=version)
        
        if execution.status == "success":
            console.print(f"[bold green]✔ Execution {execution.id} successful[/bold green]")
            console.print(f"Result: {execution.output_data['result']}")
        else:
            console.print(f"[red]❌ Execution {execution.id} failed[/red]")
            console.print(f"Error: {execution.error_message}")
            if "API key not found" in str(execution.error_message):
                provider = execution.prompt.provider
                console.print(f"→ Fix: Run `ledger config-set {provider}.api_key=YOUR_KEY`")
    except Exception as e:
        console.print(f"[red]❌ Error: {str(e)}[/red]")
    finally:
        db.close()

@app.command()
def replay(execution_id: int = typer.Argument(..., help="ID of the execution to replay")):
    """Replay an execution and compare results"""
    apply_config()
    db = SessionLocal()
    try:
        use_cases = PromptUseCases(db)
        result = use_cases.replay_execution(execution_id)
        
        console.print(f"[bold blue]Replay Results for Execution {execution_id}[/bold blue]")
        match_color = "green" if result["output_match"] else "red"
        console.print(f"Status Match: {'MATCH' if result['status_match'] else 'MISMATCH'}")
        console.print(f"Output Match: [{match_color}]{'MATCH' if result['output_match'] else 'MISMATCH'}[/{match_color}]")
        
        if not result["output_match"]:
            console.print("\n[bold red]DIFFERENCE DETECTED[/bold red]")
            console.print(f"Original: {result['original_output']}")
            console.print(f"New:      {result['new_output']}")
    except Exception as e:
        console.print(f"[red]❌ Error: {str(e)}[/red]")
    finally:
        db.close()

@app.command()
def explain(execution_id: int = typer.Argument(..., help="ID of the execution to explain")):
    """Show detailed breakdown of an execution"""
    db = SessionLocal()
    try:
        execution = db.query(Execution).filter(Execution.id == execution_id).first()
        if not execution:
            console.print(f"[red]❌ Execution {execution_id} not found[/red]")
            return
            
        prompt = execution.prompt
        
        table = Table(title=f"Execution Breakdown: {execution_id}")
        table.add_column("Field", style="cyan")
        table.add_column("Value", style="white")
        
        table.add_row("Prompt Name", prompt.name)
        table.add_row("Version", str(prompt.version))
        table.add_row("Plugin", prompt.provider)
        table.add_row("Status", execution.status)
        table.add_row("Input", json.dumps(execution.input_data, indent=2))
        table.add_row("Output", json.dumps(execution.output_data, indent=2))
        table.add_row("Latency", f"{execution.latency:.4f}s")
        table.add_row("Hash", execution.hash)
        
        console.print(table)
    finally:
        db.close()

@app.command()
def create_plugin(name: str = typer.Argument(..., help="Name of the plugin to generate")):
    """Generate boilerplate for a new plugin"""
    filename = f"plugins/{name.lower()}.py"
    if os.path.exists(filename):
        console.print(f"[red]❌ Error: {filename} already exists[/red]")
        return
        
    template = f"""from plugins.base import BasePlugin
from typing import Any, Dict

class {name.capitalize()}Plugin(BasePlugin):
    @property
    def name(self) -> str:
        return "{name.lower()}"

    @property
    def version(self) -> str:
        return "1.0.0"

    def execute(self, template: str, input_data: Dict[str, Any], parameters: Dict[str, Any]) -> str:
        # Implement your logic here
        return f"[{{self.name.upper()}}] Processed {{template}}"
"""
    with open(filename, "w") as f:
        f.write(template)
        
    console.print(f"[green]✔ Plugin boilerplate created at {filename}[/green]")
    console.print(f"→ Note: Restart Ledger to auto-discover the new plugin.")

@app.command()
def share(execution_id: int = typer.Argument(..., help="ID of the execution to share")):
    """Generate shareable snippets of an execution"""
    db = SessionLocal()
    try:
        execution = db.query(Execution).filter(Execution.id == execution_id).first()
        if not execution:
            console.print(f"[red]❌ Execution {execution_id} not found[/red]")
            return
            
        prompt = execution.prompt
        
        console.print("[bold blue]✔ Shareable Snippet Generated[/bold blue]")
        
        md_snippet = f"""
### ⚖️ Ledger Execution #{execution_id}
- **Prompt**: `{prompt.name}` (v{prompt.version})
- **Status**: `{execution.status}`
- **Input**: `{json.dumps(execution.input_data)}`
- **Output**: 
> {execution.output_data.get('result') if execution.output_data else 'N/A'}
        """
        console.print("\n[dim]Markdown Snippet:[/dim]")
        console.print(md_snippet)
        
        console.print("\n[dim]JSON Snippet:[/dim]")
        console.print(json.dumps({
            "id": execution.id,
            "prompt": prompt.name,
            "version": prompt.version,
            "input": execution.input_data,
            "output": execution.output_data,
            "hash": execution.hash
        }, indent=2))
        
    finally:
        db.close()

@app.command()
def export(execution_id: int = typer.Argument(..., help="ID of the execution to export")):
    """Export an execution to a markdown file"""
    db = SessionLocal()
    try:
        execution = db.query(Execution).filter(Execution.id == execution_id).first()
        if not execution:
            console.print(f"[red]❌ Execution {execution_id} not found[/red]")
            return
            
        filename = f"execution_{execution_id}.md"
        content = f"""# Ledger Execution Log: {execution_id}

## Metadata
- **Prompt Name**: {execution.prompt.name}
- **Version**: {execution.prompt.version}
- **Provider**: {execution.prompt.provider}
- **Timestamp**: {execution.created_at}
- **Latency**: {execution.latency:.4f}s
- **Hash**: `{execution.hash}`

## Input
```json
{json.dumps(execution.input_data, indent=2)}
```

## Output
```text
{execution.output_data.get('result') if execution.output_data else 'N/A'}
```

---
*Generated by Ledger ⚖️*
"""
        with open(filename, "w") as f:
            f.write(content)
        console.print(f"[green]✔ Exported to {filename}[/green]")
    finally:
        db.close()

if __name__ == "__main__":
    app()
