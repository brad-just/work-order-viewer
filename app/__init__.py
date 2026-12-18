from pathlib import Path

import click
from flask import Flask

from .config import Config
from .extensions import db


def create_app(config=Config) -> Flask:
    app = Flask(__name__)
    app.config.from_object(config)
    app.config["PDF_DIR"] = Path(app.config["PDF_DIR"])

    _ensure_sqlite_dir(app.config["SQLALCHEMY_DATABASE_URI"])
    db.init_app(app)

    from . import models  # noqa: F401  (register tables)
    from .routes import bp
    app.register_blueprint(bp)

    with app.app_context():
        db.create_all()

    _register_cli(app)
    return app


def _ensure_sqlite_dir(uri: str) -> None:
    """Create the parent folder of a file-based SQLite database (e.g. ./instance)."""
    from sqlalchemy.engine import make_url

    url = make_url(uri)
    if url.get_backend_name() == "sqlite" and url.database and url.database != ":memory:":
        Path(url.database).parent.mkdir(parents=True, exist_ok=True)


def _register_cli(app: Flask) -> None:
    from .seed import seed
    from .services.importer import import_file

    @app.cli.command("seed")
    @click.option("--count", default=60, show_default=True)
    @click.option("--reset", is_flag=True, help="Delete existing orders first.")
    def seed_cmd(count, reset):
        """Fill the database with fictional sample work orders."""
        click.echo(f"Seeded {seed(count=count, reset=reset)} orders.")

    @app.cli.command("import-csv")
    @click.argument("path", type=click.Path(exists=True))
    @click.option("--delimiter", default=",", show_default=True)
    def import_cmd(path, delimiter):
        """Import work orders from a delimited text file."""
        click.echo(f"Imported {import_file(path, delimiter)} orders.")
