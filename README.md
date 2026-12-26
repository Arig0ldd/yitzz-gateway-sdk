# Yitzz: Solana data streams and a free transaction relay

Code examples for [Yitzz](https://yitzz.com), Solana infrastructure for developers.

| Service | What it does | Address | Status |
| :--- | :--- | :--- | :--- |
| **Stream** | Live accounts, transactions, blocks and slots over Yellowstone-compatible gRPC, from a bare-metal server in Frankfurt | `https://fra.yitzz.com:443` | Live, [try it free for 24 hours](https://yitzz.com/#trial) |
| **Free Relay** | Sends your pre-signed transactions as bundles to 6 Jito block engine regions | `https://ny.yitzz.com:50051` | Live, [get a free key](https://yitzz.com) |

Current plans and prices are always on [yitzz.com](https://yitzz.com).

## Stream

Stream works with standard Yellowstone gRPC clients. Set two things:

- **Endpoint:** `https://fra.yitzz.com:443`
- **`x-token`:** your Yitzz Stream key

The server runs Yellowstone gRPC 18.0.2.

### Python quickstart

```bash
cd examples
pip install -r requirements.txt
./get_protos.sh
YITZZ_STREAM_KEY="your key" python stream.py
```

`stream.py` prints each new slot. Add `--transactions` to print the signature of every successful non-vote transaction.

### Rust

Use the official [`yellowstone-grpc-client`](https://github.com/rpcpool/yellowstone-grpc) with the endpoint and `x-token` above.

### Good to know

- Each plan allows a set number of streams at the same time. One `Subscribe` call is one stream, and it can carry several filters.
- Ask only for what you need. Filters by program or account use far less bandwidth than full blocks.
- Always reconnect when a stream ends, waiting a little longer after each failed try.
- After a short disconnect, set `from_slot` to the last slot you saw and you get what you missed, then live data. We keep the last 300 slots, about a minute. Some updates can repeat, and `stream.py` does this for you.

| gRPC status | Meaning | What to do |
| :--- | :--- | :--- |
| `UNAUTHENTICATED` | The key is missing, wrong, expired or revoked | Check the key, don't keep retrying |
| `RESOURCE_EXHAUSTED` | Your plan's stream limit is reached | Close a stream |
| `UNAVAILABLE` | The stream service is restarting | Wait, then reconnect |
| `OUT_OF_RANGE` | `from_slot` is older than what we keep | Reconnect without `from_slot` |

## Free Relay

You sign transactions on your own machine and send only the signed bytes. Yitzz never asks for a private key. Free keys last 7 days and allow 5 requests per second.

```bash
cd examples
pip install -r requirements.txt
./get_protos.sh
YITZZ_RELAY_KEY="your key" python relay.py signed_transaction.bin
```

- **Tip:** Jito requires a tip of at least 1,000 lamports, paid by a transfer inside your own transactions. `tip_lamports` is only a note for the relay's records and doesn't pay anything.
- **Region:** `race` sends to all regions at once. You can also pick `ny`, `slc`, `amsterdam`, `frankfurt`, `tokyo` or `global`. Any other value uses `global`.
- **Accepted is not landed.** `accepted` means a block engine took the bundle. Check the chain to see whether it landed.
- **Reuse one connection.** Opening a new one for every request is slower.

| gRPC status | Meaning |
| :--- | :--- |
| `UNAUTHENTICATED` | The key is not known |
| `PERMISSION_DENIED` | The key has expired or is inactive |
| `RESOURCE_EXHAUSTED` | Too many requests per second |
| `INVALID_ARGUMENT` | No signed transaction was sent |

If the block engines turn a bundle down, the call still succeeds, with `accepted` set to `false` and the reason in `status_message`.

The API is defined in [`proto/execution_gateway.proto`](proto/execution_gateway.proto).

## Support and legal

- Support: `support@yitzz.com`
- [Terms](https://yitzz.com/terms) · [Privacy](https://yitzz.com/privacy)
- Yitzz is independent, and is not affiliated with or endorsed by the Solana Foundation, Solana Labs, Jito Labs or Triton One.
- The code in this repository is under the [MIT License](LICENSE).
