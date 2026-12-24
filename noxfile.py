"""Alternative à tox : l'automatisation s'écrit en Python."""
import nox

nox.options.sessions = ["tests"]


@nox.session(python=["3.10", "3.11", "3.12", "3.13"])
def tests(session):
    session.install(".[dev]")
    session.run("pytest", "--cov=bibliotheque", "--cov-branch", "--cov-fail-under=80")
