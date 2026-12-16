"""Build a local Minecraft Java 26.3 resource pack for Mali GLSL S0015."""
import argparse
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

INCLUDE = "assets/minecraft/shaders/include/oit_add_transmittance.glsl"


def unroll(source: str) -> str:
    start = "    for (int attachmentIndex = 0;"
    end = "    #ifdef RENDERPEARL_EXPLICIT_DEPTH_INVARIANCE"
    output = "coeff[attachmentIndex][i] = coefficients[attachmentIndex * 4 + i];"
    if source.count(start) != 1 or source.count(end) != 1:
        raise ValueError("Unexpected shader layout")
    a, b = source.index(start), source.index(end)
    if output not in source[a:b] or "out vec4 coeff[OIT_COEFF_ATTACHMENT_COUNT]" not in source:
        raise ValueError("Unexpected coefficient assignment")

    # Use constant indices for every fragment output. The shader defines
    # how many of these attachments are compiled into a particular pass.
    lines = []
    for i in range(8):
        values = ", ".join(f"coefficients[{4 * i + j}]" for j in range(4))
        lines.extend([
            f"#if OIT_COEFF_ATTACHMENT_COUNT > {i}",
            f"    coeff[{i}] = vec4({values});",
            "#endif",
        ])
    return source[:a] + "\n".join(lines) + "\n" + source[b:]


def build(client: Path, destination: Path) -> None:
    with ZipFile(client) as jar:
        version = json.loads(jar.read("version.json"))
        pack = version["pack_version"]
        if version["id"] != "26.3" or (pack["resource_major"], pack["resource_minor"]) != (97, 1):
            raise ValueError("Expected a vanilla 26.3 client JAR with resource format 97.1")
        shader = unroll(jar.read(INCLUDE).decode("utf-8"))
    metadata = {"pack": {
        "description": "PocketOS | Mali OIT constant output indices (26.3)",
        "min_format": [97, 1],
        "max_format": [97, 1],
    }}
    with ZipFile(destination, "x", compression=ZIP_DEFLATED) as out:
        out.writestr("pack.mcmeta", json.dumps(metadata))
        out.writestr(INCLUDE, shader)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("client", type=Path, help="Path to your own 26.3.jar")
    cli.add_argument("--output", type=Path, default=Path("PocketOIT.zip"))
    args = cli.parse_args()
    build(args.client, args.output)
    print(args.output)
