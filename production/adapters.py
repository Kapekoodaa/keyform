"""Export authored local HTML or Blender animation to a silent plate."""

import argparse, subprocess
from pathlib import Path
from .render import browser
from .quality import verify
from .contract import need


def plate(source, out, width, height, count, fps):
    need(
        source.is_file() and source.suffix in (".html", ".blend"),
        "Choose a local .html or .blend",
    )
    out.mkdir(parents=True, exist_ok=False)
    if source.suffix == ".html":
        with browser() as page:
            page.set_viewport_size(dict(width=width, height=height))
            from urllib.parse import unquote, urlparse, quote

            root = source.resolve().parent

            def serve(route):
                url = urlparse(route.request.url)
                path = (root / unquote(url.path.lstrip("/"))).resolve()
                if (
                    url.hostname == "project.invalid"
                    and path.is_relative_to(root)
                    and path.is_file()
                ):
                    route.fulfill(path=path)
                else:
                    route.abort()

            page.route("**/*", serve)
            page.goto("https://project.invalid/" + quote(source.name))
            page.evaluate("document.fonts.ready")
            for i in range(count):
                page.evaluate("t=>window.seek(t)", i / fps)
                page.screenshot(path=str(out / f"{i+1:06}.png"))
    else:
        script = f"import bpy; s=bpy.context.scene; s.render.resolution_x={width}; s.render.resolution_y={height}; s.render.resolution_percentage=100; s.render.fps={fps}; s.render.fps_base=1; s.render.image_settings.file_format='PNG'; s.render.filepath={str(out.resolve()/'######')!r}; s.frame_start=1; s.frame_end={count}"
        subprocess.run(
            [
                "blender",
                "-b",
                "--disable-autoexec",
                str(source),
                "--python-exit-code",
                "1",
                "--python-expr",
                script,
                "-a",
            ],
            check=True,
        )
    target = out / "plate.mp4"
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-framerate",
            str(fps),
            "-start_number",
            "1",
            "-i",
            str(out / "%06d.png"),
            "-vf",
            "scale=out_color_matrix=bt709,format=yuv420p",
            "-colorspace",
            "bt709",
            "-c:v",
            "libx264",
            "-crf",
            "14",
            str(target),
        ],
        check=True,
    )
    return verify(target, [width, height], fps, count, False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("out", type=Path)
    for k in ("width", "height", "count", "fps"):
        parser.add_argument("--" + k, type=int, required=True)
    print(plate(**vars(parser.parse_args())))
