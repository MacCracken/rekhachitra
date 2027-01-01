#!/usr/bin/env bash
# gates.sh — every check of rekhachitra: format, lint, vet, the bundle, the builds, and the suites on x86_64 and aarch64. A check
# whose program is missing on this machine is SKIPped by name.
set -u
cd "$(dirname "$0")/.." || exit 2
OUT=build/gates
rm -rf "$OUT"
mkdir -p "$OUT"
FAILED=0
fail() { echo "FAILED: $1"; FAILED=1; }
SUITES="rekhachitra"

[ -n "${CYRIUS_LOCAL:-}" ] || cyrius deps --verify > "$OUT/deps.log" 2>&1 || fail "deps --verify"
cyrius fmt --check src/*.cyr programs/*.cyr tests/*.tcyr > "$OUT/fmt.log" 2>&1 || fail "fmt: $(tail -3 "$OUT/fmt.log")"
cyrius lint src/*.cyr programs/*.cyr tests/*.tcyr > "$OUT/lint.log" 2>&1
grep -q "warn line" "$OUT/lint.log" && fail "lint: $(grep -c 'warn line' "$OUT/lint.log") warnings"
cyrius vet programs/smoke.cyr > "$OUT/vet.log" 2>&1 || fail "vet"
[ -n "${CYRIUS_LOCAL:-}" ] || cyrius distlib --check > "$OUT/dist.log" 2>&1 || fail "dist/rekhachitra.cyr is not of these sources: cyrius distlib"

# One after another: they share lib/ and build/.
build() { # build <source> <output> [flag]
    rm -f "$2"
    cyrius build ${3:-} "$1" "$2" > "$OUT/build.log" 2>&1 || fail "build $2"
    grep -E "^(warning|error)" "$OUT/build.log" && fail "warnings in $2"
}
build programs/smoke.cyr build/smoke
build programs/smoke.cyr build/smoke-agnos --agnos
for s in $SUITES; do
    build "tests/$s.tcyr" "build/t-$s"
    build "tests/$s.tcyr" "build/ta-$s" --aarch64
done
build/smoke > /dev/null || fail "smoke"

run() { # run <prefix> <name> <suite> [runner]
    timeout 100 ${4:-} "build/$1-$3" > "$OUT/$1-$3.log" 2>&1
    echo $? > "$OUT/$1-$3.rc"
}
for s in $SUITES; do run t x86_64 "$s" & done
ARM=""
if command -v qemu-aarch64 > /dev/null; then ARM=ta; for s in $SUITES; do run ta aarch64 "$s" qemu-aarch64 & done; else echo "SKIP: aarch64 (no qemu-aarch64)"; fi
wait
for p in t $ARM; do
    for s in $SUITES; do
        name=x86_64
        [ $p = ta ] && name=aarch64
        echo "$name $s: $(grep passed "$OUT/$p-$s.log")"
        [ "$(cat "$OUT/$p-$s.rc")" = 0 ] || { fail "$name $s"; grep FAIL "$OUT/$p-$s.log" | head -5; }
    done
done
[ $FAILED = 0 ] && echo "all gates passed"
exit $FAILED
