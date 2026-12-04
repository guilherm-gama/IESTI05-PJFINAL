"""Ponto de entrada principal do Edge Safety Co-Pilot."""

from utils import load_config


def main() -> None:
    config = load_config("config.yaml")
    print(f"Edge Safety Co-Pilot inicializado (SLM: {config['slm']['base_url']})")


if __name__ == "__main__":
    main()
