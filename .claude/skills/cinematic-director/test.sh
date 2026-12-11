#!/usr/bin/env bash
set -e
cd "$(git rev-parse --show-toplevel)"
python -m studio.make_short content/cinematic/035-octopus-three-hearts.json --seconds 2 && test -f output/035-octopus-three-hearts/qc.json
echo PASS
