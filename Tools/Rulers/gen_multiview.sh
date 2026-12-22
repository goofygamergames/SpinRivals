cd C:/GoofyGamerGames/SpinRivals/SpinRivals
G=UnityCliGeneratedAssets/Generations/rulers/faceless
M=UnityCliGeneratedAssets/Generations/rulers/multiview
mkdir -p $M
for k in "$@"; do
  front=$G/$k-world-faceless-3d.png
  [ -f $front ] || { echo "== $k no front"; continue; }
  ok=1
  for v in left right back; do
    out=$M/$k-$v.png; cut=$M/$k-$v-cut.png
    for t in 1 2; do
      [ -f $out ] && break
      unity ai generate --model gemini-nano-banana-2-1 --params @UnityCliGeneratedAssets/Prompts/faceless-onbase-view-$v-v1.params.json --ref "$front" --out $out --format ndjson --yes --billed-to 3574387090378 > /dev/null 2>&1
    done
    [ -f $out ] || { echo "== $k $v FAIL"; ok=0; continue; }
    [ -f $cut ] || unity ai generate --model photoroom-bg-removal --in $out --out $cut --format ndjson --yes --billed-to 3574387090378 > /dev/null 2>&1
    [ -f $cut ] || { echo "== $k $v cut FAIL"; ok=0; }
  done
  [ $ok = 1 ] || continue
  glb=$M/$k-world-multiview.glb
  [ -f $glb ] || unity ai generate --model model3d-tripo3-1-multiview \
    --in $G/$k-world-faceless-3d-cut.png --in-param reference_multiview_front \
    --in $M/$k-left-cut.png --in-param reference_multiview_left \
    --in $M/$k-back-cut.png --in-param reference_multiview_back \
    --in $M/$k-right-cut.png --in-param reference_multiview_right \
    --param face_limit=30000 --out $glb --format ndjson --yes --billed-to 3574387090378 > /dev/null 2>&1
  echo "== $k $( [ -f $glb ] && echo ok || echo glb FAIL)"
done
