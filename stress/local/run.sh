#!/bin/bash

sudo -E \
    /home/louisna/flexicast-experiments/venv/bin/npf-compare\
    local:Multicast --test transfer.npf\
    --variables "NB_CLIENTS={2}"\
    TCPDUMP_GRANULARITY=1\
    "TIMER={10,5,1,0}"\
    BYTES=500000000\
    SHAPING=0\
    CWND=cubic\
    --config n_runs=1 --show-cmd\
    --single-output output.csv\
    --force-retest