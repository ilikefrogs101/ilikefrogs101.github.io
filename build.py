import shutil
import yaml
import minify_html
import rcssmin
import rjsmin
from pathlib import Path
from jinja2 import Environment, FileSystemLoader

SRC = Path("src")
OUTPUT = Path("docs")

env = Environment(loader=FileSystemLoader(SRC / "pages"))

def clear_output():
    if OUTPUT.exists():
        shutil.rmtree(OUTPUT)

    OUTPUT.mkdir()

def copy_static():
    source = SRC / "static"
    destination = OUTPUT / "static"

    for path in source.rglob("*"):
        if path.is_dir():
            continue

        relative = path.relative_to(source)
        output = destination / relative
        output.parent.mkdir(parents=True, exist_ok=True)

        if path.suffix == ".css":
            output.write_text(rcssmin.cssmin(path.read_text()))
        elif path.suffix == ".js":
            output.write_text(rjsmin.jsmin(path.read_text()))
        else:
            shutil.copy2(path, output)

def generate_page(template, output, current_path="/", **context):
    output.parent.mkdir(parents=True, exist_ok=True)

    html = env.get_template(template).render(
        current_path=current_path,
        **context,
    )

    output.write_text(
        minify_html.minify(
            html,
            minify_css=True,
            minify_js=True,
        )
    )

def generate_data_page(name):
    data = yaml.safe_load(
        (SRC / "data" / f"{name}.yaml").read_text()
    )

    generate_page(
        "entries.html",
        OUTPUT / "pages" / f"{name}.html",
        current_path=f"/pages/{name}.html",
        title=name.title(),
        items=data,
    )

def main():
    clear_output()

    (OUTPUT / ".nojekyll").touch()

    copy_static()

    generate_page(
        "index.html",
        OUTPUT / "index.html",
        current_path="/",
    )

    generate_page(
        "404.html",
        OUTPUT / "404.html",
        current_path="/404.html",
    )

    for name in ("projects", "experiments", "friends"):
        generate_data_page(name)

if __name__ == "__main__":
    main()
