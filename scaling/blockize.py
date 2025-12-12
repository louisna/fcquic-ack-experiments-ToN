import json
import argparse


def write_manifest(args):
    res = dict()
    res["size"] = args.size

    stream_id = 31
    remaining = args.size

    blocks = list()
    while remaining > 0:
        n = min(args.block_size, remaining)
        blocks.append([n, stream_id])
        stream_id += 4
        remaining -= n
    
    res["blocks"] = blocks
    with open(args.output, "w+") as fd:
        json.dump(res, fd)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("size", type=int)
    parser.add_argument("block_size", type=(int))
    parser.add_argument("--output", default="manifest.json")

    args = parser.parse_args()

    write_manifest(args)