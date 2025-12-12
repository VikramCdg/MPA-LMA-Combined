from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

dirs = [
    "src/app",
    "src/app/models",
    "src/app/schemas",
    "src/app/routers",
    "src/app/services",
    "src/app/interfaces",
    "src/app/templates",
    "static/css",
    "static/js",
    "configs/flows",
    "data",
    "tests",
]

init_dirs = [
    "src/app",
    "src/app/models",
    "src/app/schemas",
    "src/app/routers",
    "src/app/services",
    "src/app/interfaces",
    "tests",
]

for d in dirs:
    (BASE_DIR / d).mkdir(parents=True, exist_ok=True)

for d in init_dirs:
    init_file = BASE_DIR / d / "__init__.py"
    init_file.touch(exist_ok=True)

# Placeholder files
(BASE_DIR / "src/app/templates/base.html").touch(exist_ok=True)
(BASE_DIR / "static/css/styles.css").touch(exist_ok=True)
(BASE_DIR / ".env.example").touch(exist_ok=True)
(BASE_DIR / "requirements.txt").touch(exist_ok=True)
(BASE_DIR / "run.py").touch(exist_ok=True)
(BASE_DIR / "docker-compose.yml").touch(exist_ok=True)
(BASE_DIR / "Dockerfile").touch(exist_ok=True)
(BASE_DIR / "README.md").touch(exist_ok=True)

print("Scaffold created.")
