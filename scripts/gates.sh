#!/usr/bin/env bash
# gates.sh — every check of rekhachitra that needs no browser: format, lint, vet, the bundle, the builds, the suites on x86_64 and
# aarch64, that both draw the same pixels, and a few thousand files that nobody wrote. About three minutes. A check whose program is
# missing on this machine is SKIPped by name.
#
#   scripts/against-chromium.py     real files against Chromium and librsvg
#   scripts/make-pictures.py        the numbers in tests/pictures.tcyr, from Chromium
#   cyrius bench                    what an icon costs
set -u
cd "$(dirname "$0")/.." || exit 2
OUT=build/gates
rm -rf "$OUT"
mkdir -p "$OUT"
FAILED=0
fail() { echo "FAILED: $1"; FAILED=1; }
SUITES="rekhachitra numbers paths files pictures draw memory limits icons"

[ -n "${CYRIUS_LOCAL:-}" ] || cyrius deps --verify > "$OUT/deps.log" 2>&1 || fail "deps --verify"
cyrius fmt --check src/*.cyr icons/*.cyr programs/*.cyr tests/*.[tfb]cyr tests/help.cyr > "$OUT/fmt.log" 2>&1 || fail "fmt: $(tail -3 "$OUT/fmt.log")"
cyrius lint src/*.cyr icons/*.cyr programs/*.cyr tests/*.[tfb]cyr tests/help.cyr > "$OUT/lint.log" 2>&1
grep -q "warn line" "$OUT/lint.log" && fail "lint: $(grep -c 'warn line' "$OUT/lint.log") warnings"
python3 -I icons/make.py --check || fail "icons/icons.cyr"
cyrius vet programs/smoke.cyr > "$OUT/vet.log" 2>&1 || fail "vet"
[ -n "${CYRIUS_LOCAL:-}" ] || cyrius distlib --check > "$OUT/dist.log" 2>&1 || fail "dist/ is not of these sources: cyrius distlib --all"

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
# The same program with the bundle, as a consumer has it.
sed 's|src/lib.cyr|dist/rekhachitra.cyr|' programs/smoke.cyr > "$OUT/consumer.cyr"
build "$OUT/consumer.cyr" build/consumer
build/consumer > /dev/null || fail "the bundle in a program of its own"
build programs/rkc.cyr build/rkc
build tests/rekhachitra.fcyr build/fuzz --bounds
build tests/rekhachitra.bcyr build/bench

run() { # run <suite's program> [runner]: four at a time
    timeout 300 ${2:-} "build/$1" > "$OUT/$1.log" 2>&1
    echo $? > "$OUT/$1.rc"
}
export -f run
export OUT
(
    ulimit -S -v 8000000
    printf '%s\n' $SUITES | xargs -P 4 -I{} bash -c 'run t-{}'
    timeout 200 build/fuzz 4000 7 > "$OUT/fuzz.log" 2>&1
    echo $? > "$OUT/fuzz.rc"
)
ARM=""
if command -v qemu-aarch64 > /dev/null; then
    ARM=ta
    printf '%s\n' $SUITES | xargs -P 4 -I{} bash -c 'run ta-{} qemu-aarch64'
else
    echo "SKIP: aarch64 (no qemu-aarch64)"
fi
for p in t $ARM; do
    for s in $SUITES; do
        name=x86_64
        [ $p = ta ] && name=aarch64
        echo "$name $s: $(grep passed "$OUT/$p-$s.log")"
        [ "$(cat "$OUT/$p-$s.rc")" = 0 ] || { fail "$name $s"; grep FAIL "$OUT/$p-$s.log" | head -5; }
    done
done
[ "$(cat "$OUT/fuzz.rc")" = 0 ] || fail "fuzz: $(tail -3 "$OUT/fuzz.log" | tr '\n' ' ')"
if [ -n "$ARM" ]; then
    [ "$(grep -A1 "sum of all" "$OUT/t-pictures.log")" = "$(grep -A1 "sum of all" "$OUT/ta-pictures.log")" ] || fail "other pixels on aarch64"
fi
[ $FAILED = 0 ] && echo "fuzz: 4000 files" && echo "all gates passed"
exit $FAILED
