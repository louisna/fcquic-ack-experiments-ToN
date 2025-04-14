#!/bin/bash

sudo -E \
    /home/louisna/flexicast-experiments/venv/bin/npf-compare\
    local:Multicast --test transfer.npf\
    --variables "NB_CLIENTS={10}"\
    TCPDUMP_GRANULARITY=1\
    "TIMER={0,10}"\
    BYTES=300000000\
    SHAPING=0\
    CWND=cubic\
    TCP_CONCURRENT=50\
    "SENDMMSG={0}"\
    "PROXY={1}"\
    --config n_runs=1 --show-cmd\
    --single-output output.csv\
    --force-retest
