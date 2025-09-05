import argparse
import os
import sys

# Check that all the files have the correct size.
def check_size(args):
    error = False
    for i in range(args.nb):
        if args.norm == 1:
            filename = f"/tmp/node{i + 1}/data.data"
        else:
            filename = f"/tmp/out_{i + 1}.data"
        try:
            print(f"Check output of file: {filename}")
            size = os.path.getsize(filename)
            if size != args.size:
                print(f"Not the correct size: {filename}: {size} while expected {args.size}")
                error = True
        except Exception:
            print("RESULT-VALIDOUTPUT 2")
            return    
    if not error:
        print("RESULT-VALIDOUTPUT 1")
    else:
        print("RESULT-VALIDOUTPUT 3")



if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--nb", help="Number of receivers", type=int)
    parser.add_argument("--size", help="Size of the file", type=int)
    parser.add_argument("norm", type=int)

    args = parser.parse_args()

    check_size(args)