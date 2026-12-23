"""Send one signed transaction (raw bytes in a file) through the free Yitzz relay."""
import os
import sys

import grpc

import execution_gateway_pb2 as pb
import execution_gateway_pb2_grpc

if len(sys.argv) != 2:
    sys.exit("Usage: python relay.py signed_transaction.bin")
key = os.environ.get("YITZZ_RELAY_KEY") or sys.exit("Set YITZZ_RELAY_KEY first")
with open(sys.argv[1], "rb") as f:
    signed = f.read()

with grpc.secure_channel("ny.yitzz.com:50051", grpc.ssl_channel_credentials()) as channel:
    stub = execution_gateway_pb2_grpc.ExecutionGatewayStub(channel)
    try:
        r = stub.SubmitBundle(pb.BundleRequest(api_key=key, signed_transactions=[signed], target_region="race"), timeout=5)
        print("accepted:", r.accepted, "| bundle:", r.bundle_id, "|", r.status_message)
    except grpc.RpcError as e:
        sys.exit(f"{e.code().name}: {e.details()}")
