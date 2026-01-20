"""Small helper around Liquibase (CLI or pyliquibase)."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import click
from decouple import config as env_config


def _load_pyliquibase():
    """Lazy import to avoid hard failure when Java/pyjnius is absent."""
    try:
        from pyliquibase import Pyliquibase
        return Pyliquibase, None
    except Exception as exc:  # pragma: no cover - best effort reporting
        return None, exc


@click.command()
@click.option("--action", type=click.Choice(["update", "status"]), default="update")
@click.option(
    "--changelog",
    default="database/changelogs/changelog-master.xml",
    help="Chemin du changelog Liquibase.",
)
def run(action: str, changelog: str) -> None:
    """Execute Liquibase using environment variables."""

    change_log_path = Path(changelog).resolve()
    if not change_log_path.exists():
        raise click.ClickException(f"Changelog introuvable: {change_log_path}")
    search_path = change_log_path.parent.as_posix()

    jdbc_url = env_config(
        "LIQUIBASE_URL",
        default=env_config(
            "LIQUIBASE_JDBC_URL",
            default="jdbc:postgresql://127.0.0.1:5433/poc_db",
        ),
    )
    username = env_config("LIQUIBASE_USERNAME", default="poc_user")
    password = env_config("LIQUIBASE_PASSWORD", default="poc_password")
    raw_classpath = env_config(
        "LIQUIBASE_CLASSPATH",
        default="drivers/postgresql.jar",
    )
    classpath_path = Path(raw_classpath)
    if classpath_path.exists():
        if classpath_path.suffix == ".jar":
            jdbc_drivers_dir = classpath_path.parent.as_posix()
            classpath_arg = classpath_path.as_posix()
        else:
            jdbc_drivers_dir = classpath_path.as_posix()
            classpath_arg = classpath_path.as_posix()
    else:
        jdbc_drivers_dir = None
        classpath_arg = None

    Pyliquibase, py_exc = _load_pyliquibase()

    liquibase_home = env_config("LIQUIBASE_HOME", default=None)

    if Pyliquibase is not None:
        kwargs = {
            "jdbcDriversDir": jdbc_drivers_dir,
            "additionalClasspath": None,
        }
        if liquibase_home:
            kwargs["liquibaseDir"] = liquibase_home

        liquibase = Pyliquibase(**kwargs)
        liquibase.addarg("--url", jdbc_url)
        liquibase.addarg("--username", username)
        liquibase.addarg("--password", password)
        liquibase.addarg("--searchPath", search_path)
        liquibase.addarg("--changeLogFile", change_log_path.name)
        if classpath_arg:
            liquibase.addarg("--classpath", classpath_arg)
        liquibase.addarg("--log-level", "info")

        getattr(liquibase, action)()
        click.echo(f"Liquibase {action} exécuté via pyliquibase (classpath={classpath_arg}).")
        return

    liquibase_bin = env_config("LIQUIBASE_CLI", default="liquibase")
    if shutil.which(liquibase_bin) is None:
        detail = f"Import pyliquibase impossible: {py_exc}" if py_exc else "pyliquibase non installé"
        raise click.ClickException(
            "Binaire Liquibase introuvable. "
            "Installez le CLI (et ajoutez-le au PATH ou LIQUIBASE_CLI), "
            "ou installez/configurez pyliquibase (Java/JNI requis). "
            f"Détail: {detail}"
        )

    cmd = [
        liquibase_bin,
        f"--url={jdbc_url}",
        f"--username={username}",
        f"--password={password}",
        f"--searchPath={search_path}",
        f"--changeLogFile={change_log_path.name}",
    ]
    if classpath_arg:
        cmd.append(f"--classpath={classpath_arg}")
    cmd.append(action)
    subprocess.run(cmd, check=True)
    click.echo(f"Liquibase {action} exécuté via le CLI ({liquibase_bin}).")


if __name__ == "__main__":
    run()
