"""Reconstrói a distribuição localmente ou via HTTPS. Python 3.11+."""
from pathlib import Path
from urllib.request import urlopen
from tempfile import TemporaryDirectory
from hashlib import sha256
import zipfile

ROOT = Path(__file__).resolve().parent
PARTS = [
    "pacote/Luna-Independente-0.4.zip.001",
    "pacote/Luna-Independente-0.4.zip.002",
    "pacote/Luna-Independente-0.4.zip.003",
    "pacote/Luna-Independente-0.4.zip.004",
    "pacote/Luna-Independente-0.4.zip.005",
    "pacote/Luna-Independente-0.4.zip.006",
    "pacote/Luna-Independente-0.4.zip.007"
]
DIGEST = "4b53ade3532a3a77ead1740ada69ccb2d51c83e1abb27ead8b81dfba5f0acac4"
FILENAME = "Luna-Independente-0.4.zip"

def baixar():
    destino = ROOT / FILENAME
    if destino.exists():
        if destino.stat().st_size == 18305714 and sha256(destino.read_bytes()).hexdigest() == DIGEST:
            return destino
        raise FileExistsError("Já existe outro ZIP com esse nome. Mova-o antes de continuar.")
    with TemporaryDirectory(dir=ROOT) as pasta:
        tmp = Path(pasta) / FILENAME
        with tmp.open("xb") as saida:
            for i, part in enumerate(PARTS):
                print(f"Parte {i+1} de {len(PARTS)}", flush=True)
                local = ROOT / part
                esperado = min(3000000, 18305714 - i * 3000000)
                with (local.open("rb") if local.is_file() else urlopen("https://raw.githubusercontent.com/gabriell211/Luna-downloads/main/" + part,timeout=60)) as stream:
                    dados = stream.read(esperado + 1)
                if len(dados) != esperado:
                    raise ValueError("Parte incompleta. Repita o download.")
                saida.write(dados)
        if sha256(tmp.read_bytes()).hexdigest() != DIGEST:
            raise ValueError("Falha de integridade. Confira os arquivos.")
        with zipfile.ZipFile(tmp) as zipado:
            if zipado.testzip():
                raise ValueError("ZIP corrompido.")
        with destino.open("xb") as novo:
            novo.write(tmp.read_bytes())
    return destino

if __name__ == "__main__":
    print("ZIP verificado em", baixar())
