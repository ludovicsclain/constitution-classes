#!/usr/bin/env bash
set -euo pipefail

python3 scripts/00_convertir_choix_options.py
python3 scripts/01_import_pronote.py
python3 scripts/02_calcul_moyennes.py
python3 scripts/03_prepare_vivier.py
python3 scripts/03a_normaliser_options.py
python3 scripts/03a2_combinaisons_options.py
python3 scripts/03b_precontrole.py
python3 scripts/04_repartition.py
python3 scripts/04b_tracer_ajustements.py
python3 scripts/05_controles.py
python3 scripts/06_export.py
