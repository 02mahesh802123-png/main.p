import os
import time
import subprocess
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, BarColumn, TextColumn
from rich.table import Table
from rich.text import Text

console = Console()

def clear_screen():
    os.system('clear')

def show_banner():
    banner_text = """
    ▓█████▄  ▓█████  ██▒   █▓  ██░ ██  █▒▒▒█  ███▄    █ ▄▄▄█████▓ ▓█████  ██▀███  
    ▒██▀ ██▌ ▓█   ▀ ▓██░   █▒ ▓██░ ██▒▒██▒▒█▒ ██ ▀█   █ ▓  ██▒ ▓▒ ▓█   ▀ ▓██ ▒ ██▒
    ░██   █▌ ▒███    ▓██  █▒░ ▒██▀▀██░▒██ ▒█░ ██  ▀█  █ ▒ ▓██░ ▒░ ▒███   ▓██ ░▄█ ▒
    ░▓█▄   ▌ ▒▓█  ▄   ▒██ █░░ ░▓█ ░██ ░██ ░█░ ██   █  █ ░ ▓██▓ ░  ▒▓█  ▄ ▒██▀▀█▄  
    ░▒████▓  ░▒████▒   ▒▀█░   ░▓█▒░██▓░ ████▒ ██▒   ███   ▒██▒ ░  ░▒████▒░██▓ ▒██▒
    ▒▒▓  ▒  ░░ ▒░ ░   ░ ▐░    ▒ ░░▒▒ ░ ▒▒▒▒▒ ░ ▒░   ▒ ▒   ▒ ░░    ░░ ▒░ ░░ ▒▓ ░▒▓░
    """
    console.print(Panel(Text(banner_text, style="bold red"), title="[ V1.0 ]", subtitle="[ ADVANCED OSINT TARGETING TOOL ]", border_style="cyan"))

def run_progress():
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(bar_width=40, style="red", complete_style="green"),
        TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
    ) as progress:
        t1 = progress.add_task("[cyan]Connecting to target database...", total=100)
        t2 = progress.add_task("[yellow]Bypassing firewalls...", total=100)
        t3 = progress.add_task("[magenta]Extracting EXIF Metadata...", total=100)

        while not progress.finished:
            time.sleep(0.02)
            progress.update(t1, advance=2)
            if progress.tasks[0].completed > 50:
                progress.update(t2, advance=3)
            if progress.tasks[1].completed > 70:
                progress.update(t3, advance=4)

def get_exif_data(photo_path):
    try:
        result = subprocess.run(['exiftool', photo_path], capture_output=True, text=True, check=True)
        lines = result.stdout.split('\n')
        
        table = Table(title="🎯 EXTRACTED METADATA TARGET DETAILS 🎯", style="cyan", box=None)
        table.add_column("Parameter", style="bold yellow", width=30)
        table.add_column("Value", style="bold white")

        gps_pos = ""
        for line in lines:
            if ":" in line:
                key, val = line.split(":", 1)
                key = key.strip()
                val = val.strip()
                
                if any(x in key for x in ["File Name", "File Size", "Camera Model", "Software", "Date/Time Original", "Create Date", "Image Size"]):
                    table.add_row(key, val)
                if "GPS Position" in key:
                    gps_pos = val
                    table.add_row("[bold red]GPS Position[/bold red]", f"[bold red]{val}[/bold red]")
                    
        return table, gps_pos
    except Exception as e:
        return None, str(e)

def main():
    clear_screen()
    show_banner()
    
    console.print("\n[bold green][+] Enter the path of the photo below to scan:[/bold green]")
    photo_path = console.input("[bold cyan]DevHunter@Kali:~# [/bold cyan]").strip()
    
    photo_path = photo_path.replace("'", "").replace('"', "")

    if not os.path.exists(photo_path):
        console.print(Panel(f"[bold red]ERROR: File not found at '{photo_path}'[/bold red]", border_style="red"))
        return

    console.print("\n")
    run_progress()
    clear_screen()
    show_banner()
    
    table, gps_pos = get_exif_data(photo_path)
    
    if table:
        console.print(Panel(table, border_style="green", title="[ EXIFTOOL ENGINE ]"))
        
        if gps_pos:
            console.print("\n[bold blink green][!!!] GPS COORDINATES DETECTED! TRACING LOCATION... [!!!][/bold blink green]\n")
            time.sleep(1.5)
            clean_gps = gps_pos.replace("deg", "").replace("'", "").replace('"', "").replace("N", "").replace("E", "").replace("S", "").replace("W", "")
            parts = clean_gps.split(",")
            if len(parts) == 2:
                maps_url = f"http://maps.google.com/?q={parts[0].strip()},{parts[1].strip()}"
                console.print(Panel(f"[bold yellow]Google Maps Link:[/bold yellow] [link={maps_url}]{maps_url}[/link]\n\n[bold cyan][*] Opening browser automatically...[/bold cyan]", border_style="magenta", title="[ GPS TRACKER ]"))
                os.system(f"xdg-open '{maps_url}' > /dev/null 2>&1")
        else:
            console.print(Panel("[bold red][-] NO GPS DATA FOUND IN THIS IMAGE FILE[/bold red]", border_style="red", title="[ GPS TRACKER ]"))
    else:
        console.print(f"[bold red]Failed to read metadata: {gps_pos}[/bold red]")

if __name__ == "__main__":
    main()