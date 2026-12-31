#!/usr/bin/env bash
# Independent fresh Ubuntu runner build prerequisites. Does not touch a Python prefix.
set -euo pipefail
test "$#" -eq 1
dependency_output="$1"
case "$dependency_output" in
  /*) ;;
  *) printf '%s\n' 'dependency output must be absolute' >&2; exit 2 ;;
esac
test ! -e "$dependency_output"
test ! -L "$dependency_output"
umask 077
mkdir --mode=700 -- "$dependency_output"
/usr/bin/sudo -n /usr/bin/apt-get update \
  >"$dependency_output/update.stdout" 2>"$dependency_output/update.stderr"
/usr/bin/sudo -n /usr/bin/env DEBIAN_FRONTEND=noninteractive \
  /usr/bin/apt-get --yes --no-install-recommends install libbz2-dev liblzma-dev \
  >"$dependency_output/install.stdout" 2>"$dependency_output/install.stderr"
/usr/bin/dpkg-query -W '-f=${Package}\t${Architecture}\t${Version}\t${db:Status-Status}\n' \
  libbz2-dev liblzma-dev >"$dependency_output/actual-packages.tsv"
printf '%s\n' 'PASS_CPYTHON_TWO_BUILD_DEPENDENCIES_INSTALLED'
