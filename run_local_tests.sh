#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")"
export PYTHONPATH=backend
python3 -m unittest discover -s backend/tests -v
if command -v kotlinc >/dev/null 2>&1 && command -v java >/dev/null 2>&1; then
  kotlinc android/app/src/main/java/com/cms01/lab/ControlledEngine.kt android/jvm-tests/ControlledEngineSmoke.kt -include-runtime -d /tmp/cms01-engine-smoke.jar
  java -jar /tmp/cms01-engine-smoke.jar
else
  echo "Kotlin CLI and Java not installed; only Python tests were executed"
fi
