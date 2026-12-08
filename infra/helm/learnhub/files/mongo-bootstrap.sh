#!/bin/sh
set -eu

data_dir=/data/db/mongo
mkdir -p "$data_dir"
marker="$data_dir/.learnhub-initialized"
if [ -f "$marker" ]; then
    exit 0
fi

# The init container owns the volume and binds only to loopback.
mongod --auth --bind_ip 127.0.0.1 --dbpath "$data_dir" \
    --wiredTigerCacheSizeGB "$MONGO_WIREDTIGER_CACHE_GB" &
mongo_pid=$!

stop_mongo() {
    kill -TERM "$mongo_pid" 2>/dev/null || true
    wait "$mongo_pid" 2>/dev/null || true
}

trap stop_mongo EXIT
trap 'exit 143' TERM
trap 'exit 130' INT

attempt=0
until mongosh 'mongodb://127.0.0.1:27017/?directConnection=true&serverSelectionTimeoutMS=2000' --quiet --norc --eval 'db.adminCommand({ ping: 1 })' >/dev/null 2>&1; do
    attempt=$((attempt + 1))
    if [ "$attempt" -ge 30 ] || ! kill -0 "$mongo_pid" 2>/dev/null; then
        echo 'MongoDB bootstrap server did not become ready.' >&2
        exit 1
    fi
    sleep 1
done

mongosh 'mongodb://127.0.0.1:27017/?directConnection=true&serverSelectionTimeoutMS=2000' --quiet --norc --file /bootstrap/init.js
kill -TERM "$mongo_pid"
wait "$mongo_pid"
trap - EXIT
touch "$marker"
