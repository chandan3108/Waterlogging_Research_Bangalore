#!/bin/sh
set -eu
cd "$(dirname "$0")"
for job in fetch_inputs study audit contingency check stability benchmark external check_revision underpasses check_underpasses figures visual
do
    echo "Running $job"
    python3 "src/$job.py"
done
