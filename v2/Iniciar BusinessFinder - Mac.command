#!/bin/bash
cd "$(dirname "$0")" || exit 1

UV="$(command -v uv)"
if [ -z "$UV" ]; then
  UV="$HOME/.local/bin/uv"
  if [ ! -x "$UV" ]; then
    echo "Instalando uv, solo la primera vez / Installing uv, first time only..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
  fi
fi

if [ ! -x "$UV" ]; then
  echo "No se pudo instalar uv / Could not install uv."
  read -r -p "Enter para cerrar / Press Enter to close"
  exit 1
fi

echo "Abriendo BusinessFinder / Starting BusinessFinder..."
echo "La primera vez puede tardar un par de minutos / The first time can take a couple of minutes."
echo "Cierra esta ventana para salir / Close this window to quit."
echo
"$UV" run --frozen app.py || read -r -p "Enter para cerrar / Press Enter to close"
