#!/usr/bin/env bash
# Start the authorized Luna runner in its private network namespace.
set +x
set -e
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)"
credential_file='/home/victor/GPT PROJETOS/LOOP-PRIMER/repositorio/.env'

unset OMNIROUTE_API_KEY
set -a
if ! source "$credential_file" >/dev/null 2>&1; then
    echo "OmniRoute: não foi possível carregar o .env operacional." >&2
    exit 1
fi
set +a
if [[ -z "${OMNIROUTE_API_KEY:-}" ]]; then
    echo "OmniRoute: OMNIROUTE_API_KEY indisponível." >&2
    exit 1
fi
echo "OmniRoute: OMNIROUTE_API_KEY disponível." >&2

exec "$root/.venv/bin/python" "$root/scripts/amkl_gateway_isolation.py" -- \
    "$root/.venv/bin/python" "$root/scripts/local_loopback_full_cycle.py" "$@"
