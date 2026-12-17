#!/usr/bin/env bash

template="config.json-template"
genCfg="../../../data/boom/${template%-template}"
tmpGenCfg="$genCfg.tmp"
idx=0

[[ -f "$genCfg" ]] && {
  echo "Boom config already exists, exiting..."
  exit 0
}

mkdir -p "${genCfg%/*}"

echo "{" > "$tmpGenCfg"
while IFS= read cfgItem; do
  if (( idx > 0 )); then
    echo "," >> "$tmpGenCfg"
  fi
  path="$(jq -r '.path[]' <<<"$cfgItem")"
  value="$(jq -r '.value' <<<"$cfgItem")"
  if [[ "$value" =~ "$" ]]; then
    value="$(eval echo "$value")"
  fi
  echo -n "  \"$path\": \"$value\"" >> "$tmpGenCfg"
  ((idx++))
done < <(jq -c 'paths(scalars) as $p | {path:$p, value:getpath($p)}' release/$template)
echo -e "\n}" >> "$tmpGenCfg"

echo "Loaded static config for boom"
cat $tmpGenCfg
mv $tmpGenCfg $genCfg || exit 1

