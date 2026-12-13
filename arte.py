#!/usr/bin/env python3
"""CLI do mc-arte-kit. Só biblioteca padrão. Uso: `python3 arte.py <comando> --help`."""

import argparse
import glob
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from artekit import calibrar as cal  # noqa: E402
from artekit import decompor as dec  # noqa: E402
from artekit.config import ConfigErro, carregar_config, carregar_ficha, carregar_paleta  # noqa: E402
from artekit.grade import compilar_ficha, mcmeta_texto  # noqa: E402
from artekit.png import PngErro, gravar_png, ler_png  # noqa: E402

PADRAO_JAR = "build/moddev/artifacts/*client-extra*.jar"


def _config(args):
    caminho = Path(args.config)
    return carregar_config(caminho) if caminho.exists() else None


def cmd_compilar(args):
    ficha = carregar_ficha(args.ficha)
    cfg = _config(args)
    pasta_paletas = Path(args.paletas) if args.paletas else (cfg.caminho("paletas") if cfg else None)
    if pasta_paletas is None:
        raise ConfigErro(args.config, "(paletas)", "não existe; passe --paletas DIR")
    paleta = carregar_paleta(pasta_paletas / (ficha.familia + ".toml"))
    saida = Path(args.saida) if args.saida else (
        (cfg.caminho("saida") if cfg else Path("build/arte")) / "compilado")
    for s in compilar_ficha(ficha, paleta):
        destino = saida / (s.nome + ".png")
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_bytes(gravar_png(s.imagem))
        if s.mcmeta:
            Path(str(destino) + ".mcmeta").write_text(mcmeta_texto(s.mcmeta), encoding="utf-8")
        print(destino)
    return 0


def cmd_decompor(args):
    img = ler_png(Path(args.png).read_bytes())
    ficha, paleta = dec.decompor(img, args.id, args.perfil, args.saida, args.quadros,
                                 args.frametime, args.familia, args.forcar)
    print(ficha)
    print(paleta)
    return 0


def cmd_calibrar(args):
    jar = args.jar
    if not jar:
        achados = sorted(glob.glob(PADRAO_JAR))
        if not achados:
            raise ConfigErro("(jar)", PADRAO_JAR, "nenhum jar de recursos vanilla; passe --jar")
        jar = achados[-1]
    dados = cal.calibrar(jar)
    cal.escrever(dados, args.saida)
    print(cal.tabela(dados))
    print(f"escrito: {args.saida}")
    return 0


def montar_parser():
    p = argparse.ArgumentParser(prog="arte.py", description="Kit de direção de arte")
    p.add_argument("--config", default="arte/arte.toml", help="arte.toml (padrão: arte/arte.toml)")
    sub = p.add_subparsers(dest="comando", required=True)

    c = sub.add_parser("compilar", help="ficha -> PNG(s) em build/arte/compilado")
    c.add_argument("ficha")
    c.add_argument("--paletas", help="pasta das paletas (padrão: a do arte.toml)")
    c.add_argument("--saida", help="pasta de saída")
    c.set_defaults(func=cmd_compilar)

    d = sub.add_parser("decompor", help="PNG -> ficha + paleta (para ida e volta ou migração)")
    d.add_argument("png")
    d.add_argument("--id", required=True, help="categoria/nome, ex.: item/exemplo")
    d.add_argument("--perfil", required=True)
    d.add_argument("--saida", required=True, help="grava <saida>/fichas e <saida>/paletas")
    d.add_argument("--quadros", type=int, default=1, help="quadros empilhados na vertical")
    d.add_argument("--frametime", type=int, default=1)
    d.add_argument("--familia")
    d.add_argument("--forcar", action="store_true")
    d.set_defaults(func=cmd_decompor)

    k = sub.add_parser("calibrar", help="mede o vanilla e escreve vanilla.json")
    k.add_argument("--jar", help=f"jar de recursos (padrão: {PADRAO_JAR})")
    k.add_argument("--saida", default="arte/vanilla.json")
    k.set_defaults(func=cmd_calibrar)
    return p


def main(argv=None):
    args = montar_parser().parse_args(argv)
    try:
        return args.func(args)
    except (ConfigErro, PngErro, dec.DecomporErro) as e:
        print(f"ERRO | {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
