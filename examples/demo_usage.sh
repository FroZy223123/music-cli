#!/usr/bin/env bash
set -e
python main.py --mode stats
python main.py --genre rock --max-seconds 360 --output data/rock.json
python main.py --mode analyze --bpm 100 150
python -m unittest discover -s tests -v
