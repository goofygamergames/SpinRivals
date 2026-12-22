cd C:/GoofyGamerGames/SpinRivals/SpinRivals
G=UnityCliGeneratedAssets/Generations/rulers/faceless
REF=$(ls UnityCliGeneratedAssets/Generations/*/avatar-tarn-world-08-3d-front-faceless-v2.png UnityCliGeneratedAssets/Generations/avatar-tarn-world-08-3d-front-faceless-v2.png 2>/dev/null | head -1)
for k in "$@"; do
  out=$G/$k-world-faceless-3d.png; cut=$G/$k-world-faceless-3d-cut.png
  for t in 1 2 3; do [ -f $out ] && break
    unity ai generate --model gemini-nano-banana-2-1 --params @UnityCliGeneratedAssets/Prompts/faceless-onbase-3d-render-v1.params.json --ref $G/$k-world-faceless.png --ref "$REF" --out $out --format ndjson --yes --billed-to 3574387090378 > /dev/null 2>&1; done
  [ -f $out ] || { echo "== $k render FAIL"; continue; }
  [ -f $cut ] || unity ai generate --model photoroom-bg-removal --in $out --out $cut --format ndjson --yes --billed-to 3574387090378 > /dev/null 2>&1
  [ -f $cut ] || { echo "== $k cut FAIL"; continue; }
  bash Tools/Rulers/gen_multiview.sh $k
done
