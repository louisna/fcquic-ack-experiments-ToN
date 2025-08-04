import argparse
import os
import sys

# Check that all the files have the correct size.
def check_size(args):
    error = False
    for i in range(args.nb):
        filename = os.path.join(args.directory, f"out_{i + 1}.data")
        try:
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
    parser.add_argument("directory")
    parser.add_argument("--nb", help="Number of receivers", type=int)
    parser.add_argument("--size", help="Size of the file", type=int)

    args = parser.parse_args()

    check_size(args)