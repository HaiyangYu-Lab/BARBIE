from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent


def project_path(*parts):
    return str(PROJECT_ROOT.joinpath(*parts))
