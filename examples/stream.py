"""Print live Solana slots (or transactions) from Yitzz Stream."""
import argparse
import os
import sys
import time

import base58
import grpc

import geyser_pb2 as pb
import geyser_pb2_grpc

ENDPOINT = os.environ.get("YITZZ_ENDPOINT", "fra.yitzz.com:443")
STOP = (grpc.StatusCode.UNAUTHENTICATED, grpc.StatusCode.RESOURCE_EXHAUSTED)


def request(transactions):
    r = pb.SubscribeRequest(commitment=pb.CommitmentLevel.PROCESSED)
    if transactions:
        r.transactions["all"].vote = False
        r.transactions["all"].failed = False
    else:
        r.slots["all"].filter_by_commitment = True
    return r


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--transactions", action="store_true", help="print transaction signatures instead of slots")
    args = p.parse_args()
    key = os.environ.get("YITZZ_STREAM_KEY") or sys.exit("Set YITZZ_STREAM_KEY first")
    options = [("grpc.max_receive_message_length", 64 * 1024 * 1024)]
    wait = 1
    while True:
        with grpc.secure_channel(ENDPOINT, grpc.ssl_channel_credentials(), options=options) as channel:
            stub = geyser_pb2_grpc.GeyserStub(channel)
            try:
                for update in stub.Subscribe(iter([request(args.transactions)]), metadata=[("x-token", key)]):
                    wait = 1
                    kind = update.WhichOneof("update_oneof")
                    if kind == "slot":
                        print("slot", update.slot.slot, flush=True)
                    elif kind == "transaction":
                        print(update.transaction.slot, base58.b58encode(update.transaction.transaction.signature).decode(), flush=True)
                print("Stream ended", file=sys.stderr)
            except grpc.RpcError as e:
                print(f"{e.code().name}: {e.details()}", file=sys.stderr)
                if e.code() in STOP:
                    sys.exit(1)
        time.sleep(wait)
        wait = min(wait * 2, 30)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
