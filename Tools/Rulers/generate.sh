#!/bin/bash
# One ruler: faceless battle front -> world front -> cut-outs -> Tripo P2 models. Usage: generate.sh <key> <female|male>
k=$1; sex=$2
G=UnityCliGeneratedAssets/Generations/rulers; P=UnityCliGeneratedAssets/Prompts; B="--format ndjson --yes --billed-to 3574387090378"
if [ $sex = female ]; then REF=$G/avatar-elara-battle-08-3d-front-faceless-nose-v5.png; else REF=$G/avatar-base-battle-04-3d-front-nose-v6.png; fi
gen() { # out, then args
  out=$1; shift; [ -s $out ] && return 0
  for try in 1 2; do unity ai generate "$@" --out $out $B > $out.log 2>&1 && [ -s $out ] && return 0; sleep 5; done; echo "FAILED $out"; return 1; }
bf=$G/avatar-$k-battle-08-3d-front-faceless-nose-v1.png; wf=$G/avatar-$k-world-08-3d-front-faceless-v1.png
gen $bf --model gemini-nano-banana-2-1 --params @$P/avatar-$k-battle-08-3d-front-faceless-nose-v1.params.json --ref $REF || exit 1
gen ${bf%.png}-cutout.png --model photoroom-bg-removal --in $bf || exit 1
gen $wf --model gemini-nano-banana-2-1 --params @$P/avatar-$k-world-08-3d-front-faceless-v1.params.json --ref $bf --ref $G/avatar-tarn-world-08-3d-front-faceless-v2.png || exit 1
gen ${wf%.png}-cutout.png --model photoroom-bg-removal --in $wf || exit 1
[ "$3" = models ] || { echo "IMAGES $k"; exit 0; }
gen $G/avatar-$k-battle-10-model-v1.glb --model model3d-tripo-p2 --in ${bf%.png}-cutout.png --in-param reference_image &
gen $G/avatar-$k-world-10-model-v1.glb --model model3d-tripo-p2 --in ${wf%.png}-cutout.png --in-param reference_image &
wait; echo "DONE $k"
