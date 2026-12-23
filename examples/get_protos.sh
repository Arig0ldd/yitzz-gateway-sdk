#!/bin/sh
# Downloads the official Yellowstone definitions and builds the Python client files.
set -e
cd "$(dirname "$0")"
BASE="https://raw.githubusercontent.com/rpcpool/yellowstone-grpc/v18.0.2%2Bsolana.4.5.0/yellowstone-grpc-proto/proto"
curl -fsSL -O "$BASE/geyser.proto" -O "$BASE/solana-storage.proto"
cp ../proto/execution_gateway.proto .
python3 -m grpc_tools.protoc -I. --python_out=. --grpc_python_out=. geyser.proto solana-storage.proto execution_gateway.proto
