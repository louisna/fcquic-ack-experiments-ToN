#!/bin/bash

sudo -E \
    /home/louisna/quoack-experiments/venv/bin/npf-compare\
    local:Multicast --test transfer.npf\
    --variables "NB_CLIENTS={2}"\
    TCPDUMP_GRANULARITY=1\
    "TIMER={0}"\
    BYTES=100000000\
    SHAPING=0\
    PROXY=0\
    NORM=1\
    CWND=cubic\
    --config n_runs=1 --show-cmd\
    --single-output output.csv\
    --force-retest


# Check the output.
python3 check_output.py --nb 2 --size 100000000 ../../res-1-2-0