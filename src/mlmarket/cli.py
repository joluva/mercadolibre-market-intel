import logging

import typer
from apscheduler.schedulers.blocking import BlockingScheduler

from .collector import collect
from .config import settings

app = typer.Typer(help="Inteligencia de mercado en MercadoLibre")
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")


@app.command()
def run() -> None:
    """Una recolección ahora."""
    n = collect()
    typer.echo(f"Listo: {n} ítems registrados.")


@app.command()
def schedule() -> None:
    """Recolección diaria automática (para correr en Docker)."""
    sched = BlockingScheduler(timezone="America/Argentina/Buenos_Aires")
    sched.add_job(collect, "cron", hour=settings.collect_cron_hour, minute=0)
    typer.echo(f"Programado: todos los días a las {settings.collect_cron_hour}:00 (ART)")
    sched.start()


if __name__ == "__main__":
    app()
