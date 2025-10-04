import pathlib
import yaml


def project_root() -> pathlib.Path:
	return pathlib.Path(__file__).resolve().parents[1]


def load_yaml(rel_path: str) -> dict:
	path = project_root() / rel_path
	with open(path, "r", encoding="utf-8") as f:
		return yaml.safe_load(f)


